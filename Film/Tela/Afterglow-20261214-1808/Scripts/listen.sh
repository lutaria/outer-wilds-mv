#!/usr/bin/env bash
# Local, disposable PulseAudio service.  A private digital loopback allows both speaker channels to be captured.
set -euo pipefail
cd "$(dirname "$0")/.."
d=$PWD/Scripts/playback/usr
session=P
if [[ ${3:-} == --cues ]]; then session=P3; fi
if [[ ${2:-} == solo-final ]]; then session=P2; fi
export PULSE_RUNTIME_PATH="$PWD/QA/$session"
export PULSE_STATE_PATH="$PULSE_RUNTIME_PATH"
export PULSE_COOKIE="$PULSE_RUNTIME_PATH/cookie"
export PULSE_SERVER="unix:$PULSE_RUNTIME_PATH/audio"
export PULSE_SINK="audition"
mkdir -p -m 0700 "$PULSE_RUNTIME_PATH"
mod=$(echo "$d"/lib/pulse-*/modules)
libs="$d/lib/x86_64-linux-gnu:$d/lib/x86_64-linux-gnu/pulseaudio:$mod"
tag=$2
daemonlog="$PWD/QA/Logs/$tag-pulse.log"
env -u PULSE_SERVER LD_LIBRARY_PATH="$libs" "$d/bin/pulseaudio" --daemonize=no --log-target=stderr --use-pid-file=no --exit-idle-time=-1 --disable-shm --realtime=no --high-priority=no --dl-search-path="$mod" -n -L "module-native-protocol-unix socket=$PULSE_RUNTIME_PATH/audio auth-anonymous=1" -L "module-null-sink sink_name=audition rate=48000 channels=2" > "$daemonlog" 2>&1 &
pulse=$!
trap 'if [[ -n "${monitor:-}" ]]; then kill -TERM "$monitor" 2>/dev/null || :; fi; kill -TERM "$pulse" 2>/dev/null || :; wait "$pulse" || :' EXIT
for n in $(seq 1 50); do
 if LD_LIBRARY_PATH="$libs" "$d/bin/pactl" info >>"$daemonlog" 2>&1; then break; fi
 sleep .1
done
LD_LIBRARY_PATH="$libs" "$d/bin/pactl" list short sinks
LD_LIBRARY_PATH="$libs" "$d/bin/parec" --device=audition.monitor --rate=48000 --channels=2 --format=s16le --raw --latency-msec=75 > "QA/Checks/$tag.pcm" 2>> "$daemonlog" &
monitor=$!
if [[ ${3:-} == --local ]]; then
 python3 -u Scripts/offline.py
elif [[ ${3:-} == --cues ]]; then
 python3 -u Scripts/audition_sources.py
else
 python3 -u Scripts/playercheck.py "$@"
fi
sleep .25
kill -TERM "$monitor" || :
wait "$monitor" || :
monitor=''
ffmpeg -v error -y -f s16le -ar 48000 -ac 2 -i "QA/Checks/$tag.pcm" -compression_level 3 "QA/Checks/$tag-monitor.flac"
rm "QA/Checks/$tag.pcm"
