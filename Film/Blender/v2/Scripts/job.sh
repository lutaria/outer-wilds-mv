#!/usr/bin/env bash
set -eo pipefail
export PYTHONPATH="$PWD/Scripts/lib:$PWD/Scripts"
export TMPDIR="$PWD/Temp"
mkdir -p "$TMPDIR" QA/{board,look,logs}
mode="$1"
shift
log=QA/logs/"$mode-$1-$(date +%s)".txt
echo "$log"
if [ "$mode" = build ]; then
 blender -b -t 6 --python-exit-code 1 -P Scripts/build.py -- "$@" >"$log" 2>&1 || { tail -25 "$log"; exit 1; }
else
 blender -b -t 6 --python-exit-code 1 -P Scripts/render.py -- "$mode" "$@" >"$log" 2>&1 || { tail -25 "$log"; exit 1; }
fi
grep -E '^DONE|^FINISHED' "$log"
