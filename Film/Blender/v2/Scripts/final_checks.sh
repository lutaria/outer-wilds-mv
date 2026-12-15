#!/usr/bin/env bash
# Automated checks for this task's streamed encodes. Run inside the production directory.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
phase() { printf '%s    %s\n' "$(date -Is)" "$*"; }
ready() {
 local i
 for i in $(seq 1 1800); do
  if test -s "$1"; then return 0; fi
  sleep 3
 done
 echo "Not ready $1" >&2
 return 1
}
run_player() {
 phase "start $1 click playback"
 env -u TMPDIR python3 -u Scripts/playback.py "$1" >"QA/watch_$1.log" 2>&1
 python3 Scripts/player_summary.py "$1" >>"QA/watch_$1.log"
 phase "end $1 click playback"
}
(ready Output/out-wilds-mv-v2.mp4
 run_player main
 ready Output/out-wilds-mv-v2.webm
 run_player alt
 run_player silent
 phase 'players complete') &
watch_pid=$!
(ready Renders/grade/birth/0240.jpg
 sleep 2
 phase 'VSE build and reopen'
 blender -b -t 4 --python-exit-code 1 -P Scripts/master.py >QA/master_final.log 2>&1
 phase 'VSE done') &
master_pid=$!
ready Output/out-wilds-mv-v2.mp4
phase 'full H264 and AAC checks'
nice -n 10 python3 -u Scripts/audit.py final >QA/final_scan.log
phase 'HD stills from MP4'
nice -n 10 python3 -u Scripts/stills.py >QA/stills.log
ready Output/out-wilds-mv-v2.webm
phase 'full VP9 and audio checks'
nice -n 10 python3 -u Scripts/audit.py alt >QA/alt_scan.log
nice -n 10 python3 -u Scripts/check_sound.py main alt >QA/final_sound.log
wait "$master_pid"
phase 'compare both movies with each other and the cut'
nice -n 10 python3 -u Scripts/crosscheck.py >QA/comparison.log
phase 'technical check complete'
wait "$watch_pid"
phase 'all checks finished'
