set -eu
S=$(cd "$(dirname "$0")" && pwd -P)
B="$S/.."
prefix=$(cd "$B/install" && pwd -P)
python3 "$S/run.py" "$S/materials/manifest.json" --prefix "$prefix" --only '^(?!physical-layer-walk$)' >"$S/materials/results-complete.jsonl"
python3 "$S/run.py" "$S/materials/layer-small.json" --prefix "$prefix" >"$S/materials/layer-small-results.jsonl"
python3 "$S/run.py" "$S/colour/manifest.json" --prefix "$prefix" >"$S/colour/results.jsonl"
for m in scalar vectorized xpu; do
 for v in neutral warm; do
    if test -s "$S/temperature/$v-$m.png" && grep -q "Solaris render" "$S/temperature/$v-$m.log"; then continue; fi
    test "$(df -Pk "$S" | awk 'NR==2 {print $4}')" -ge 10485760
    ps -Ao %cpu,command |awk '/[S]pektraSynthetic|[p]ainterly-ofx/&&$1>5&&!/awk/{busy=1} END{exit busy}'
    env -i HOME="$HOME" HOUDINI_PACKAGE_SKIP=1 PATH=/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin       /bin/bash "$B/smoke-normal/solaris.sh" "$prefix" "$m" "$S/temperature/$v.usda" "$S/temperature/$v-$m.png"       >"$S/temperature/$v-$m.log" 2>&1
 done
done
