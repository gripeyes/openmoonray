"""Numerically check Fabric's proposal and furnace with deterministic quadrature.

Pass NativeSurface.h, BsdfDwaFabric.cc and BsdfFabric.isph as arguments.
This mirrors the Metal arithmetic in Python and reads all three source tables.
"""
import math
import re
import sys
from pathlib import Path


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def normalize(a):
    length = math.sqrt(dot(a, a))
    return tuple(x / length for x in a)


def thread_axis(angle):
    return math.cos(angle), 0., math.sin(angle)


def fabric(wo, wi, thread, exponent, scale):
    if min(wo[2], wi[2]) <= 1e-6:
        return 0., 0.
    h = normalize(tuple(o + i for o, i in zip(wo, wi)))
    ho = dot(h, wo)
    if ho <= 1e-6:
        return 0., 0.
    axis_cosine = abs(dot(h, thread))
    pdf = (exponent + 1) * max(0., 1 - axis_cosine) ** exponent / (8 * math.pi * ho)
    f = scale * (1 - min(axis_cosine, .99)) ** exponent
    return pdf, f


def sample_metal(wo, thread, exponent, u, v):
    cosine = math.copysign(1 - abs(2 * u - 1) ** (1 / (exponent + 1)), u - .5)
    sine = math.sqrt(1 - cosine * cosine)
    azimuth = 2 * math.pi * v
    x, y = sine * math.cos(azimuth), sine * math.sin(azimuth)
    tx, _, tz = thread
    h = (cosine * tx - x * tz, y, cosine * tz + x * tx)
    # Reflecting about H or -H gives the same direction.
    twice_ho = 2 * dot(h, wo)
    return tuple(twice_ho * a - b for a, b in zip(h, wo))


def sample_cpu(wo, thread, exponent, u, v):
    theta_o = math.asin(max(-.99, min(.99, dot(thread, wo))))
    theta_h = math.asin(1 - u ** (1 / (exponent + 1)))
    theta_i = 2 * (-theta_h if v < .5 else theta_h) - theta_o
    phi = math.pi * v
    return (math.sin(theta_i), math.cos(theta_i) * math.cos(phi),
            math.cos(theta_i) * math.sin(phi))


def above_hemisphere(n):
    azimuths = [(math.cos(2 * math.pi * (k + .5) / (2 * n)),
                 math.sin(2 * math.pi * (k + .5) / (2 * n))) for k in range(2 * n)]
    for j in range(n):
        z = (j + .5) / n
        radius = math.sqrt(1 - z * z)
        for cx, cy in azimuths:
            yield radius * cx, radius * cy, z


def quadrature(wo, thread, exponent, scale, n=256):
    integral = [0.] * 5
    reciprocal_error = 0.
    for wi in above_hemisphere(n):
        pdf, value = fabric(wo, wi, thread, exponent, scale)
        integral[0] += pdf
        for axis in range(3):
            integral[axis + 1] += pdf * wi[axis]
        integral[4] += value * wi[2]
        _, reverse = fabric(wi, wo, thread, exponent, scale)
        reciprocal_error = max(reciprocal_error, abs(value - reverse))
    assert reciprocal_error < 1e-12
    return tuple(value * math.pi / (n * n) for value in integral)


def sample_moments(sampler, wo, thread, exponent, n=256):
    moment = [0.] * 4
    for j in range(n):
        for k in range(n):
            wi = sampler(wo, thread, exponent, (j + .5) / n, (k + .5) / n)
            if wi[2] <= 1e-6:
                continue
            moment[0] += 1
            for axis in range(3):
                moment[axis + 1] += wi[axis]
    return tuple(value / (n * n) for value in moment)


def source_table(path, name):
    text = Path(path).read_text()
    table = re.search(name + r'[^=]*=\s*\{([^}]+)\}', text)[1]
    return [float(x) for x in re.findall(r'([\d.]+)f', table)]


metal, cpp, ispc = sys.argv[1:]
scales = source_table(metal, 'kFabricNormalization')
assert scales == source_table(cpp, 'precomputedDwaFabricNormalizationFactor')[:30]
assert scales == source_table(ispc, 'precomputedDwaFabricNormalizationFactor')[:30]
print('elevation viewZ exp pdf_mass sample_mass moment_error cpu_moment_error furnace')
for tilt_deg, view, exponent in (
    (0, (0., 0., 1.), 1),
    (0, (.64, -.32, .7), 3),
    (0, (.9, .2, .4), 28),
    (28, (.64, -.32, .7), 13),
    (-52, (.1, .98, .15), 28),
    (89, (.8, .2, .56), 3),
):
    wo = normalize(view)
    thread = thread_axis(math.radians(tilt_deg))
    pdf = quadrature(wo, thread, exponent, scales[exponent - 1])
    sampled = sample_moments(sample_metal, wo, thread, exponent)
    cpu = sample_moments(sample_cpu, wo, thread, exponent)
    error = max(abs(a - b) for a, b in zip(pdf[:4], sampled))
    cpu_error = max(abs(a - b) for a, b in zip(pdf[:4], cpu))
    print(f'{tilt_deg:9} {wo[2]:5.3f} {exponent:3} {pdf[0]:8.5f} '
          f'{sampled[0]:11.5f} {error:12.5f} {cpu_error:16.5f} {pdf[4]:7.4f}')
    assert 0. < pdf[0] < 1. and error < .005
