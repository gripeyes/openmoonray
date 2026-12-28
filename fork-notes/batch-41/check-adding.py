#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Check the O(layers) smooth-stack prototype against an independent solve."""
import ctypes
import math
import random
import sys

from smooth_stack_reference import Film, SmoothStack, _mean_flux

DOUBLE = ctypes.c_double
POINTER = ctypes.POINTER(DOUBLE)


def run(library):
    power = ctypes.CDLL(library).smoothStackPower
    power.argtypes = ctypes.c_int, POINTER, POINTER, DOUBLE, POINTER, POINTER
    power.restype = ctypes.c_bool

    def solve(etas, depths, mu):
        r, t = DOUBLE(), DOUBLE()
        n = len(depths)
        assert power(n, (DOUBLE * len(etas))(*etas), (DOUBLE * n)(*depths), mu,
                     ctypes.byref(r), ctypes.byref(t))
        assert -1e-14 <= r.value <= 1. + 1e-14 and -1e-14 <= t.value <= 1. + 1e-14
        assert r.value + t.value <= 1. + 1e-14
        return r.value, t.value

    randomizer = random.Random(202651)
    worst_directional, total = 0., 0
    for case in range(600):
        count = case % 4
        if case % 7 == 0:
            etas = (1.33,) * (count + 2)
        else:
            etas = tuple(randomizer.uniform(1., 2.8) for _ in range(count + 2))
        depths = tuple(0. if case % 5 == 0 else randomizer.uniform(0, 6)
                       for _ in range(count))
        stack = SmoothStack(etas[0], tuple(Film(eta, depth)
                                          for eta, depth in zip(etas[1:-1], depths)), etas[-1])
        for mu in (0., 1e-6, .07, .32, .61, .93, 1.):
            for reverse in (False, True):
                oracle = stack.from_bottom(mu) if reverse else stack.from_top(mu)
                got = solve(etas[::-1], depths[::-1], mu) if reverse else solve(etas, depths, mu)
                worst_directional = max(worst_directional, abs(got[0] - oracle.reflectance),
                                        abs(got[1] - oracle.transmittance))
                total += 1
    assert worst_directional < 2e-12
    print(f'{total} directional comparisons, maximum absolute flux error {worst_directional:.3g}')

    # Independent angular solve and common critical-angle integration rule.
    # Integrate the factorized BRDF to check the final white furnace.
    worst_white, worst_reciprocity, worst_buried = 0., 0., 0.
    for etas in ((1., 1.5, 1.5), (1., 2., 1.17, 1.65), (1.33, 1.42, 2.35, 1.14, 1.67)):
        for depth in (0., .3):
            depths = (depth,) * (len(etas) - 2)
            stack = SmoothStack(etas[0], tuple(Film(eta, value)
                                              for eta, value in zip(etas[1:-1], depths)), etas[-1])
            bottom_return = _mean_flux(lambda mu: solve(etas[::-1], depths[::-1], mu)[0], etas[::-1], 64)
            for rho in (.65, 1.):
                scale = (etas[0] / etas[-1]) ** 2 * rho / (math.pi * (1. - rho * bottom_return))

                def value(a, b):
                    first = solve(etas, depths, a)[1]
                    second = solve(etas, depths, b)[1]
                    return scale * (first * second)

                for a, b in ((.09, .93), (.6, .26), (1., .7)):
                    got = value(a, b)
                    worst_reciprocity = max(worst_reciprocity, abs(got - value(b, a)))
                    worst_buried = max(worst_buried, abs(got - stack.buried_brdf(a, b, rho)))
                    integrated = math.pi * _mean_flux(lambda mu: value(a, mu), etas, 64)
                    furnace = solve(etas, depths, a)[0] + integrated
                    if depth == 0. and rho == 1.:
                        worst_white = max(worst_white, abs(furnace - 1.))
                    else:
                        assert 0. <= furnace <= 1. + 1e-10
    assert worst_reciprocity < 2e-12 and worst_buried < 2e-12 and worst_white < 2e-10
    print(f'Buried BRDF max absolute error {worst_buried:.3g}, reciprocity residual '
          f'{worst_reciprocity:.3g}, white furnace residual {worst_white:.3g}')


if __name__ == '__main__':
    run(sys.argv[1])
