#!/bin/bash
# guarded-render.sh scene.usda out.exr [seconds]
# One small husk render on two cores. Refuses to start, or stops, when the Mac is busy.
# Source the MoonRay setup script first, so that husk and the plugin are found.
scene=$1 out=$2 limit=${3:-60}
mem(){ memory_pressure -Q | awk '/free percentage/{print $NF+0}'; }
disk(){ df -Pk "$(dirname "$out")" | awk 'NR==2{print $4}'; }
floor=$((10 * 1024 * 1024))
spektra(){ pgrep -f '[S]pektraSynthetic.app/Contents/MacOS/Spektra' >/dev/null; }
load=$(sysctl -n vm.loadavg | awk '{print int($2)}')
if pgrep -x 'husk|ninja|houdinifx|hython' >/dev/null || pgrep -f execComp >/dev/null || spektra ||
   [ "$(mem)" -lt 35 ] || [ "$(disk)" -le "$floor" ] || [ "$load" -gt 6 ]; then
  echo "REFUSED: free memory $(mem)%, disk $(disk) KiB, load $load, or another job runs"; exit 9
fi
export HDMOONRAY_LOCAL_RESERVED_CORES=$(($(sysctl -n hw.ncpu) - 2)) OIIO_THREADS=1 HOUDINI_MAXTHREADS=2
nice -n 15 "$HFS/bin/husk" -R HdMoonrayRendererPlugin -o "$out" "$scene" > "$out.log" 2>&1 & job=$!
if [ -n "${MOONRAY_GUARD_PIDFILE:-}" ]; then printf '%s\n' "$job" > "$MOONRAY_GUARD_PIDFILE"; fi
end(){ children=$(pgrep -P $job); kill $children $job 2>/dev/null; sleep 2; kill -9 $children $job 2>/dev/null; echo "STOPPED: $1"; exit 8; }
start=$SECONDS
while kill -0 $job 2>/dev/null; do
  [ $((SECONDS - start)) -gt "$limit" ] && end "over $limit seconds"
  [ "$(mem)" -lt 25 ] && end "memory low"
  [ "$(disk)" -le "$floor" ] && end "10 GiB disk reserve reached"
  pgrep -x ninja >/dev/null && end "another build started"
  spektra && end "SpektraSynthetic started"
  sleep 2
done
wait $job; result=$?; echo "exit $result after $((SECONDS - start)) s, $(grep -aci error "$out.log") error lines"; exit $result
