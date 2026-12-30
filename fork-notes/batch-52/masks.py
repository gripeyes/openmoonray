"""Numerical models of source expressions; Python double precision, not GPU execution."""
import itertools
import random

EPS = 1e-6
AXES = ((1,0,0),(0,1,0),(0,0,1),(0,1,1),(1,0,1),(1,1,0),(1,1,1))

def clamp(x):
    return min(1., max(0., x))

def source(rgb, tol):
    c = tuple(map(clamp, rgb))
    if all(abs(x) <= EPS for x in c):
        return -1, 0.
    projections = []
    distances = []
    for axis in AXES:
        scale = sum(x*y for x,y in zip(c,axis))/sum(axis)
        p = tuple(scale*y for y in axis)
        projections.append(p)
        distances.append(sum((x-y)**2 for x,y in zip(c,p)))
    first = second = 1.
    for d in distances:
        if d <= first:
            second, first = first, d
        elif d < second:
            second = d
    if abs(first+second) <= EPS:
        return -1, 0.
    i = next((i for i,d in enumerate(distances) if abs(first-d) <= EPS), -1)
    if i < 0:
        return -1, 0.
    p = projections[i][AXES[i].index(1)] * second/(first+second)
    return i, p if 1.-p <= clamp(tol) else 0.

def native(rgb, tol):
    x,y,z = c = tuple(map(clamp, rgb))
    white = (x+y+z)/3.
    pair = ((y+z)*.5,(z+x)*.5,(x+y)*.5)
    primary = (y*y+z*z,z*z+x*x,x*x+y*y)
    secondary = tuple(c[i]*c[i]+(c[(i+1)%3]-pair[i])**2+
                      (c[(i+2)%3]-pair[i])**2 for i in range(3))
    d = primary + secondary + (sum((v-white)**2 for v in c),)
    first = second = 1.
    for v in d:
        second = min(second,max(first,v))
        first = min(first,v)
    if first+second <= EPS:
        return -1, 0.
    for i,v in enumerate(d):
        if abs(first-v) > EPS:
            continue
        p = (c + pair + (white,))[i] * (second/(first+second))
        return i, p if 1.-p <= clamp(tol) else 0.
    return -1, 0.

def main():
    rng = random.Random(52)
    grid = list(itertools.product((-8.,0.,1e-8,1e-4,.001,.1,.5,.9,1.,8.),repeat=3))
    cases = grid + [tuple(rng.uniform(-2,4) for _ in range(3)) for _ in range(10000-len(grid))]
    mismatches = 0
    for rgb in cases:
        for tol in (0., .25, .75, 1., 2.):
            a,p = source(rgb,tol)
            b,q = native(rgb,tol)
            # Native returns only the selected mask, so compare all seven outputs.
            if any(abs((p if a==i else 0.)-(q if b==i else 0.)) > 1e-9 for i in range(7)):
                mismatches += 1
                if mismatches <= 5:
                    print('mismatch',rgb,tol,(a,p),(b,q))
    print(f'{len(cases)} RGB cases, {len(cases)*5} tolerance cases, {mismatches} mismatches')
    return bool(mismatches)

if __name__ == '__main__':
    raise SystemExit(main())
