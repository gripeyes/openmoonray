# SPDX-License-Identifier: Apache-2.0
"""Numerical reference for a buried Lambert reflector in a smooth dielectric stack.

Planes are parallel, laterally infinite and smooth. All cosines are positive
relative to the local hemispheres, and finite films have normal optical
depth sigma_a * thickness (metres). The exterior and medium immediately
above the Lambert reflector have no propagation loss. The reflector has
albedo rho and fully depolarizes; no light is transmitted below it.

This is incoherent power transport. It omits interference, rough interfaces,
volume scattering and displacement. The scalar mode averages Fresnel power
at each encounter, matching scalar Fresnel transport. The resolved mode
preserves the s and p channels until a Lambert bounce. Every round trip
that avoids the Lambert reflector is an exterior mirror delta.
"""

from dataclasses import dataclass
from functools import lru_cache
import math
from typing import NamedTuple


class Film(NamedTuple):
    ior: float
    optical_depth: float = 0.0


class Powers(NamedTuple):
    reflectance: float
    transmittance: float
    absorptance: float


def _fresnel(eta_a, mu_a, eta_b, mu_b, polarization):
    if eta_a == eta_b:
        return 0.0, 1.0

    def power_pair(a, b):
        denominator = (a + b) ** 2
        return (a - b) ** 2 / denominator, 4.0 * a * b / denominator

    s = power_pair(eta_a * mu_a, eta_b * mu_b)
    p = power_pair(eta_b * mu_a, eta_a * mu_b)
    if polarization == "s":
        return s
    if polarization == "p":
        return p
    return (s[0] + p[0]) / 2.0, (s[1] + p[1]) / 2.0


def _solve(matrix, rhs):
    """Gaussian elimination with partial pivoting for the interface equations."""
    size = len(rhs)
    for column in range(size):
        pivot = max(range(column, size), key=lambda row: abs(matrix[row][column]))
        matrix[column], matrix[pivot] = matrix[pivot], matrix[column]
        rhs[column], rhs[pivot] = rhs[pivot], rhs[column]
        diagonal = matrix[column][column]
        for row in range(column + 1, size):
            if matrix[row][column] == 0.0:
                continue
            factor = matrix[row][column] / diagonal
            for index in range(column + 1, size):
                matrix[row][index] -= factor * matrix[column][index]
            rhs[row] -= factor * rhs[column]

    solution = [0.0] * size
    for row in range(size - 1, -1, -1):
        tail = math.fsum(matrix[row][index] * solution[index]
                         for index in range(row + 1, size))
        solution[row] = (rhs[row] - tail) / matrix[row][row]
    return solution


def _directional(etas, depths, mu, polarization):
    sin_squared = (1.0 - mu) * (1.0 + mu)
    cosines = [mu if eta == etas[0] else
               math.sqrt(max(0.0, 1.0 - sin_squared * (etas[0] / eta) ** 2))
               for eta in etas]

    # At a TIR boundary or mismatched grazing incidence the transmission
    # is zero. Keep that interface and discard unilluminated ports, which
    # could otherwise leave a singular isolated cavity.
    blocked = next((index for index in range(1, len(etas))
                    if etas[index] != etas[index - 1]
                    and (cosines[index - 1] == 0.0 or cosines[index] == 0.0)), None)
    interfaces = len(etas) - 1 if blocked is None else blocked
    attenuation = []
    loss = []
    for depth, cosine in zip(depths[:interfaces - 1], cosines[1:interfaces]):
        distance_depth = depth / cosine if cosine > 0 else (math.inf if depth else 0)
        attenuation.append(math.exp(-distance_depth))
        loss.append(-math.expm1(-distance_depth))

    # Power outgoing downward and upward at interface j is (d_j, u_j).
    # If a_j, b_j are its incident powers, d_j = T*a_j + R*b_j and
    # u_j = R*a_j + T*b_j. The neighboring outputs supply a_j = A*d_(j-1)
    # and b_j = A*u_(j+1), with unit exterior injection and zero far injection.
    n = 2 * interfaces
    matrix = [[0.0] * n for _ in range(n)]
    rhs = [0.0] * n
    for j in range(interfaces):
        down = 2 * j
        up = down + 1
        matrix[down][down] = matrix[up][up] = 1.0
        if j + 1 == blocked:
            reflectance, transmittance = 1.0, 0.0
        else:
            reflectance, transmittance = _fresnel(
                etas[j], cosines[j], etas[j + 1], cosines[j + 1], polarization)
        if j == 0:
            rhs[down], rhs[up] = transmittance, reflectance
        else:
            matrix[down][down - 2] = -transmittance * attenuation[j - 1]
            matrix[up][down - 2] = -reflectance * attenuation[j - 1]
        if j < interfaces - 1:
            matrix[down][up + 2] = -reflectance * attenuation[j]
            matrix[up][up + 2] = -transmittance * attenuation[j]

    outgoing = _solve(matrix, rhs)
    absorbed = math.fsum(a * (outgoing[2 * j] + outgoing[2 * j + 3])
                         for j, a in enumerate(loss))
    return Powers(outgoing[1], outgoing[-2], absorbed)


