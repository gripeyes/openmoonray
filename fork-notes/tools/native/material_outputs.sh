#!/bin/bash
# Paired material and per-instance outputs. Run after scenes.py.
set -eo pipefail
source "$(dirname "$0")/env.sh"
free_or_stop
use_moonray "$INST"
cd "$WORK/scenes"
for kind in "${@:-attributes}"; do
    modes=(vectorized metal)
    if [[ "$kind" == material-lobe-label ]]; then modes=(metal); fi
    for mode in "${modes[@]}"; do
        free_or_stop
        stem="out-$kind-$mode"
        python3 - "$kind" "$stem" <<'PY'
from pathlib import Path
import sys
kind, stem = sys.argv[1:]
def output(name, attrs):
    return f'\nRenderOutput("/{name}"){{{attrs},["channel_name"]="{name}",["file_name"]="{stem}-layers.exr"}}\n'
if kind.startswith('derivatives51-'):
    text = Path(kind + '.rdla').read_text()
    for name in ('dSdx','dSdy','dTdx','dTdy'):
        text += output(name, f'["result"]="state variable",["state_variable"]="{name}",["channel_format"]="float"')
    text += output('wire', '["result"]="wireframe",["channel_format"]="float"')
elif kind in ('camera-pan','camera-turn'):
    text = Path('state-program.rdla').read_text()
    start = 'rotate(-14,1,0,0)*translate(0,1.4,4.2)'
    end = 'rotate(-14,1,0,0)*translate(.35,1.4,4.2)' if kind == 'camera-pan' else 'rotate(-19,1,0,0)*translate(.07,1.4,4.2)'
    bias = 0 if kind == 'camera-pan' else .5
    assert start in text
    text = text.replace('SceneVariables{','SceneVariables{["enable_motion_blur"]=true,["motion_steps"]={-.25,.25},')
    text = text.replace(start, f'blur({start},{end}),["mb_shutter_bias"]={bias}')
    for name in ('motionvec','dPds','dPdt'):
        text += output(name, f'["result"]="state variable",["state_variable"]="{name}",["channel_format"]="float"')
elif kind.startswith(('motion-', 'proj-')):
    text = Path(kind + '.rdla').read_text()
    text += output('motionvec', '["result"]="state variable",["state_variable"]="motionvec",["channel_format"]="float"')
elif kind in ('material-labels', 'material-lobe-label'):
    text = Path('diffuse.rdla').read_text()
    for i, (geo, mat) in enumerate(zip(('left', 'right', 'left', 'right'),
                                       ('paint', 'paint', 'trim', 'trim'))):
        for target, label in ((f'RdlMeshGeometry("/g{i}"){{', geo),
                              (f'DwaBaseMaterial("/m{i}"){{', mat)):
            assert target in text
            text = text.replace(target, target + f'["label"]="{label}",', 1)
    if kind == 'material-labels':
        routes = {
            'all': 'D.color',
            'paint': "'paint'..D.color",
            'selected': "'paint''trim'..D.color",
            'left': "'left'...D.color",
            'right': "'right'...D.color",
            'leftPaint': "'left'.'paint'..D.color",
            'rightPaint': "'right'.'paint'..D.color",
            'wrong': "'absent'.'paint'..D.color",
        }
    else:
        routes = {'diffuseLabel': "'diffuse'.D.color"}
    for name, expr in routes.items():
        text += output(name, f'["result"]="material aov",["material_aov"]="{expr}",["channel_format"]="float"')
elif kind == 'subsurface-properties':
    text = Path(kind+'.rdla').read_text()
    for expr in ('SS.radius','SS.color','SS.normal','SS.matte','G.matte','D.matte','emission'):
        text += output(expr.replace('.',''), f'["result"]="material aov",["material_aov"]="{expr}"')
elif kind == 'lobe-properties':
    text = Path('specular-guides.rdla').read_text()
    for prefix in ('G','RG','TG','M','RM','TM','D'):
        for prop in (('normal','color','roughness') if prefix!='D' else ('normal','color')):
            text += output(prefix+prop, f'["result"]="material aov",["material_aov"]="{prefix}.{prop}"')
elif kind == 'specular-guides':
    text = Path(kind + '.rdla').read_text()
    for prefix in ('G','RG','TG','M','RM','TM','D'):
        text += output(prefix+'albedo', f'["result"]="material aov",["material_aov"]="{prefix}.albedo"')
