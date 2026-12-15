#!/usr/bin/env bash
# Full-length editorial screening. Only local CPU editing and playback.
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1
room() {
 while systemctl --user is-active --quiet afterglow-stage4; do
  record=$(grep -h 'Host log:' QA/Logs/*.log | sort | tail -n 1 | awk '{print $NF}')
  if [[ -f "$record" ]] && tail -n 1 "$record" | awk -F, 'NF>=4 && $3+0>4.85 && $2+0>8.5 {ok=1} END {exit !ok}'; then break; fi
  sleep 15
 done
 date -Iseconds
}
room
python3 -u Scripts/picture.py --preview
room
python3 -u Scripts/delivery_check.py Edit/Preview.mp4 preview
room
bash Scripts/listen.sh Edit/Preview.mp4 preview1 --watch
room
bash Scripts/listen.sh Edit/Preview.mp4 silent1 --mute --watch
room
mix=$(mktemp --suffix=.mp3 Edit/preview-XXXXXXXX)
trap 'rm -f -- "$mix"' EXIT
ffmpeg -v error -nostdin -y -i Audio/Mix.wav -c:a libmp3lame -b:a 320k "$mix"
bash Scripts/listen.sh "$mix" solo1 --audio
room
python3 -u Scripts/playback_audit.py preview1 silent1 solo1
