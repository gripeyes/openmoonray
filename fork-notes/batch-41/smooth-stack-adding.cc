// SPDX-License-Identifier: Apache-2.0
// Isotropic smooth dielectric reference prototype for up to three films.
// Uses incoherent scalar Fresnel power and Beer attenuation. The matching
// solver in smooth_stack_reference.py uses a dense directional system.
#include <algorithm>
#include <array>
#include <cmath>

namespace {
double interfaceTransmission(double etaA, double etaB, double muA, double muB)
{
    if (etaA == etaB) return 1.;
    if (muA == 0. || muB == 0.) return 0.;
    const auto transmission = [](double a, double b) {
        const double sum = a + b;
        return 4. * a * b / (sum * sum);
    };
    return .5 * (transmission(etaA * muA, etaB * muB) +
                 transmission(etaB * muA, etaA * muB));
}
}

// Materials are supplied in traversal order. Reverse both arrays for
// incidence from beneath. Only physical inputs are expected by this test API.
extern "C" bool smoothStackPower(int films, const double* eta,
                                const double* opticalDepth, double mu,
                                double* reflectance, double* transmittance)
{
    if (films < 0 || films > 3 || !(mu >= 0. && mu <= 1.)) return false;
    std::array<double, 5> cosine;
    cosine[0] = mu;
    int lastInterface = 0;
    double deepestTransmission = 0.;
    for (int i = 0; i <= films; ++i) {
        const double ratio = eta[0] / eta[i + 1];
        cosine[i + 1] = eta[0] == eta[i + 1] ? mu :
            std::sqrt(std::max(0., 1. - (1. - mu) * (1. + mu) * ratio * ratio));
        lastInterface = i;
        deepestTransmission = interfaceTransmission(eta[i], eta[i + 1],
                                                    cosine[i], cosine[i + 1]);
        if (deepestTransmission == 0.) break;
    }

    // Add each interface over the response already solved below it.
    // The local loop has power ratio R_interface * R_below * A^2.
    double reflected = 1. - deepestTransmission;
    double transmitted = deepestTransmission;
    for (int i = lastInterface - 1; i >= 0; --i) {
        const double forward = interfaceTransmission(eta[i], eta[i + 1],
                                                     cosine[i], cosine[i + 1]);
        const double interfaceReflectance = 1. - forward;
        const double muFilm = cosine[i + 1];
        const double attenuation = opticalDepth[i] == 0. ? 1. :
            (muFilm > 0. ? std::exp(-opticalDepth[i] / muFilm) : 0.);
        const double returned = reflected * attenuation * attenuation;
        const double inverse = 1. / (forward + interfaceReflectance * (1. - returned));
        reflected = interfaceReflectance + forward * forward * returned * inverse;
        transmitted *= forward * attenuation * inverse;
    }
    *reflectance = reflected;
    *transmittance = transmitted;
    return true;
}
