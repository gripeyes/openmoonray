#!/usr/bin/env python3
"""Check C++/ISPC light layouts against held volume-amount sources."""
from pathlib import Path
import shlex
import subprocess
import sys

repo = Path(sys.argv[1]).resolve()
build = Path(sys.argv[2]).resolve()
scratch = Path(__file__).parent
moonray = repo / 'moonray/moonray'
light_dir = moonray / 'lib/rendering/pbr/light'
staging = scratch / 'include/moonray/rendering/pbr/light'
staging.mkdir(parents=True, exist_ok=True)
baseline = scratch / 'baseline/moonray/rendering/pbr/light'
baseline.mkdir(parents=True, exist_ok=True)

types = (
    ('Light','LIGHT'), ('LocalParamLight','LOCAL_PARAM_LIGHT'), ('CylinderLight','CYLINDER_LIGHT'),
    ('DiskLight','DISK_LIGHT'), ('DistantLight','DISTANT_LIGHT'), ('EnvLight','ENV_LIGHT'),
    ('RectLight','RECT_LIGHT'), ('PortalLight','PORTAL_LIGHT'),
    ('SphereLight','SPHERE_LIGHT'), ('SpotLight','SPOT_LIGHT'), ('MeshLight','MESH_LIGHT'),
)
for source in (*light_dir.glob('*.h'), *light_dir.glob('*.hh')):
    for folder in (staging, baseline):
        (folder / source.name).write_bytes(source.read_bytes())
for filename in ('Light.h', 'Light.hh'):
    for path, ref in ((staging, '0dc855c'), (baseline, '437cede')):
        result = subprocess.check_output(('git', '-C', moonray, 'show',
                                          f'{ref}:lib/rendering/pbr/light/{filename}'))
        (path / filename).write_bytes(result)

pbr_build = build / 'obj/moonray/moonray/lib/rendering/pbr/CMakeFiles'

def flags(path, keys):
    assignments = dict(line.split(' = ', 1) for line in path.read_text().splitlines() if ' = ' in line)
    return [arg for key in keys for arg in shlex.split(assignments[key])]

ispc_recipe = pbr_build / 'rendering_pbr_ispc_02.dir'
ispc = flags(ispc_recipe / 'flags.make', ('ISPC_DEFINES','ISPC_FLAGS'))
ispc += shlex.split((ispc_recipe / 'includes_ISPC.rsp').read_text())
cxx = flags(pbr_build / 'rendering_pbr.dir/flags.make', ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS'))
probe_ispc = scratch / 'probe.ispc'
probe_ispc.write_text('#include "MeshLight.isph"\n'
                      'export uniform uint32_t LightFilterList_hudValidation(uniform bool verbose) '
                      '{ LIGHT_FILTER_LIST_VALIDATION; }\n' + '\n'.join(
    f'export uniform uint32_t probe{cls}(uniform bool verbose) {{ {macro}_VALIDATION; }}'
    for cls, macro in types) + '\n')

def build_probe(label, folder):
    header = scratch / f'probe-{label}.h'
    obj = scratch / f'probe-{label}.o'
    for filename in ('Light.isph', 'MeshLight.isph'):
        (folder / filename).write_bytes((light_dir / filename).read_bytes())
    subprocess.run(['/Applications/MoonRay/installs/bin/ispc', '-I'+str(folder.parents[3]), '-I'+str(folder),
                    '-I'+str(build / 'src/moonray/moonray/include/moonray/rendering/pbr/light'),
                    *ispc, '-h', header, '-o', obj, probe_ispc], check=True)
    cpp = scratch / f'probe-{label}.cc'
    lines = [f'#include "{header.name}"', '#include <cstdio>']
    lines += [f'#include <moonray/rendering/pbr/light/{cls}.h>' for cls, _ in types if cls != 'LocalParamLight']
    lines += ['int main() {', '    int failures = 0;']
    for cls, _ in types:
        lines += [f'    const auto cpp{cls} = moonray::pbr::{cls}::hudValidation(false);',
                  f'    const auto ispc{cls} = ispc::probe{cls}(false);',
                  f'    std::printf("{label}\\t{cls}\\t%08x\\t%08x\\n", cpp{cls}, ispc{cls});',
                  f'    failures += cpp{cls} != ispc{cls};']
    lines += ['    return failures != 0;', '}']
    cpp.write_text('\n'.join(lines) + '\n')
    exe = scratch / f'probe-{label}'
    subprocess.run(['c++', '-I'+str(folder.parents[3]), *cxx, '-Wl,-dead_strip',
                    cpp, obj, '-o', exe], check=True)
    subprocess.run([exe], check=True)

build_probe('baseline', baseline)
build_probe('candidate', staging)
