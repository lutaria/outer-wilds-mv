#!/usr/bin/env bash
# Final conform after preview review. Use only in the project directory.
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1
phase() { echo "--- $1"; date -Iseconds; }
phase score
python3 -u Scripts/timeline.py
python3 -u Scripts/score.py
python3 -u Scripts/mix.py
bash Scripts/encode.sh mp3
phase picture
python3 -u Scripts/verify_edit.py
python3 -u Scripts/picture.py
phase master-analysis
python3 -u Scripts/delivery_check.py Output/After-the-Signal.mp4 master
python3 -u Scripts/delivery_check.py Output/After-the-Signal.mp3 soundtrack
phase recut
python3 -u Scripts/recut.py
bash Scripts/stills.sh
phase watch
bash Scripts/listen.sh Output/After-the-Signal.mp4 master --watch
python3 -u Scripts/playback_audit.py master
phase end
