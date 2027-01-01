#!/bin/bash
# Builds the snapshot in src/ into obj/, only while SpektraSynthetic and MoonRay tests are idle.
# Pauses the whole build when they work, goes on after 30 s of quiet, stops below 10 GB free.
W=$HOME/coding/moonray-build; cd "$W"
export HOUDINI_INSTALL_DIR=/Applications/Houdini/Houdini22.0.508 MOONRAY_WORK_ROOT=$W ISPC=/Applications/MoonRay/installs/bin/ispc SDKROOT=$(xcrun --show-sdk-path)
busy() { if [ -n "$BUSY_FILE" ]; then [ -e "$BUSY_FILE" ]; return; fi
  ps -Ao %cpu,command | awk '$1>20 && /painterly-ofx|SpektraSynthetic|moonray-dev\/batch/ && !/awk/ {b=1} END{exit !b}'; }
QUIET=${QUIET:-30}; STEP=${STEP:-5}; quiet=$QUIET; state=run
until ! busy; do sleep "$STEP"; done
set -m
if [ -n "$TEST_CMD" ]; then bash -c "$TEST_CMD" & else nice -n 10 make -C obj -k -j ${JOBS:-3} "$@" > build.log 2>&1 & fi
b=$!
trap 'kill -CONT -$b 2>/dev/null; kill -TERM -$b 2>/dev/null; exit 130' TERM INT HUP
while kill -0 $b 2>/dev/null; do
  if [ "$(df -g /System/Volumes/Data | awk 'NR==2{print $4}')" -lt 10 ]; then echo "STOPPED: less than 10 GB free"; kill -CONT -$b; kill -TERM -$b; exit 3; fi
  if busy; then quiet=0; [ $state = run ] && kill -STOP -$b && state=paused && echo "$(date +%T) paused"
  else quiet=$((quiet+STEP)); [ $state = paused ] && [ $quiet -ge $QUIET ] && kill -CONT -$b && state=run && echo "$(date +%T) running"; fi
  sleep "$STEP"
done
wait $b; r=$?; echo "build exit $r"
[ -n "$TEST_CMD" ] || { grep -E 'error:|\*\*\*' build.log | sort | uniq -c | sort -rn | head -25; tail -1 build.log | cut -c1-200; du -sh obj; }
exit $r
