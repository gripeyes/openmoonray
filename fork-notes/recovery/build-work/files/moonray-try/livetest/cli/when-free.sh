#!/bin/bash
# Wait (max 25 min) until SpektraSynthetic has been idle for 5 s, then run the small tests side by side.
W=$(cd "$(dirname "$0")" && pwd -P); T=/Applications/MoonRay/source/openmoonray-v2026.51.0/fork-notes/batch-36/tests; overlay=$1; shift
busy(){ ps -axo %cpu=,command= | awk '$1>=5 && tolower($0) ~ /spektrasynthetic|painterly-ofx/ {f=1} END{exit !f}'; }
calm=0; for ((i=0;i<1500;i++)); do if busy; then calm=0; else calm=$((calm+1)); fi; [ $calm -ge 5 ] && break; sleep 1; done
[ $calm -ge 5 ] || { echo "still busy, nothing run"; exit 9; }
date +%T; export HDMOONRAY_LOCAL_WATCHDOG_SECONDS=5
for s in "$@"; do ( perl -e 'alarm 100; exec @ARGV' bash $T/run-local-arras.sh $W/LocalArrasViewport $overlay $s > $W/$s.log 2>&1; echo "$s exit $?"; grep -vE '^ *$' $W/$s.log | grep -E 'mean|Gave up|New worker|Recovered|Timed|error|Error|Worker|worker' | tail -5 | cut -c1-220 ) & done; wait; date +%T
