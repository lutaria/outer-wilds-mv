#!/bin/bash
set -e
Scripts/job.sh build release
blender -b Scenes/release.blend -t 3 --python-exit-code 1 -P Scripts/heart.py >QA/heart"$1".log
grep 'SHAWL 1[2345]' QA/heart"$1".log
AT=.62,.72,.79,.86 Scripts/job.sh board release
