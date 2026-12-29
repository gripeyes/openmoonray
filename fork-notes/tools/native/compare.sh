#!/bin/bash
# compare.sh modeA modeB scene... : renders both ways, prints noise and average color of B against A.
# Env: FRESH=1 renders A again, ARGS adds options of moonray, SECONDS_EACH limits one picture.
source "$(dirname "$0")/env.sh"; free_or_stop; use_moonray "$INST"; cd "$WORK/scenes" || exit 2
A=$1; B=$2; shift 2
for s in "$@"; do
    for m in $A $B; do
        o=$s-$m; [ $m = $A ] && [ -z "$FRESH" ] && [ $o.exr -nt $s.rdla ] && continue
        rm -f $o.exr
        limit ${SECONDS_EACH:-60} "$INST/bin/moonray" -info -in $s.rdla -out $o.exr -threads 4 -exec_mode $m $ARGS > $o.log 2>&1 || echo "$o exit $?"
        grep -iE 'cannot draw|native metal (stop|:)' $o.log | cut -c1-200 | head -3
    done
    [ -f $s-$A.exr ] && [ -f $s-$B.exr ] && python3 "$NATIVE_TOOLS/noise.py" $s-$A.exr $s-$B.exr
done
