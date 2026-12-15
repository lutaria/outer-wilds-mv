#!/bin/bash
set -eu
export OPENBLAS_NUM_THREADS=1
cd "$(dirname "$0")/.."
for seed in "$@"; do
  while [ -n "$(pgrep -x tela || :)" ]; do
    readings=$(grep -h 'Host log:' QA/Logs/*.log | sort | tail -n 1 | awk '{print $NF}')
    if tail -n 1 "$readings" | awk -F, 'NF>=4 && $3+0>4.05 && $2+0>6 {ok=1} END {exit !ok}'; then break; fi
    sleep 15
  done
  python3 -u Scripts/review.py "$seed"
done
