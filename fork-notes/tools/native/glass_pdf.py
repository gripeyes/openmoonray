"""Numerical cross-check of NativeSurface.h rough transmission, using only Python.

Compare solid-angle integration of the mixture PDF with a forward quadrature
over samples. Count rejected draws as zero. Check mass and the first moment
in the incident plane to avoid passing a reflected distribution.
"""
from math import cos, exp, log, pi, sqrt


def check(eta, co, alpha, n=480):
    so = sqrt(1 - co * co)
    width = alpha * (1.2 - .2 * sqrt(co))
    share = min(.25, alpha * (.25 + .5 * (1 - co)))
    azimuth = [cos(2 * pi * (i + .5) / n) for i in range(n)]
    mass = moment = samples = sampled_moment = 0.
    for j in range(n):
        u = (j + .5) / n
        cm = 1 / sqrt(1 - width * width * log(1 - u))
        sm = sqrt(1 - cm * cm)
        for cp in azimuth:
            # Solid angle on the lower hemisphere. Reconstruct the facet.
            x = sqrt(1 - u * u) * cp
            cosine = so * x - co * u
            length = sqrt(eta * eta + 1 + 2 * eta * cosine)
            sign = 1 if eta > 1 else -1
            mz = sign * (eta * co - u) / length
            mo = sign * (eta + cosine) / length
            mi = -sign * (eta * cosine + 1) / length
            if min(mz, mo, mi) > 0:
                t = mz * mz
                d = exp((t - 1) / (t * width ** 2)) / (pi * width ** 2 * t * t)
                density = (1 - share) * d * mz * mi / length ** 2 + share * u / pi
                mass += 2 * pi * density
                moment += 2 * pi * density * x
                # Integrate the cosine branch on this same support.
                samples += share * 2 * u
                sampled_moment += share * 2 * u * x
            # Forward Beckmann sample and refraction, without a Jacobian.
            mx = sm * cp
            c = mx * so + cm * co
            discriminant = 1 - eta ** 2 * (1 - c * c)
            if c > 0 and discriminant > 0:
                k = eta * c - sqrt(discriminant)
                if k * cm < eta * co:
                    samples += 1 - share
                    sampled_moment += (1 - share) * (k * mx - eta * so)
    error = max(abs(mass - samples), abs(moment - sampled_moment)) / n ** 2
    print(f'eta={eta:.4f} cos={co} alpha={alpha} mass={mass/n**2:.6f} max error={error:.6f}')
    if not error < .002:
        raise ValueError('inconsistent glass PDF')


if __name__ == '__main__':
    for ratio in (1 / 1.5, 1.5):
        for angle in (.55, .91):
            check(ratio, angle, .36)
