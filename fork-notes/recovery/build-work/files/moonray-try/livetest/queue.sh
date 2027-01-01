#!/bin/bash
# queue.sh MODE KIND... : each run starts only after SpektraSynthetic was idle for 20 s, and is marked if it becomes busy meanwhile
cd "$(dirname "$0")"; mode=$1; shift
busy(){ ps -axo %cpu=,command= | awk '$1>=5 && tolower($0) ~ /spektrasynthetic|painterly-ofx/ {f=1} END{exit !f}'; }
for k in "$@"; do calm=0; for ((i=0;i<${WAIT:-5400};i++)); do if busy; then calm=0; else calm=$((calm+1)); fi; [ $calm -ge 20 ] && break; sleep 1; done
 [ $calm -ge 20 ] || { echo "$k: Mac never free, not run"; exit 9; }
 echo "== $k $mode $(date +%T) load $(sysctl -n vm.loadavg)"; rm -f out/.busy; ( while sleep 3; do busy && touch out/.busy; done ) & w=$!
 LIVETEST_KILL=${LIVETEST_KILL:-110} ./run.sh $k $mode 2>&1 | grep -vE 'Terminated|LIMIT"|^fi'; kill $w 2>/dev/null
 [ -e out/.busy ] && echo "INVALID: SpektraSynthetic became busy during this run"; done; true
