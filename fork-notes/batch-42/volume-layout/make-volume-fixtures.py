#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Generate an explicit/implicit Volume Amount comparison from an existing RATS scene."""
import argparse
from pathlib import Path
import re

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('source', type=Path, help='equiangular_mis RATS scene')
parser.add_argument('output', type=Path, help='existing scratch output directory')
args = parser.parse_args()
source = args.source.read_text()

def replace_setting(text, name, value):
    expression = rf'(\["{name}"\]\s*=\s*)\d+,'
    replaced, count = re.subn(expression, rf'\g<1>{value},', text)
    if count != 1:
        raise ValueError(f'Expected one SceneVariables setting for {name}, got {count}')
    return replaced

source = replace_setting(source, 'image_width', 96)
source = replace_setting(source, 'image_height', 48)
source = replace_setting(source, 'pixel_samples', 16)
pattern = r'^(sphereLight([12])\s*=\s*SphereLight\("sphere_light[12]"\) \{)$'

variants = {
    'implicit': None,
    'zero': (0, 0),
    'half': (.5, .5),
    'one': (1, 1),
    'double': (2, 2),
    'negative': (-1, -1),
    'red-only': (1, 0),
    'blue-only': (0, 1),
}
for name, gains in variants.items():
    text = source
    if gains is not None:
        def set_light(match):
            index = int(match[2]) - 1
            return f'{match[1]}\n    ["volume_multiplier"] = {gains[index]},'

        text, count = re.subn(pattern, set_light, text, flags=re.MULTILINE)
        if count != 2:
            raise ValueError(f'Expected two SphereLights, got {count}')
    with (args.output / f'{name}.rdla').open('x') as output:
        output.write(text)
