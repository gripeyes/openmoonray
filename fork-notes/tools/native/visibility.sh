#!/bin/bash
# Compare first-bounce visibility ratios, including default and light-labeled expressions.
set -eo pipefail
source "$(dirname "$0")/env.sh"
free_or_stop
use_moonray "$INST"
cd "$WORK/scenes"
for s in "$@"; do
    for m in vectorized metal; do
        stem="vis-$s-$m"
        python3 - "$s" "$stem" <<'PY'
import re,sys
from pathlib import Path
scene,stem=sys.argv[1:]
src=Path(scene+'.rdla').read_text()
src,n=re.subn(r'^\w*Light\("/l0"\)\{',lambda m:m.group(0)+'["label"]="key",',src,flags=re.M)
assert n==1
for name,expr in [('total',''),('key',"C[<R[DG]><TD>]<L.'key'>")]:
    attr=',["visibility_aov"]="'+expr+'"' if expr else ''
    src+='\nRenderOutput("/'+name+'"){["result"]="visibility aov",["channel_name"]="'+name+'",["file_name"]="'+stem+'-ratio.exr"'+attr+'}'
Path(stem+'.rdla').write_text(src)
PY
        rm -f "$stem-ratio.exr"
        python3 "$NATIVE_TOOLS/provenance.py" run --timeout 120 "$stem" "$stem.rdla" "$m" "$INST/bin/moonray" -scene_var pixel_samples "${SAMPLES:-6}"
        test -s "$stem-ratio.exr"
    done
    python3 - "$s" <<'PY'
import math,re,subprocess,sys
scene=sys.argv[1]
def read(mode):
    f=f'vis-{scene}-{mode}-ratio.exr'
    s=subprocess.check_output(['oiiotool','--threads','4','-v','--info','--stats',f],text=True)
    names=re.search(r'channel list: (.*)',s).group(1).split(', ')
    values=list(map(float,re.search(r'Stats Avg: ([^(]+)',s).group(1).split()))
    assert len(names)==len(values)==2 and all(math.isfinite(x) for x in values)
    assert not re.search(r'Stats (Nan|Inf)Count:\s*.*[1-9]',s)
    return dict(zip(names,values))
a,b=read('vectorized'),read('metal')
assert a.keys()==b.keys() and max(a.values())>0 and max(b.values())>0
for key in a:print(scene,key,a[key],b[key],b[key]-a[key])
PY
done
