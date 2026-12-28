#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Check the affine response of fixed-sample Volume Amount renders in linear RGB."""
import argparse
from pathlib import Path
import subprocess
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('oiio_bin', type=Path, help='directory containing oiiotool and idiff')
parser.add_argument('render_dir', type=Path, help='directory containing the eight named EXRs')
parser.add_argument('--tolerance', type=float, required=True, help='maximum absolute linear RGB error')
args = parser.parse_args()
tool = args.oiio_bin / 'oiiotool'
diff = args.oiio_bin / 'idiff'
names = ('implicit', 'zero', 'half', 'one', 'double', 'negative', 'red-only', 'blue-only')

def compare(first, second, want_pass=True):
    result = subprocess.run([diff, '-fail', str(args.tolerance), '-warn', str(args.tolerance),
                             first, second], capture_output=True, text=True)
    if want_pass and result.returncode:
        raise SystemExit(result.stdout + result.stderr)
    if not want_pass and (result.returncode != 2 or 'FAILURE' not in result.stdout):
        raise SystemExit('Zero and one must differ by more than tolerance.\n' +
                         result.stdout + result.stderr)

with tempfile.TemporaryDirectory(prefix='rgb-', dir=args.render_dir) as temporary:
    directory = Path(temporary)
    images = {name: directory / f'{name}.exr' for name in names}
    for name in names:
        subprocess.run([tool, args.render_dir / f'{name}.exr', '--ch', 'R,G,B',
                        '-d', 'float', '-o', images[name]], check=True)
    compare(images['zero'], images['one'], want_pass=False)
    compare(images['one'], images['implicit'])
    compare(images['zero'], images['negative'])
    for name, gain in (('half', '0.5'), ('double', '2')):
        expected = directory / f'{name}-expected.exr'
        subprocess.run([tool, images['one'], images['zero'], '--sub', '--mulc', gain,
                        images['zero'], '--add', '-d', 'float', '-o', expected], check=True)
        compare(expected, images[name])
    for name in ('red-only', 'blue-only'):
        compare(images['zero'], images[name], want_pass=False)
        compare(images['one'], images[name], want_pass=False)
    all_lights = directory / 'combined-expected.exr'
    subprocess.run([tool, images['red-only'], images['blue-only'], '--add', images['zero'],
                    '--sub', '-d', 'float', '-o', all_lights], check=True)
    compare(all_lights, images['one'])
    print('Nonzero signal, default, clamp, scaling and two-light composition passed.')
