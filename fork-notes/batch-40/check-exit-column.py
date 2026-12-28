#!/usr/bin/env python3
"""Numerically check the exit-bin comparison against the renderer's atan2 formula."""

import itertools
import math
import random
import sys


PI = 3.141592653589793
TAN_PI_OVER_8 = float.fromhex("0x1.a827999fcef32p-2")
TOLERANCE = float.fromhex("0x1p-46")
MIN_MAJOR = float.fromhex("0x1p-976")


def original(x, y):
    angle = math.atan2(y, x)
    return 0 if math.isnan(angle) else math.floor(angle * 8 / PI) & 15


def candidate(x, y):
    ax, ay = abs(x), abs(y)
    steep = ay > ax
    major, minor = (ay, ax) if steep else (ax, ay)
    edge = major * TAN_PI_OVER_8
    tolerance = major * TOLERANCE
    if (major >= MIN_MAJOR and minor > tolerance and major - minor > tolerance
            and abs(minor - edge) > tolerance):
        column = int(minor >= edge)
        if steep:
            column = 3 - column
        if x < 0:
            column = 7 - column
        if y < 0:
            column = 15 - column
        return column, True
    return original(x, y), False


def neighbors(value):
    yield value
    for toward in (-math.inf, math.inf):
        adjusted = value
        for _ in range(512):
            adjusted = math.nextafter(adjusted, toward)
            yield adjusted


def boundaries():
    for maximum in (float.fromhex("0x0.0000000000001p-1022"), sys.float_info.min,
                    MIN_MAJOR, .5, 1, 15, math.ldexp(.75, 1024), sys.float_info.max):
        for minimum in (0, maximum * TAN_PI_OVER_8, maximum):
            for other in neighbors(minimum):
                for sx, sy in itertools.product((-1, 1), repeat=2):
                    yield sx * maximum, sy * other
                    yield sx * other, sy * maximum
    special = (0., -0., 1., -1., math.inf, -math.inf, math.nan)
    yield from itertools.product(special, repeat=2)


def random_directions():
    rng = random.Random(202651)
    for _ in range(100000):
        angle = rng.uniform(-PI, PI)
        scale = math.ldexp(rng.uniform(.5, 1), rng.randrange(-1073, 1024))
        yield scale * math.cos(angle), scale * math.sin(angle)
        yield (math.ldexp(rng.uniform(-1, 1), rng.randrange(-1073, 1024)),
               math.ldexp(rng.uniform(-1, 1), rng.randrange(-1073, 1024)))


def check(directions):
    count = fast = 0
    for x, y in directions:
        expected = original(x, y)
        actual, used_fast = candidate(x, y)
        if actual != expected:
            raise RuntimeError(f"({x.hex()}, {y.hex()}): {actual} != {expected}")
        count += 1
        fast += used_fast
    return count, fast


if __name__ == "__main__":
    for name, directions in (("boundary/special", boundaries()), ("random", random_directions())):
        count, fast = check(directions)
        print(f"{count:,} {name} cases agree with atan2 ({fast:,} used comparisons)")
