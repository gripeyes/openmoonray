#!/bin/bash
# go.sh mesh width spp "scenes" reps : rows scene mode wall gpu
cd "$(dirname "$0")"
pgrep -x 'husk|execComp|houdinifx|moonray|heavy|make' >/dev/null && { echo REFUSED busy; exit 9; }
for s in $4; do for r in $(seq $5); do for m in 0 1 2; do echo "$m $s ${SEED:-$r} $2 $3 0 0 0 .3 1 f-$1-$s-$m-${SEED:-$r}.film"; done; done; done > jobs
perl -e 'alarm 55; exec @ARGV' ./host resident.metallib $1.bin < jobs > out 2> err; echo "rc $?"; grep triangles err || tail -2 err
paste jobs out | awk '{print $2,$1,$12,$13}'
