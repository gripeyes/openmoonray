#!/bin/bash
# same.sh otherInstall scene... : CPU pictures of two installs. Scalar has to be identical.
# Vectorized differs from itself by up to about .03 from run to run.
source "$(dirname "$0")/env.sh"; free_or_stop; cd "$WORK/scenes" || exit 2; other=$1; shift
for s in "$@"; do for m in scalar vectorized; do
    for I in "$other" "$INST"; do
        o=$WORK/same-$([ "$I" = "$INST" ] && echo new || echo old)
        (use_moonray "$I"; limit 90 "$I/bin/moonray" -in $s.rdla -out $o.exr -threads 4 -exec_mode $m -scene_var pixel_samples 2 > $o.log 2>&1 || echo "$I exit $?")
    done
    echo "$s $m $(oiiotool --diff --fail 0 --failpercent 0 "$WORK/same-old.exr" "$WORK/same-new.exr" 2>&1 | grep -E 'Max error|PASS|FAIL' | tr '\n' ' ')"
done; done
