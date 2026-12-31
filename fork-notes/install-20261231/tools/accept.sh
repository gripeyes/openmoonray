#!/bin/bash
# accept.sh MODE RENDERER scene... : renders scenes with husk, prints status, brightness and complaints
export WORK=$HOME/coding/moonray-dev/final; T=/Applications/MoonRay/source/openmoonray-v2026.51.0/fork-notes/tools
source $T/native/env.sh; mode=$1; ren=$2; shift 2; export HOUDINI_PACKAGE_SKIP=1; use_houdini $mode; export HDMOONRAY_INFO=1; mkdir -p $WORK/out/$ren-$mode
for s in "$@"; do o=$WORK/out/$ren-$mode/$s; t=$(python3 -c 'import time;print(time.time())')
 limit 180 $HFS/bin/husk -R $(renderer $ren) -s /Render/rendersettings -j 4 -o $o.exr $WORK/scenes/$s.usda > $o.log 2>&1; rc=$?
 e=$(python3 -c "import time;print('%.1f'%(time.time()-$t))")
 st=$(oiiotool $o.exr --ch 0,1,2 --printstats 2>/dev/null | awk '/Stats Avg/{a=$3" "$4" "$5} /NanCount/{n=$3+$4+$5} /InfCount/{i=$3+$4+$5} END{print a" bad="n+i}')
 how=$(grep -oE 'Executing an? [a-z]+ render|Rendering with native Metal|cannot draw this scene exactly[^\n]{0,140}' $o.log | sort -u | tr '\n' ';')
 echo "$s rc=$rc ${e}s avg=$st errors=$(grep -ciE 'error|fatal' $o.log) $how"; done
