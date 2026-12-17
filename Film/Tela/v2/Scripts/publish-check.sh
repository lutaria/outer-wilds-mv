#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 AUDIO_TEST_SINK=local
date -Ins
python3 Scripts/verify_edit.py
python3 Scripts/conform.py publish
date -Ins
python3 Scripts/conform.py reload S46
python3 Scripts/conform.py reload S59
python3 Scripts/conform.py reload S80
M=Output/out-wilds-mv-v2.mp4
P=Output/out-wilds-mv-v2-PCM.mov
python3 Scripts/evidence.py "$M" "$P"
python3 Scripts/checksound.py Audio/Score.wav Audio/Mix.wav "$M" "$P" Output/out-wilds-mv-v2.mp3 > QA/audio-details.log
python3 Scripts/avmatch.py "$M" "$P" Output/out-wilds-mv-v2.mp3
python3 Scripts/screen.py "$M"
date -Ins
python3 Scripts/playercheck.py Output/Play.html spots
python3 Scripts/playercheck.py Output/out-wilds-mv-v2.mp3 full &
mp3_pid=$!
python3 Scripts/playercheck.py Output/Play.html full
date -Ins
python3 Scripts/playercheck.py "$M" full
date -Ins
wait "$mp3_pid"
python3 Scripts/delivery_check.py
date -Ins
