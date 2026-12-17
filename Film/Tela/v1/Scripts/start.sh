#!/bin/bash
set -eu
work=$(cd "$(dirname "$0")/.." && pwd)
cd "$work"
unit="afterglow-$1"
shift
systemd-run --user --collect --unit="$unit" --working-directory="$work" --setenv=PATH="$PATH" --setenv=OPENBLAS_NUM_THREADS=1 --property="StandardOutput=append:$work/QA/Logs/$unit.txt" --property=StandardError=inherit /bin/bash -ec 'if [ "$1" = "--recover" ]; then shift; python3 -u Scripts/recover_pilot.py; fi; exec python3 -u Scripts/dispatch.py "$@"' afterglow "$@"
