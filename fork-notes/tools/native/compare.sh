#!/bin/bash
# compare.sh modeA modeB scene... : reuse only verified references and always rerender B.
set -eo pipefail
source "$(dirname "$0")/env.sh"
free_or_stop
use_moonray "$INST"
cd "$WORK/scenes"
[ "$#" -ge 3 ] && [ "$1" != "$2" ] || { echo "need two distinct modes and scenes" >&2; exit 2; }
A=$1; B=$2; shift 2
read -r -a extra <<< "${ARGS:-}"
for s in "$@"; do
    for m in "$A" "$B"; do
        params=("$s-$m" "$s.rdla" "$m" "$INST/bin/moonray" "${extra[@]}")
        if [ "$m" = "$A" ] && [ -z "$FRESH" ] &&
           python3 "$NATIVE_TOOLS/provenance.py" check "${params[@]}"; then
            continue
        fi
        python3 "$NATIVE_TOOLS/provenance.py" run --timeout "${SECONDS_EACH:-120}" "${params[@]}"
    done
    python3 "$NATIVE_TOOLS/noise.py" "$s-$A.exr" "$s-$B.exr"
done
