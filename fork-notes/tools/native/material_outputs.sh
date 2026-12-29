#!/bin/bash
# Paired material and per-instance outputs. Run after scenes.py.
set -eo pipefail
source "$(dirname "$0")/env.sh"
free_or_stop
use_moonray "$INST"
cd "$WORK/scenes"
for kind in "${@:-attributes}"; do
    for mode in vectorized metal; do
        free_or_stop
        stem="out-$kind-$mode"
        python3 - "$kind" "$stem" <<'PY'
from pathlib import Path
import sys
kind, stem = sys.argv[1:]
def output(name, attrs):
    return f'\nRenderOutput("/{name}"){{{attrs},["channel_name"]="{name}",["file_name"]="{stem}-layers.exr"}}\n'
if kind == 'attributes':
    text = Path('i-two.rdla').read_text()
    for name, node, count in [('many', 'inner', 4), ('group', 'outer', 2)]:
        target = f'RdlInstancerGeometry("/{name}"){{'
        floats = ','.join(str(i) for i in range(count))
        decl = f'UserData("/{node}"){{["float_key"]="amount",["float_values_0"]={{{floats}}}'
        if count == 4:
            decl += ',["color_key"]="tint",["color_values_0"]={Rgb(1,0,0),Rgb(0,1,0),Rgb(0,0,1),Rgb(.4,.1,.7)}'
        text = text.replace(target, decl + '}\n' + target + f'["primitive_attributes"]={{UserData("/{node}")}},')
    for key, typ in [('amount','FLOAT'), ('tint','RGB')]:
        text += output(key, f'["result"]="primitive attribute",["primitive_attribute"]="{key}",["primitive_attribute_type"]="{typ}"')
else:
    text = Path(kind + '.rdla').read_text()
    for prefix in ['D','RD','TD']:
        for prop in ['albedo','color']:
            text += output(prefix+prop, f'["result"]="material aov",["material_aov"]="{prefix}.{prop}"')
Path(stem + '.rdla').write_text(text)
PY
        rm -f "$stem-layers.exr"
        python3 "$NATIVE_TOOLS/provenance.py" run --timeout 120 "$stem" "$stem.rdla" "$mode" "$INST/bin/moonray" -scene_var pixel_samples 4
        test -s "$stem-layers.exr"
        oiiotool --threads 4 -v --info --stats "$stem-layers.exr" > "$stem.stats"
        grep -E 'channel list|Stats Avg|NanCount|InfCount' "$stem.stats"
    done
    python3 - "$kind" <<'PYTHON'
import math, re, sys
from pathlib import Path

kind = sys.argv[1]
def means(mode):
    text = Path(f'out-{kind}-{mode}.stats').read_text()
    channels = re.search(r'channel list: (.*)', text)[1].split(', ')
    expected = (['amount', 'tint.R', 'tint.G', 'tint.B'] if kind == 'attributes' else
                [prefix+prop+'.'+c for prefix in ('D','RD','TD') for prop in ('albedo','color') for c in 'RGB'])
    if sorted(channels) != sorted(expected):
        raise SystemExit(f'unexpected channels {channels}')
    for stat in ['NanCount','InfCount']:
        counts = re.search(r'Stats '+stat+': (.*)', text)[1].split()
        if len(counts) != len(channels) or any(map(int, counts)):
            raise SystemExit(f'invalid {stat}')
    values = list(map(float, re.search(r'Stats Avg: ([^(]+)', text)[1].split()))
    if len(values) != len(channels) or not all(map(math.isfinite, values)) or max(values) <= 0:
        raise SystemExit('invalid means')
    return dict(zip(channels, values))

cpu, gpu = means('vectorized'), means('metal')
error = max(abs(cpu[c]-gpu[c]) for c in cpu)
print(f'{kind} maximum absolute channel mean difference {error:.6f}')
if error > .002:
    raise SystemExit('output means differ')
PYTHON
done
