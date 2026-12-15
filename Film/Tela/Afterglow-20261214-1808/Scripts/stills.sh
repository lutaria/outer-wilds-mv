#!/usr/bin/env bash
# Extract full-size images from the actual H.264 stream. -ss is the exact n/30 PTS.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p Output/Stills
while read -r frame name; do
 pos=$(awk -v f="$frame" 'BEGIN {printf "%.9f", (f-1)/30}')
 ffmpeg -nostdin -loglevel error -y -ss "$pos" -i Output/After-the-Signal.mp4 -frames:v 1 -vf 'scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24' -compression_level 6 "Output/Stills/$name-f$frame.png"
done <<'LIST'
97 01-Lake
830 02-Signal
1481 03-Escape
1992 04-Unfinished
2442 05-Awakening
2718 06-Moon
3261 07-Reply
3319 08-Understood
3483 09-Together
3596 10-Coordinates
4089 11-Arrival
4772 12-Travelers
5014 13-Afterglow
LIST
