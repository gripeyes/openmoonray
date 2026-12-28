#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Compare the merged solver with an exact Beer-weight candidate."""
import importlib.util
import os
from pathlib import Path
import statistics
import subprocess
import sys
import time

spec = importlib.util.spec_from_file_location('compare', sys.argv[1])
bench = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bench)

def cases():
    yield from bench.fixtures()
    for mu in (1, .7, .25, .01, .0001):
        inputs = bench.build_input(mu, (
            (1, 1.5, .18, 0, .5, 0, 0, 1, .9, .4, .1, .7, .9, 1.1, 0, 0),
            (1, 1.35, .22, 0, .2, 0, 0, 1, .8, .95, .9, 0, 0, 0, 0, 0)), False)
        yield 'Veiled overlay layer inputs', inputs

if sys.argv[2] == '--worker':
    resolve = bench.load_resolver(sys.argv[3])
    output = bench.TABLE()
    inputs = list(cases())
    groups = {
        'clear': [values for label, values in inputs if label.startswith(('clear', 'matched', 'smooth-furnace'))],
        'colour': [values for label, values in inputs if label.startswith(('absorbing', 'scattering', 'rough-TIR-metal', 'smooth-TIR', 'masked-middle'))],
        'Veiled': [values for label, values in inputs if label.startswith('Veiled')],
    }
    for values in groups.values():
        for packed in values:
            resolve(packed, output, 0, 0)
    for name, values in groups.items():
        started = time.perf_counter()
        for _ in range(5):
            for packed in values:
                resolve(packed, output, 0, 0)
        print(name, 1000 * (time.perf_counter() - started) / (5 * len(values)), sep='\t', flush=True)
    os._exit(0)

assert len(sys.argv) == 4
values = {}
for i in range(7):
    for index in ((0, 1) if i % 2 == 0 else (1, 0)):
        result = subprocess.check_output((sys.executable, __file__, sys.argv[1],
                                          '--worker', sys.argv[index+2]), text=True)
        for line in result.splitlines():
            group, timing = line.split('\t')
            values.setdefault((group, index), []).append(float(timing))
print('fixture\tbase median ms\tcandidate median ms\tpaired median gain %\tbase range\tcandidate range')
for group in ('clear', 'colour', 'Veiled'):
    base = values[group, 0]
    trial = values[group, 1]
    gain = statistics.median((a-b)/a*100 for a, b in zip(base, trial))
    print(f'{group}\t{statistics.median(base):.4f}\t{statistics.median(trial):.4f}\t{gain:.2f}\t'
          f'{min(base):.4f}–{max(base):.4f}\t{min(trial):.4f}–{max(trial):.4f}')
