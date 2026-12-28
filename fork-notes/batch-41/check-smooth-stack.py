#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Compare the merged Layer Walk resolver with a smooth-stack flux oracle.

Each cell averages both directions over equal projected-solid-angle bins.
Azimuth averaging isolates the isotropic response and avoids making a pointwise
claim for the quantized production table. This drives the C++ resolver directly.
"""
import ctypes
import math
import os
import sys

from smooth_stack_reference import Film, SmoothStack

INPUT = ctypes.c_float * 64
TABLE = ctypes.c_float * 387
ROWS = 8
COLUMNS = 16
SUBDIVISIONS = 7


def walk_fixture(layers, rho):
    packed = INPUT(0, 0, 1, 0, 0, 0, rho, rho, rho, .8, .8, .8, 0, .35, 1, 0)
    for index, (ior, millimetres, transmission, roughness) in enumerate(layers):
        begin = 16 + 16 * index
        packed[begin:begin + 16] = (1, ior, roughness, 0, millimetres, 0, 0, 1,
                                    transmission, transmission, transmission, 0, 0, 0, 0, 0)
    packed[31] = 1
    return packed


def sample_mu(row, step):
    return math.sqrt((row + (step + .5) / SUBDIVISIONS) / ROWS)


def assess(resolve, layers, rho):
    packed = walk_fixture(layers, rho)
    films = [
        Film(packed[17 + slot * 16], -math.log(packed[24 + slot * 16]) * packed[20 + slot * 16])
        for slot in range(len(layers))
    ]
    stack = SmoothStack(1, films, films[-1].ior, polarization='scalar')
    # The substrate is directly bonded to the last dielectric; there is no
    # additional dielectric interface beyond the films.
    curves = [
        [stack.from_top(sample_mu(row, step)).transmittance for step in range(SUBDIVISIONS)]
        for row in range(ROWS)
    ]
    transmission = [sum(samples) / len(samples) for samples in curves]
    bottom_return = stack.bottom_return()
    rho = packed[6]
    factor = rho / (films[-1].ior ** 2 * math.pi * (1 - rho * bottom_return))
    exact = [[factor * x * y for y in transmission] for x in transmission]
    estimate = [[0.] * ROWS for _ in range(ROWS)]
    flux_errors = []
    output = TABLE()
    for incoming in range(ROWS):
        for step in range(SUBDIVISIONS):
            mu = sample_mu(incoming, step)
            packed[3], packed[5] = math.sqrt(1 - mu * mu), mu
            resolve(packed, output, 0, 0)
            if not all(math.isfinite(x) and x >= 0. for x in output):
                raise ValueError(f'Non-finite or negative response in bin {incoming}')
            for outgoing in range(ROWS):
                estimate[incoming][outgoing] += sum(
                    output[3 * (outgoing * COLUMNS + column)] for column in range(COLUMNS)
                ) / (math.pi * COLUMNS * SUBDIVISIONS)
            flux_errors.append(abs(output[384] - stack.buried_reflectance(float(packed[5]), rho)))

    count = ROWS * ROWS
    ref_rms = math.sqrt(sum(x * x for row in exact for x in row) / count)
    rms = math.sqrt(sum((estimate[i][j] - exact[i][j]) ** 2
                        for i in range(ROWS) for j in range(ROWS)) / count)
    asymmetry = math.sqrt(sum((estimate[i][j] - estimate[j][i]) ** 2
                              for i in range(ROWS) for j in range(ROWS)) / count)
    return 100 * rms / ref_rms, 100 * asymmetry / ref_rms, max(flux_errors)


def main():
    lib = ctypes.CDLL(sys.argv[1])
    resolve = lib.dwaResolveLayerExit
    resolve.argtypes = INPUT, TABLE, ctypes.c_ssize_t, ctypes.c_ssize_t
    resolve.restype = None
    scenes = (
        ('clear smooth shell', ((1.5, .5, 1, 0),), 1.),
        ('absorbing smooth shell', ((1.5, .5, .4, 0),), .72),
        ('matched buried IOR', ((1.52, .35, .9, 0), (1.52, .2, .5, .42)), .8),
        ('varying IOR, solver only', ((1.52, .35, .9, 0), (1.25, .2, .5, 0),
                                     (1.81, .3, .7, 0)), .8),
    )
    print('fixture\tRMS vs oracle %\tRMS reciprocity residual %\tmax absolute buried flux error')
    for label, layers, rho in scenes:
        error, reciprocity, flux = assess(resolve, layers, rho)
        print(f'{label}\t{error:.3f}\t{reciprocity:.3f}\t{flux:.6f}', flush=True)


if __name__ == '__main__':
    main()
    # The renderer libraries own process-lifetime state.
    os._exit(0)
