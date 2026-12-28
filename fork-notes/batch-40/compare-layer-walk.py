#!/usr/bin/env python3
"""Compare all 387 float32 Layer Walk table values through the shared entry point."""

import ctypes
import math
import os
import statistics
import struct
import subprocess
import sys
import time


INPUT = ctypes.c_float * 64
TABLE = ctypes.c_float * 387


def build_input(mu, stack, metal=False):
    p = INPUT()
    lateral = math.sqrt(1 - mu * mu)
    rho = (.74, .41, .18) if metal else (1, 1, 1)
    p[:16] = (
        0, 0, 1, lateral * .8, lateral * .6, mu,
        *rho, .92, .87, .76, int(metal), .38, 1, 0,
    )
    for slot, layer in enumerate(stack):
        begin = 16 + 16 * slot
        p[begin:begin + 16] = layer
    p[31] = 1
    return p


def fixtures():
    def film(mask, ior, rough, *,
             normal=(0, 0, 1), aniso=0, thickness=.25, tint=(1, 1, 1),
             scatter=(0, 0, 0), phase=0):
        return (mask, ior, rough, aniso, thickness, *normal, *tint, *scatter, phase, 0)

    stacks = (
        ("smooth-furnace", (film(1, 1.52, 0),), False),
        ("clear", (film(1, 1.52, .23),), False),
        ("matched", (film(1, 1.52, .23), film(1, 1.52, .67)), False),
        ("absorbing", (film(.73, 1.52, .2, tint=(.95, .63, .28)),
                       film(.53, 1.25, .48, tint=(.2, .78, .97))), False),
        ("scattering", (film(.62, 1.48, .23, scatter=(1.15, 1.15, .55), phase=.35),
                        film(.54, 2.01, .35, scatter=(.75, .40, 1.01), phase=-.17),
                        film(.81, 1.22, .08, tint=(.67, .91, .44))), False),
        ("smooth-TIR", (film(1, 2.4, 0),
                        film(1, 1.12, 0, normal=(-.37, -.14, .918), tint=(.8, .2, .6))), False),
        ("rough-TIR-metal", (film(.89, 2.4, .44, aniso=.71),
                             film(.63, 1.12, .53, normal=(-.45, -.18, .8755)),
                             film(.49, 2.07, .19, tint=(.73, .85, .91))), True),
        ("masked-middle", (film(.77, 1.67, .4), film(0, 1.05, .55),
                           film(.66, 2.11, .38, tint=(.76, .9, .93))), False),
    )
    for name, stack, metal in stacks:
        for mu in (1, .7, .25, .01, .0001):
            yield f"{name}, cos(view)={mu}", build_input(mu, stack, metal)


def load_resolver(path):
    resolve = ctypes.CDLL(path).dwaResolveLayerExit
    resolve.argtypes = (INPUT, TABLE, ctypes.c_ssize_t, ctypes.c_ssize_t)
    resolve.restype = None
    return resolve


def evaluate(path):
    resolve = load_resolver(path)
    for name, p in fixtures():
        out = TABLE()
        resolve(p, out, 0, 0)
        if not all(math.isfinite(x) and x >= 0 for x in out):
            raise RuntimeError(f"{path}: invalid table value for {name}")
        if name.startswith("smooth-furnace"):
            ratio = 1 / p[17]
            cos_i = p[5]
            cos_t = math.sqrt(1 - ratio * ratio * (1 - cos_i * cos_i))
            s = (ratio * cos_i - cos_t) / (ratio * cos_i + cos_t)
            q = (cos_i - ratio * cos_t) / (cos_i + ratio * cos_t)
            expected = 1 - (s * s + q * q) / 2
            if any(abs(flux - expected) > 2e-5 for flux in out[384:]):
                raise RuntimeError(f"{path}: unexpected white furnace flux for {name}")
        sys.stdout.buffer.write(bytes(out))


def compare(stock, candidate):
    def capture(path):
        return subprocess.check_output((sys.executable, __file__, "--data", path))

    baseline = capture(stock)
    trial = capture(candidate)
    labels = [name for name, _ in fixtures()]
    table_size = ctypes.sizeof(TABLE)
    if len(baseline) != len(trial) or len(baseline) != len(labels) * table_size:
        raise RuntimeError("Unexpected table data size")
    if baseline == trial:
        print(f"{len(labels)} tables, {len(labels) * 387:,} float32 entries: bit-identical")
        print("Five smooth white furnace angles agree with analytical transmission.")
        return 0
    for i, label in enumerate(labels):
        begin = i * table_size
        end = begin + table_size
        stock_table, candidate_table = baseline[begin:end], trial[begin:end]
        if stock_table != candidate_table:
            maximum = max(abs(a - b) for a, b in zip(struct.unpack("=387f", stock_table),
                                                     struct.unpack("=387f", candidate_table)))
            print(f"{label}: different, max absolute error {maximum:.9g}")
    return 1


def time_tables(path):
    resolve = load_resolver(path)
    inputs = [p for _, p in fixtures()]
    out = TABLE()
    for p in inputs:
        resolve(p, out, 0, 0)
    start = time.perf_counter()
    for _ in range(3):
        for p in inputs:
            resolve(p, out, 0, 0)
    print(1000 * (time.perf_counter() - start) / (3 * len(inputs)), flush=True)


def benchmark(stock, candidate):
    timings = {path: [] for path in (stock, candidate)}
    for i in range(7):
        for path in ((stock, candidate) if i % 2 == 0 else (candidate, stock)):
            result = subprocess.check_output((sys.executable, __file__, "--timing", path))
            timings[path].append(float(result))
    for name, path in (("stock", stock), ("candidate", candidate)):
        runs = timings[path]
        print(f"{name} ms/table: median {statistics.median(runs):.4f}, "
              f"range {min(runs):.4f}–{max(runs):.4f}")


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--bench":
        benchmark(*sys.argv[2:])
        raise SystemExit(0)
    if len(sys.argv) != 3:
        raise SystemExit(f"Usage: {sys.argv[0]} [--bench] BASELINE_DSO CANDIDATE_DSO")
    if sys.argv[1] == "--timing":
        time_tables(sys.argv[2])
        os._exit(0)
    if sys.argv[1] == "--data":
        evaluate(sys.argv[2])
        sys.stdout.buffer.flush()
        # Renderer libraries own process-lifetime state and can fault during dlclose.
        os._exit(0)
    else:
        raise SystemExit(compare(*sys.argv[1:]))
