#!/bin/bash
# picture.sh scene.rdlb mode name [options of moonray] : one timed picture with 4 threads
source "$(dirname "$0")/env.sh"; free_or_stop; use_moonray "$INST"; cd "$WORK"; s=$1; m=$2; t=$3; shift 3
/usr/bin/time -l -o $t.use perl -e 'alarm shift; exec @ARGV' ${LIMIT:-120} "$INST/bin/moonray" -info -in "$s" -out $t.exr -threads 4 -exec_mode $m "$@" > $t.log 2>&1
echo "$t exit $?"; grep -hoE 'Total time +=.*|Native Metal finished.*|.*cannot draw.*' $t.log | cut -c1-200
awk '/real/{print "wall",$1,"s, CPU",$3+$5,"s"} /peak memory/{printf "peak %.0f MB\n",$1/1048576}' $t.use
