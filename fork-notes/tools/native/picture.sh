#!/bin/bash
# picture.sh scene.rdlb mode name [options of moonray] : one timed picture with 4 threads
# List additional scene dependencies in NATIVE_INPUTS (one path per line).
if [ "$#" -lt 3 ]; then
    echo "usage: picture.sh SCENE MODE STEM [MoonRay options...]" >&2
    exit 2
fi
source "$(dirname "$0")/env.sh"
free_or_stop
use_moonray "$INST" || exit
cd "$WORK" || exit 2
scene=$1; mode=$2; name=$3; shift 3
python3 "$NATIVE_TOOLS/provenance.py" run --usage --timeout "${LIMIT:-120}" "$name" "$scene" "$mode" "$INST/bin/moonray" "$@"
status=$?
echo "$name exit $status"
if [ -f "$name.log" ]; then
    grep -E 'Total time +=.*|Native Metal finished.*|.*cannot draw.*|.*Native Metal stopped.*' "$name.log" | cut -c1-200
fi
if [ -f "$name.use" ]; then
    awk '/real/{print "wall",$1,"s, CPU",$3+$5,"s"} /peak memory/{printf "peak %.0f MB\n",$1/1048576}' "$name.use"
fi
exit "$status"
