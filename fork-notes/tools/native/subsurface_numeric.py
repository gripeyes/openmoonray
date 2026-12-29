"""Independent checks for diffusion profiles and legacy acceptance weighting."""
from math import exp, log, pi, sqrt, comb, isclose


def check_diffusion():
    f = -1.4399 + .7099 + .6681 + .0636
    factor = 1 + 4/3 * (1+f)/(1-f)
    # Integrate each radial profile on a logarithmic grid in units of d.
    step = .001
    for alpha in (.01, .5, .99):
        zr = sqrt(3*(1-alpha))
        zv = factor*zr
        expected = .5*alpha*(exp(-zr)+exp(-zv))
        dipole = normalized = 0.
        for i in range(-20000, 6000):
            r = exp(step*(i+.5))
            area = 2*pi*r*r*step
            for z in (zr,zv):
                d = sqrt(r*r+z*z)
                dipole += area * alpha/(4*pi) * z*(d+1)*exp(-d)/d**3
            # The continuous normalized profile before the CPU near-zero radius floor.
            normalized += area*(exp(-r)+exp(-r/3))/(8*pi*r)
        assert isclose(dipole, expected, abs_tol=1e-8)
        assert isclose(normalized, 1., abs_tol=1e-8)
        print(f'alpha {alpha} dipole {dipole:.8f} normalized {normalized:.8f}')


def check_trials():
    # The CPU divides by the number accepted. Conditional on acceptance,
    # an exchangeable sample has the conditional mean of all accepted trials.
    for n in (1, 2, 4, 9, 64):
        for p in (.01, .35, .9, 1.):
            accepted = sum(comb(n,k)*p**k*(1-p)**(n-k) for k in range(1,n+1))
            first = sum((1-p)**k*p for k in range(n))
            assert isclose(accepted, first, abs_tol=1e-12)
    print('20 acceptance probabilities agree')


if __name__ == '__main__':
    check_diffusion()
    check_trials()