@lru_cache(maxsize=8)
def _gauss_legendre(order):
    """Nodes and weights on [0,1], computed from Legendre roots."""
    if order < 2:
        raise ValueError("quadrature order must be at least two")

    def polynomial_and_derivative(x):
        previous, value = 1.0, x
        for degree in range(2, order + 1):
            previous, value = value, ((2 * degree - 1) * x * value
                                      - (degree - 1) * previous) / degree
        return value, order * (previous - x * value) / (1.0 - x * x)

    nodes = []
    for index in range(1, (order + 1) // 2 + 1):
        root = math.cos(math.pi * (index - 0.25) / (order + 0.5))
        for _ in range(12):
            value, derivative = polynomial_and_derivative(root)
            step = value / derivative
            root -= step
            if abs(step) < 2e-15:
                break
        else:
            raise ArithmeticError("Legendre root did not converge")
        _, derivative = polynomial_and_derivative(root)
        weight = 1.0 / ((1.0 - root * root) * derivative * derivative)
        nodes.append(((1.0 - root) / 2.0, weight))
        if 2 * index <= order:
            nodes.append(((1.0 + root) / 2.0, weight))
    return tuple(nodes)


def _mean_flux(function, etas, order):
    # The projected-solid-angle mean of an azimuth-invariant quantity is
    # 2*integral_0^1 mu*f(mu)dmu. Split every Snell critical angle, then map
    # each interval with zero derivative at both ends to smooth its cusps.
    critical = {math.sqrt(1.0 - (eta / etas[0]) ** 2)
                for eta in etas[1:] if eta < etas[0]}
    edges = [0.0, *sorted(critical), 1.0]
    terms = []
    for low, high in zip(edges, edges[1:]):
        for node, weight in _gauss_legendre(order):
            angle = math.pi * node
            mu = low + (high - low) * math.sin(angle / 2.0) ** 2
            derivative = (high - low) * math.pi * math.sin(angle) / 2.0
            terms.append(weight * derivative * 2.0 * mu * function(mu))
    return math.fsum(terms)


@dataclass(frozen=True)
class SmoothStack:
    exterior_ior: float
    layers: tuple[Film, ...]
    substrate_ior: float
    polarization: str = "scalar"

    def __post_init__(self):
        object.__setattr__(self, "layers", tuple(self.layers))
        if any(not math.isfinite(eta) or eta <= 0.0 for eta in self._etas):
            raise ValueError("indices of refraction must be finite and positive")
        if any(not math.isfinite(depth) or depth < 0.0 for depth in self._depths):
            raise ValueError("normal optical depths must be finite and nonnegative")
        if self.polarization not in ("scalar", "resolved"):
            raise ValueError("polarization must be scalar or resolved")

    @property
    def _etas(self):
        return (self.exterior_ior, *(film.ior for film in self.layers),
                self.substrate_ior)

    @property
    def _depths(self):
        return tuple(film.optical_depth for film in self.layers)

    def _powers(self, etas, depths, mu):
        if not 0.0 <= mu <= 1.0:
            raise ValueError("direction cosine must be in [0,1]")
        if self.polarization == "scalar":
            return _directional(etas, depths, mu, "scalar")
        s = _directional(etas, depths, mu, "s")
        p = _directional(etas, depths, mu, "p")
        return Powers(*((a + b) / 2.0 for a, b in zip(s, p)))

    def from_top(self, mu):
        """Power reflected, transmitted and absorbed before a Lambert hit."""
        return self._powers(self._etas, self._depths, mu)

    def from_bottom(self, mu):
        """Same power partition, for illumination from the substrate side."""
        return self._powers(self._etas[::-1], self._depths[::-1], mu)

    def specular_reflectance(self, mu):
        """Mirror delta weight. Every smooth reflection exits the same mirror ray."""
        return self.from_top(mu).reflectance

    def exterior_flux(self, function, order=64):
        return _mean_flux(function, self._etas, order)

    @lru_cache(maxsize=64)
    def bottom_return(self, order=64):
        return _mean_flux(lambda mu: self.from_bottom(mu).reflectance,
                          self._etas[::-1], order)

    @lru_cache(maxsize=64)
    def bottom_escape(self, order=64):
        return _mean_flux(lambda mu: self.from_bottom(mu).transmittance,
                          self._etas[::-1], order)

    def _lambert_gain(self, rho):
        if not 0.0 <= rho <= 1.0:
            raise ValueError("substrate albedo must be in [0,1]")
        if rho == 0.0:
            return 0.0
        return rho / (1.0 - rho * self.bottom_return())

    def buried_brdf(self, mu_i, mu_o, rho):
        """Regular BRDF, excluding the exterior mirror delta."""
        entry = self.from_top(mu_i).transmittance
        exit_reverse = self.from_top(mu_o).transmittance
        # Power transmission is reciprocal at conjugate Snell cosines.
        # Radiance on the way out gains eta_ext^2 / eta_sub^2, so the two
        # transmissions can both be evaluated from the exterior.
        # Constant Lambert radiance sums rho*(1 + rho*r_bar + ...).
        eta_ratio = self.exterior_ior / self.substrate_ior
        return eta_ratio ** 2 * entry * exit_reverse * self._lambert_gain(rho) / math.pi

    def buried_reflectance(self, mu_i, rho):
        """Directional hemispherical reflectance of all Lambert paths."""
        return self.from_top(mu_i).transmittance * self.bottom_escape() * self._lambert_gain(rho)

    def furnace(self, mu_i, rho):
        """Unit exterior furnace response, including the mirror delta."""
        return self.specular_reflectance(mu_i) + self.buried_reflectance(mu_i, rho)


def _close(actual, expected, tolerance=2e-12):
    if not math.isclose(actual, expected, rel_tol=0.0, abs_tol=tolerance):
        raise AssertionError(f"expected {expected:.16g}, got {actual:.16g}")


def run_checks():
    bare = SmoothStack(1.0, (), 1.0)
    _close(bare.buried_brdf(0.2, 0.8, 0.4), 0.4 / math.pi)
    _close(bare.furnace(0.2, 0.4), 0.4)

    single = SmoothStack(1.0, (), 1.5)
    _close(single.specular_reflectance(1.0), 0.04)
    _close(single.from_top(1.0).transmittance, 0.96)
    incident = 0.71
    transmitted = math.asin(math.sin(incident) / 1.5)
    reflection = 0.5 * ((math.sin(incident - transmitted) / math.sin(incident + transmitted)) ** 2
                        + (math.tan(incident - transmitted) / math.tan(incident + transmitted)) ** 2)
    _close(single.from_top(math.cos(incident)).reflectance, reflection)
    _close(single.from_bottom(math.cos(transmitted)).transmittance, 1.0 - reflection)
    _close(single.from_bottom(0.5).reflectance, 1.0)
    _close(single.bottom_return() + single.bottom_escape(), 1.0)
    _close(single.bottom_escape(), single.exterior_flux(
        lambda mu: single.from_top(mu).transmittance) / 1.5 ** 2)

    single_reverse = SmoothStack(1.5, (), 1.0)
    _close(single_reverse.specular_reflectance(0.5), 1.0)
    _close(single_reverse.buried_brdf(0.5, 0.9, 0.8), 0.0)

    matched_film = SmoothStack(1.0, (Film(1.0, 0.3),), 1.0)
    _close(matched_film.from_top(0.5).transmittance, math.exp(-0.3 / 0.5))
    _close(matched_film.buried_brdf(0.5, 0.75, 0.4),
           0.4 / math.pi * math.exp(-0.3 / 0.5 - 0.3 / 0.75))

    slab = SmoothStack(1.0, (Film(1.6, 0.3),), 1.3)
    r_first = ((1.0 - 1.6) / (1.0 + 1.6)) ** 2
    r_second = ((1.6 - 1.3) / (1.6 + 1.3)) ** 2
    attenuation = math.exp(-0.3)
    denominator = 1.0 - r_first * r_second * attenuation ** 2
    expected_r = r_first + (1.0 - r_first) ** 2 * r_second * attenuation ** 2 / denominator
    expected_t = (1.0 - r_first) * (1.0 - r_second) * attenuation / denominator
    calculated = slab.from_top(1.0)
    _close(calculated.reflectance, expected_r)
    _close(calculated.transmittance, expected_t)
    _close(calculated.absorptance, 1.0 - expected_r - expected_t)

    films = (Film(1.68, 0.17), Film(1.1, 0.09), Film(1.5, 0.05))
    stack = SmoothStack(1.42, films, 1.54)
    lossless = SmoothStack(1.42, tuple(Film(film.ior) for film in films), 1.54)
    polarized = SmoothStack(1.42, films, 1.54, polarization="resolved")
    worst_furnace_error = 0.0
    worst_reciprocity_error = 0.0
    for model in (single, single_reverse, slab, stack, lossless, polarized):
        _close(model.bottom_return(), model.bottom_return(128))
        _close(model.bottom_escape(), model.bottom_escape(128))
        for mu_i in (0.0, 0.25, 0.53, 0.79, 0.93, 1.0):
            for powers in (model.from_top(mu_i), model.from_bottom(mu_i)):
                _close(sum(powers), 1.0)
            snell = 1.0 - (1.0 - mu_i ** 2) * (model.exterior_ior / model.substrate_ior) ** 2
            if snell > 0:
                _close(model.from_top(mu_i).transmittance,
                       model.from_bottom(math.sqrt(snell)).transmittance)
            for rho in (0.0, 0.45, 1.0):
                integrated = math.pi * model.exterior_flux(
                    lambda mu_o: model.buried_brdf(mu_i, mu_o, rho))
                furnace = model.furnace(mu_i, rho)
                _close(integrated, model.buried_reflectance(mu_i, rho))
                _close(model.specular_reflectance(mu_i) + integrated, furnace)
                if not 0.0 <= furnace <= 1.0 + 2e-12:
                    raise AssertionError(f"furnace exceeds energy bounds: {furnace}")
                if model in (single, single_reverse, lossless) and rho == 1.0:
                    worst_furnace_error = max(worst_furnace_error, abs(furnace - 1.0))
                    _close(furnace, 1.0)
                for mu_o in (0.33, 0.79, 0.97):
                    forward = model.buried_brdf(mu_i, mu_o, rho)
                    reverse = model.buried_brdf(mu_o, mu_i, rho)
                    worst_reciprocity_error = max(worst_reciprocity_error, abs(forward - reverse))
                    _close(forward, reverse)

    # TIR at the middle film prevents every path to the Lambert reflector,
    # while the accessible absorbing film still takes power on both passes.
    trapped = stack.from_top(0.35)
    _close(trapped.transmittance, 0.0)
    _close(stack.buried_brdf(0.35, 0.95, 1.0), 0.0)
    _close(lossless.specular_reflectance(0.35), 1.0)
    if not (0.0 < trapped.reflectance < 1.0 and 0.0 < trapped.absorptance < 1.0):
        raise AssertionError("absorbing TIR path must reflect and absorb")
    if not stack.furnace(0.95, 1.0) < lossless.furnace(0.95, 1.0):
        raise AssertionError("Beer absorption must reduce this furnace response")
    if abs(stack.furnace(0.95, 1.0) - polarized.furnace(0.95, 1.0)) < 1e-6:
        raise AssertionError("the polarization fixture should distinguish the modes")

    print("PASS  matched Lambert, analytic single interface and absorbing slab")
    print("PASS  bidirectional transmission, flux accounting and blocked paths")
    print(f"PASS  exterior BRDF quadrature, white furnace (max residual {worst_furnace_error:.3g})")
    print(f"PASS  BRDF reciprocity (max residual {worst_reciprocity_error:.3g})")
    print(f"stack  bottom return={stack.bottom_return():.9f}  escape={stack.bottom_escape():.9f}")
    print(f"stack  furnace(mu=.95,rho=1)={stack.furnace(0.95, 1.0):.9f}"
          f"  BRDF(.79,.93,.45)={stack.buried_brdf(0.79, 0.93, 0.45):.9f}")


if __name__ == "__main__":
    run_checks()
