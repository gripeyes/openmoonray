"""Sample the Metal thickness atlas error away from fitted probes against the Airy response."""
import cmath
import functools
import math
import pathlib
import sys

data_path = pathlib.Path(sys.argv[1])
data = [[float(v) for v in line.strip()[1:-2].split(',')]
        for line in data_path.read_text().splitlines() if line.lstrip().startswith('{')]
if len(sys.argv) > 2:
    types = pathlib.Path(sys.argv[2]).read_text()
    step = int(types.split('kFilmStepNm = ', 1)[1].split(',', 1)[0])
else:
    step = 5
rgb_from_xyz = ((3.2404542, -1.5371385, -.4985314),
                (-.969266, 1.8760108, .041556),
                (.0556434, -.2040259, 1.0572252))
weights = [tuple(sum(x * y for x, y in zip(rgb, d[1:4])) for rgb in rgb_from_xyz)
           for d in data]

def fresnel_terms(mu, film_ior, substrate):
    q = 1 - mu**2
    y = math.sqrt(film_ior**2 - q)
    z = cmath.sqrt(substrate**2 - q)
    s_front = (mu - y) / (mu + y)
    s_back = (y - z) / (y + z)
    p_front = (film_ior**2 * mu - y) / (film_ior**2 * mu + y)
    p_back = (substrate**2 * y - film_ior**2 * z) / (substrate**2 * y + film_ior**2 * z)
    return y, s_front, s_back, p_front, p_back

def power(coefficients, nm, thickness):
    y, s_front, s_back, p_front, p_back = coefficients
    phasor = cmath.exp(4j * math.pi * thickness * y / nm)
    sr, pr = s_back * phasor, p_back * phasor
    return .5 * (abs((s_front + sr) / (1 + s_front * sr))**2 +
                 abs((p_front + pr) / (1 + p_front * pr))**2)

def test(label, substrates, stride):
    worst = (0., None)
    deepest, refused = 0, 0
    for index in (1., 1.4, 1.8, 2.2, 2.6, 3.):
        for mu in (.00048828125, .03125, .15, .4, .65, .9, 1.):
            channel = []
            for c in range(3):
                w = [(d[0], row[c], fresnel_terms(mu, index, n[c]))
                     for d, row, n in zip(data[::stride], weights[::stride], substrates[::stride])]
                white = sum(weight for _, weight, _ in w)
                channel.append([(nm, weight / white, terms) for nm, weight, terms in w])

            @functools.lru_cache(maxsize=None)
            def rgb(thickness):
                return tuple(min(1., max(0., sum(w * power(terms, nm, thickness)
                                                for nm, w, terms in spectral)))
                             for spectral in channel)

            def error(lo, hi, part):
                sample = lo + part * (hi - lo)
                exact = rgb(sample)
                difference = max(abs(x - (a + part * (b - a)))
                                 for x, a, b in zip(exact, rgb(lo), rgb(hi)))
                return difference, sample

            def verify(lo, hi, depth):
                nonlocal deepest, refused, worst
                deepest = max(depth, deepest)
                if max(error(lo, hi, p)[0] for p in (.25, .5, .75)) > .00075:
                    if depth == 8:
                        refused += 1
                        return
                    mid = (lo + hi) / 2
                    verify(lo, mid, depth + 1)
                    verify(mid, hi, depth + 1)
                    return
                for part in (.125, .375, .625, .875):
                    difference, sample = error(lo, hi, part)
                    if difference > worst[0]:
                        worst = (difference, (index, mu, sample))

            for lo in sorted({i // step * step for i in (0, 25, 85, 145, 245, 385, 595, 955, 1435, 1995)}):
                verify(lo, lo + step, 0)
    print(label, f'{worst[0]:.6f}', worst[1], 'deepest', deepest, 'refused intervals', refused, flush=True)


for source in range(2, 7):
    test(f'measured {source}', [(complex(d[2 * source], d[2 * source + 1]),) * 3 for d in data], 1)
for label, n in [('dielectric 1.5', (1.5,) * 3), ('dielectric 10', (10.,) * 3),
                 ('direct RGB', (.2+3.9j, .9+2.45j, 1.1+2.14j)),
                 ('high-index and low-loss direct RGB', (100.+0j, .001+0j, .1+.01j))]:
    test(label, [n] * len(data), 5)