elif kind == 'attributes':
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
        if [[ "$kind" == material-lobe-label ]]; then
            if python3 "$NATIVE_TOOLS/provenance.py" run --timeout 120 "$stem" "$stem.rdla" "$mode" "$INST/bin/moonray" -scene_var pixel_samples 4; then
                echo "unsupported lobe-label output unexpectedly rendered natively" >&2
                exit 1
            fi
            grep -E 'Native Metal cannot draw .*material outputs of lobe labels' "$stem.log"
            test -s "$stem-layers.exr"
            continue
        fi
        python3 "$NATIVE_TOOLS/provenance.py" run --timeout 120 "$stem" "$stem.rdla" "$mode" "$INST/bin/moonray" -scene_var pixel_samples 4
        test -s "$stem-layers.exr"
        oiiotool --threads 4 -v --info --stats "$stem-layers.exr" > "$stem.stats"
        grep -E 'channel list|Stats Avg|NanCount|InfCount' "$stem.stats"
    done
    if [[ "$kind" == material-lobe-label ]]; then continue; fi
    python3 - "$kind" <<'PYTHON'
import math, re, sys
from pathlib import Path

kind = sys.argv[1]
def means(mode):
    text = Path(f'out-{kind}-{mode}.stats').read_text()
    channels = re.search(r'channel list: (.*)', text)[1].split(', ')
    expected = (['amount', 'tint.R', 'tint.G', 'tint.B'] if kind == 'attributes' else
                [prefix+prop+'.'+c for prefix in ('D','RD','TD') for prop in ('albedo','color') for c in 'RGB'])
    if kind == 'material-labels':
        expected = [n+'.'+c for n in ('all','paint','selected','left','right','leftPaint','rightPaint','wrong')
                    for c in 'RGB']
    if kind == 'subsurface-properties':
        expected = ['SSmatte','Gmatte','Dmatte'] + [n+'.'+c for n in ('SSradius','SScolor','SSnormal','emission')
                    for c in ('XYZ' if n=='SSnormal' else 'RGB')]
    if kind == 'lobe-properties':
        expected = [n+prop+'.'+c for n in ('G','RG','TG','M','RM','TM','D')
                    for prop in ('color','normal','roughness') if not (n=='D' and prop=='roughness')
                    for c in dict(color='RGB',normal='XYZ',roughness='XY')[prop]]
    if kind == 'specular-guides':
        expected = [n+'albedo.'+c for n in ('G','RG','TG','M','RM','TM','D') for c in 'RGB']
    if kind.startswith('derivatives51-'):
        expected = ['dSdx','dSdy','dTdx','dTdy','wire']
    if kind.startswith('camera-'):
        expected = [n+'.'+c for n in ('dPds','dPdt','motionvec') for c in ('XY' if n == 'motionvec' else 'XYZ')]
    if kind.startswith(('motion-', 'proj-')):
        expected = ['motionvec.X','motionvec.Y']
    if sorted(channels) != sorted(expected):
        raise SystemExit(f'unexpected channels {channels}')
    for stat in ['NanCount','InfCount']:
        counts = re.search(r'Stats '+stat+': (.*)', text)[1].split()
        if len(counts) != len(channels) or any(map(int, counts)):
            raise SystemExit(f'invalid {stat}')
    values = list(map(float, re.search(r'Stats Avg: ([^(]+)', text)[1].split()))
    if len(values) != len(channels) or not all(map(math.isfinite, values)) or max(map(abs, values)) <= 0:
        raise SystemExit('invalid means')
    return dict(zip(channels, values))

cpu, gpu = means('vectorized'), means('metal')
if kind == 'material-labels':
    for name, channel in [('leftPaint', 'R'), ('rightPaint', 'R'), ('left', 'R'), ('right', 'R')]:
        if min(cpu[name+'.'+channel], gpu[name+'.'+channel]) <= .0001:
            raise SystemExit(f'empty label output {name}')
    for values in (cpu, gpu):
        for c in 'RGB':
            if values['wrong.'+c] != 0:
                raise SystemExit(f'nonzero unmatched label output {c}')
            for total, a, b in [('paint','leftPaint','rightPaint'), ('selected','left','right')]:
                if abs(values[total+'.'+c] - values[a+'.'+c] - values[b+'.'+c]) > .00001:
                    raise SystemExit(f'incomplete label partition {total}.{c}')
            if values['all.'+c] <= values['selected.'+c]:
                raise SystemExit(f'unlabeled floor missing from control {c}')
if kind.startswith('derivatives51-'):
    active = ['dSdx','dSdy','dTdy','wire']
    if kind.endswith('-skew'): active.append('dTdx')
    for c in active:
        if abs(cpu[c]) < 1e-6 or abs(gpu[c] - cpu[c]) > max(.00002, .08 * abs(cpu[c])):
            raise SystemExit(f'{c} differs or is empty: {cpu[c]} vs {gpu[c]}')
error = max(abs(cpu[c]-gpu[c]) for c in cpu)
print(f'{kind} maximum absolute channel mean difference {error:.6f}')
if error > .002:
    raise SystemExit('output means differ')
PYTHON
done
