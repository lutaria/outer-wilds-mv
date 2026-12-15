#!/usr/bin/env bash
# Start a local CPU-only editorial task with a persistent log. Never launches a renderer.
set -euo pipefail
cd "$(dirname "$0")/.."
unit="afterglow-$1"
log="$PWD/QA/Logs/$1.txt"
shift
systemd-run --user --collect --unit="$unit" --working-directory="$PWD" --setenv=PATH="$PATH" --setenv=OPENBLAS_NUM_THREADS=1 --property="StandardOutput=append:$log" --property=StandardError=inherit /bin/bash -ec 'date -Iseconds; /bin/bash -euc "$1"; date -Iseconds; echo FINISHED' post "$1"
