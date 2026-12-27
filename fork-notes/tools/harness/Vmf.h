#pragma once

#include <algorithm>
#include <cmath>
#include <limits>

// E. d'Eon and A. Weidlich, "VMF Diffuse: A unified rough diffuse BRDF"
// (2024), Eq. 7, §3.3, and App. A. Bench-only scalar evaluation of the
// published fits at r = 1 (uniform NDF, cross section 1/4) plus r = 0.
// Intermediate roughness returns NaN. Albedo is the microsurface albedo
// without the optional remap. Returns the BRDF without the projected cosine.
// dotProjected is the dot product of the unnormalized tangent projections.
inline float vmfEval(float cosOut, float cosIn, float dotProjected,
                     float roughness, float albedo)
{
    constexpr float invPi = 0.3183098861837907f;
    if (roughness != 0.0f && roughness != 1.0f) {
        return std::numeric_limits<float>::quiet_NaN();
    }
    if (cosIn < 0.0f || cosOut < 0.0f || albedo <= 0.0f) {
        return 0.0f;
    }

    const float c = std::min(albedo, 1.0f);
    if (roughness == 0.0f) {
        return c * invPi;
    }

    const float ui = std::min(cosIn, 1.0f);
    const float uo = std::min(cosOut, 1.0f);
    const float sum = ui + uo;
    if (sum == 0.0f) {
        return 0.0f; // The BRDF is singular when both directions are tangent.
    }

    const float product = ui * uo;
    const float productSquared = product * product;
    const float sumSquaredCosines = ui * ui + uo * uo;
    const float tangentSquared = (1.0f - ui * ui) * (1.0f - uo * uo);
    const float secondHarmonic = 2.0f * dotProjected * dotProjected - tangentSquared;
    constexpr float crossSectionFactor = 1.1049644848f; // 4 * (1/16)^0.464
    const float firstBounce =
        0.25f * (0.984f + (10.9473f / 8.46f) * product
                 + (1.443f / 2.24f) * productSquared - (1.65f / 7.05f) * sumSquaredCosines)
        + crossSectionFactor * dotProjected * (0.358f / 2.32f + (0.148f / 1.4f) * product)
        + secondHarmonic * (7.35f / 43.2f + (1.68f / 297.7f) * ui)
                         * (7.35f / 43.2f + (1.68f / 297.7f) * uo);
    const float secondBounce =
        0.22656f / 8.07f - (7.738f / 37.7f) * product + (1.968f / 11.0f) * sum
        + (0.468f / 22.4f) * productSquared - (4.17f / 61.7f) * sumSquaredCosines
        + dotProjected * (-0.076f / 4.36f + (0.511f / 51.0f) * product - (0.726f / 24.9f) * sum);
    const float thirdBounce =
        0.179f / 37.7f + (1.883f / 32.5f) * product + (2.04f / 21.0f) * sum
        - (3.03f / 216.0f) * productSquared - (1.026f / 20.01f) * sumSquaredCosines
        + dotProjected * (0.0148f / 5.145f + (0.330f / 58.5f) * product + (0.174f / 19.7f) * sum);

    const float sqrtAbsorption = std::sqrt(1.0f - c);
    const float ck = (1.0f - 0.453f * (1.0f - c) - 0.544f * sqrtAbsorption)
                     / (1.0f + 1.429f * sqrtAbsorption);
    const float ca = c * std::pow(1.0f + 1.169f * sqrtAbsorption,
                                 -std::atan(0.7575f * std::erf(sqrtAbsorption)));
    constexpr float roughnessTail = 0.6715941560f; // tanh(1) - 0.09
    const float higherBounces = 0.384f * ck * (ca - 0.342f) * ca
                                * (roughnessTail - 0.0579f / (product + 0.288f));
    return (c * (firstBounce + c * (secondBounce + c * thirdBounce))) * invPi / sum
           + higherBounces;
}
