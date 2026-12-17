#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export PATH=/home/kurisu/miniconda3/bin:/usr/local/bin:/usr/bin:/bin:/usr/lib/wsl/lib
exec >>QA/serial-service.log 2>&1
date -Ins
if [[ "${1:-}" == "--collect10" ]]; then python3 -u Scripts/restore10.py; fi
python3 -u Scripts/production.py
date -Ins
