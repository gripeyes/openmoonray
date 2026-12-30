#!/bin/bash
# run.sh BUILD:MODE[,BUILD:MODE...] ARGS scene...   BUILD = old|off|on
D=$HOME/coding/moonray-dev/batch-53; T=/Applications/MoonRay/source/openmoonray-v2026.51.0/fork-notes/tools/native
cd $D/cmp; V=$1; A=$2; shift 2
for s in "$@"; do for v in ${V//,/ }; do b=${v%%:*}; m=${v##*:}
 case $b in old) I=$HOME/coding/moonray-build/install;; off) I=$D/run-off;; on) I=$D/run-on;; esac
 ( export INST=$I; source $T/env.sh; use_moonray $I; t=$SECONDS
   if python3 $T/provenance.py run --timeout ${TMO:-150} $s-$b-$m $s.rdla $m $I/bin/moonray $A > $s-$b-$m.out 2>&1; then echo "OK $s $b $m $((SECONDS-t))s"; else echo "FAIL $s $b $m $((SECONDS-t))s: $(tail -2 $s-$b-$m.out | tr '\n' ' ' | cut -c1-300)"; fi )
done; done
