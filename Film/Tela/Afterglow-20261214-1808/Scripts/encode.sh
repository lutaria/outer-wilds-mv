#!/usr/bin/env bash
# Secondary deliverables are taken directly from the master picture and uncompressed mix.
set -euo pipefail
cd "$(dirname "$0")/.."
base=Output/After-the-Signal
meta=(-metadata 'artist=非官方同人作品 · MikoWorks / Andrew Prahlow' -metadata 'title=信号抵达之后' -metadata 'comment=Outer Wilds and Echoes of the Eye by Mobius Digital | Spoilers | Covers by youtube.com/@miko-works | Non-commercial')
if [[ ${1:-all} != webm ]]; then
 ffmpeg -v error -nostdin -y -i Audio/Mix.wav -map 0:a -c:a libmp3lame -b:a 320k "${meta[@]}" "$base.mp3"
fi
if [[ ${1:-all} != mp3 ]]; then
 ffmpeg -v error -nostdin -y -i "$base.mp4" -i Audio/Mix.wav -map 0:v:0 -map 1:a:0 -map_metadata -1 -c:v libvpx-vp9 -row-mt 1 -tile-columns 2 -threads:v 8 -deadline good -cpu-used 3 -crf 19 -b:v 0 -g 120 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a libopus -b:a 192k -ar 48000 -disposition:a:0 default -t 170 "${meta[@]}" "$base.webm"
fi
