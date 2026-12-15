#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1
date -Iseconds
bash Scripts/listen.sh Output/After-the-Signal.mp4 silent-master --mute --watch
python3 -u Scripts/playback_audit.py silent-master
date -Iseconds
bash Scripts/encode.sh webm
date -Iseconds
python3 -u Scripts/delivery_check.py Output/After-the-Signal.webm compatibility
date -Iseconds
bash Scripts/listen.sh Output/After-the-Signal.mp4 alternative --webm
python3 -u Scripts/playback_audit.py alternative
bash Scripts/listen.sh Output/After-the-Signal.mp3 music --audio --windows
bash Scripts/listen.sh Output/After-the-Signal.mp4 local --local
date -Iseconds
