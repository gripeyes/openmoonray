# out/bench table | python3 make_table.py > GgxLayer.h
import sys
a=[round(float(t)*65535) for t in sys.stdin.read().split()]
assert len(a)==7650 and min(a)>=0 and max(a)<=65535
a=[full+(residual<<16) for full,residual in zip(a[::2],a[1::2])]
print('''// SPDX-License-Identifier: Apache-2.0
#pragma once
// Directional reflectance of GGXCookTorranceBsdfLobe with dielectric
// Fresnel, compensated, in air. Integral of sample/pdf on a 512 x 48
// midpoint grid. Rows are roughness .12 + .055 j, planes eta 1.1 + .125 k,
// columns cos(theta) = max(.0001, (i/24)^2). Values scaled by 65535.
// Low bits store unit weight. High bits store the unweighted compensation
// integrated at zero Fresnel weight on 512 cosine midpoints. Reflection is
// affine in Fresnel weight, so one fetch supplies both endpoints.
#ifdef ISPC
#define GGX_MATH(f) f
static const uniform unsigned int32 sGgxEnergy[] = {
#else
#include <algorithm>
#include <cmath>
namespace moonray { namespace shading {
#define GGX_MATH(f) std::f
static constexpr unsigned int sGgxEnergy[] = {
#endif''')
for i in range(0,len(a),5):print('    '+','.join(map(str,a[i:i+5]))+',')
print('''};

static inline float
ggxMaskedEnergy(int index, float weight)
{
    const unsigned int packedEnergy = sGgxEnergy[index];
    const float residual = (float)(packedEnergy >> 16);
    return residual + weight * ((float)(packedEnergy & 65535) - residual);
}

// Fade to the original Fresnel model at the limits of the measured domain.
static inline float
ggxLayerTransmission(float mu, float rough, float eta, float legacy, float weight)
{
    if (rough <= .12f || eta <= 1.1f || eta >= 2.1f) return legacy;
    const float x = 24.f * GGX_MATH(sqrt)(GGX_MATH(min)(1.f, GGX_MATH(max)(0.f, mu)));
    const float y = GGX_MATH(min)(16.f, (rough - .12f) / .055f);
    const float z = (eta - 1.1f) * 8.f;
    const int i = GGX_MATH(min)(23, (int)x);
    const int j = GGX_MATH(min)(15, (int)y);
    const int k = GGX_MATH(min)(7, (int)z);
    const int p = i + 25 * (j + 17 * k);
    const float u = x - i, v = y - j, w = z - k;
    const float fade = GGX_MATH(min)(1.f, GGX_MATH(min)(y, GGX_MATH(min)(z, 8.f - z)));
    float e = 0.f;
#ifdef ISPC
    for (uniform int a = 0; a < 2; ++a) {
#else
    for (int a = 0; a < 2; ++a) {
#endif
        const int q = p + a * 425;
        const float lo = (1.f-u)*ggxMaskedEnergy(q, weight) + u*ggxMaskedEnergy(q+1, weight);
        const float hi = (1.f-u)*ggxMaskedEnergy(q+25, weight) + u*ggxMaskedEnergy(q+26, weight);
        e += (a == 0 ? 1.f-w : w) * ((1.f-v)*lo + v*hi);
    }
    return legacy + fade * (1.f - e / 65535.f - legacy);
}
#undef GGX_MATH
#ifndef ISPC
}}
#endif''')
