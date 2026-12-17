#!/bin/bash
# Evaluate only the chosen cuts. Processing and browser both stay on this host.
set -eu
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 AUDIO_TEST_SINK=local
date -Ins
python3 Scripts/verify_edit.py
python3 Scripts/inspect_takes.py seams > QA/all-seams.log
python3 Scripts/conform.py review
date -Ins
python3 Scripts/evidence.py Edit/Master24.mkv QA/Motion-review.mp4
python3 Scripts/screen.py QA/Motion-review.mp4
python3 Scripts/avmatch.py QA/Motion-review.mp4
date -Ins
python3 Scripts/playercheck.py QA/Motion-review.mp4 full
date -Ins
python3 Scripts/playercheck.py QA/Motion-review.mp4 silent
date -Ins
