#!/usr/bin/env bash
nvidia-smi --query-gpu=timestamp,name,utilization.gpu,memory.used,power.draw,temperature.gpu --format=csv
while kill -0 "$(cat QA/full_render.log.pid)" 2>/dev/null; do
 sleep 28
 nvidia-smi --query-gpu=timestamp,name,utilization.gpu,memory.used,power.draw,temperature.gpu --format=csv,noheader
 test -e QA/FULL_DONE && exit 0
done
