#pragma once

#ifdef __METAL_VERSION__
#include <metal_stdlib>
#include <metal_raytracing>
using V = metal::float3;
#define THREAD thread
#define PATH_CONST constant
#define PATH_MATH(function) metal::function
#else
#include <cmath>
#include <embree4/rtcore.h>
#include <simd/simd.h>
using V = simd_float3;
using uint = unsigned int;
#define THREAD
#define PATH_CONST constexpr
#define PATH_MATH(function) std::function
#endif

// Triangles of a real mesh, traced by Metal or by Embree
#ifdef __METAL_VERSION__
struct Mesh {
    metal::raytracing::primitive_acceleration_structure tree;
    const device packed_float3* points;
    const device packed_uint3* triangles;
};
#else
struct Mesh {
    RTCScene tree;
    const float* points;
    const uint* triangles;
};
#endif

struct Params {
    uint width, height, scene, seed, sampleIndex, brute;
    float camera, roughness, scale;
};

struct Path {
    V radiance, albedo, normal;
    V origin, direction, throughput;
    float previousPdf;
    uint key, alive;
};

#define PATH_PI 3.14159265358979323846f

namespace transport {

PATH_CONST float pi = PATH_PI;
PATH_CONST float invPi = 1.0f / PATH_PI;
PATH_CONST uint bounceCount = 6;

inline V xyz(float x, float y, float z) { return V{x, y, z}; }
inline V gray(float x) { return xyz(x, x, x); }

inline float minimum(float x, float y) { return x < y ? x : y; }
inline float maximum(float x, float y) { return x > y ? x : y; }
inline float saturate(float x) { return minimum(1.0f, maximum(0.0f, x)); }
inline float square(float x) { return x * x; }
inline float root(float x) { return PATH_MATH(sqrt)(maximum(0.0f, x)); }

inline float inner(V a, V b)
{
#ifdef __METAL_VERSION__
    return metal::dot(a, b);
#else
    return simd_dot(a, b);
#endif
}

inline V perpendicular(V a, V b)
{
#ifdef __METAL_VERSION__
    return metal::cross(a, b);
#else
    return simd_cross(a, b);
#endif
}

inline V unit(V a) { return a / root(inner(a, a)); }
inline float sceneScale(Params p) { return p.scale > 0.0f ? p.scale : 1.0f; }

inline uint mixBits(uint x)
{
    x ^= x >> 16;
    x *= 0x7feb352du;
    x ^= x >> 15;
    x *= 0x846ca68bu;
    return x ^ (x >> 16);
}

inline float randomFloat(uint key, uint dimension)
{
    const uint bits = mixBits(key + 0x9e3779b9u * dimension) >> 9;
    return (float(bits) + 0.5f) * (1.0f / 8388608.0f);
}

struct Frame {
    V x, y, z;
};

inline Frame tangentFrame(V n, V wo)
{
    const V projected = wo - inner(wo, n) * n;
    const V axis = PATH_MATH(fabs)(n.z) < 0.9f
        ? xyz(0.0f, 0.0f, 1.0f) : xyz(0.0f, 1.0f, 0.0f);
    const V x = unit(inner(projected, projected) > 1e-10f
                     ? projected : perpendicular(axis, n));
    return {x, perpendicular(n, x), n};
}

inline V fromLocal(Frame f, V d) { return d.x * f.x + d.y * f.y + d.z * f.z; }

// EON/CLTC adapted from the MoonRay fork's Eon.h, based on the reference code
// for Portsmouth, Kutz and Hill, JCGT 14(1), 2025, revised 2026-02-04.
// https://jcgt.org/published/0014/01/06/
// SPDX-License-Identifier: MIT
// Copyright (c) 2024 Jamie Portsmouth
//
// Permission is hereby granted, free of charge, to any person obtaining a copy
// of this software and associated documentation files (the "Software"), to deal
// in the Software without restriction, including without limitation the rights
// to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
// copies of the Software, and to permit persons to whom the Software is
// furnished to do so, subject to the following conditions:
//
// The above copyright notice and this permission notice shall be included in all
// copies or substantial portions of the Software.
//
// THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
// IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
// FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
// AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
// LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
// OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
// SOFTWARE.

PATH_CONST float eonC1 = 0.5f - 2.0f / (3.0f * PATH_PI);
PATH_CONST float eonC2 = 2.0f / 3.0f - 28.0f / (15.0f * PATH_PI);

inline float eonDeficit(float cosine)
{
    const float sine = root((1.0f - cosine) * (1.0f + cosine));
    const float g = sine * (PATH_MATH(acos)(cosine) - sine * cosine)
        + (2.0f / 3.0f)
        * (sine * cosine * (1.0f + sine + sine * sine) / (1.0f + sine) - sine);
    return maximum(0.0f, eonC1 - g * invPi);
}

inline V eonValue(V albedo, float roughness, float no, float ni, float projected)
{
    const float a = 1.0f / (1.0f + eonC1 * roughness);
    const float b = roughness * a;
    const float projectedTerm = projected > 0.0f ? projected / maximum(no, ni) : projected;
    const float averageDeficit = b * (eonC1 - eonC2);
    const float multi = b / (eonC1 - eonC2) * eonDeficit(no) * eonDeficit(ni);
    const V multiAlbedo = albedo * albedo * (1.0f - averageDeficit)
        / (gray(1.0f) - averageDeficit * albedo);
    return ((a + b * projectedTerm) * albedo + multi * multiAlbedo) * invPi;
}

struct Cltc {
    float a, b, c, d;
};

inline Cltc eonCltc(float mu, float r)
{
    const float c = 1.0f + r * (0.20013f + (-0.506373f + 0.261777f * mu) * mu);
    if (mu == 1.0f) {
        return {c, 0.0f, c, 0.0f};
    }
    const float a = 1.0f + r * (0.303392f + (-0.518982f + 0.111709f * mu) * mu
                               + (-0.276266f + 0.335918f * mu) * r);
    const float b = r * (-1.16407f + 1.15859f * mu + (0.150815f - 0.150105f * mu) * r)
        / (mu * mu * mu - 1.43545f);
    const float d = r * (0.540852f + (-1.01625f + 0.475392f * mu) * mu)
        / (-1.0743f + (0.0725628f + mu) * mu);
    return {a, b, c, d};
}

inline float eonAreaFraction(float d) { return 0.5f * (1.0f + 1.0f / root(1.0f + d * d)); }

inline float eonUniformProbability(float mu, float r)
{
    return PATH_MATH(pow)(r, 0.1f)
        * (0.162925f + (-0.372058f + (0.538233f - 0.290822f * mu) * mu) * mu);
}

inline float eonDensity(float no, V wi, float r)
{
    if (r == 0.0f) {
        return wi.z * invPi;
    }
    const Cltc m = eonCltc(no, r);
    const float ad = m.a - m.b * m.d;
    const float determinant = m.c * ad;
    const V h = xyz(m.c * (wi.x - m.b * wi.z), ad * wi.y, m.c * (m.a * wi.z - m.d * wi.x));
    const float pdf = square(determinant) * maximum(0.0f, h.z) * invPi
        / (square(inner(h, h)) * eonAreaFraction(m.d));
    const float uniformProbability = eonUniformProbability(no, r);
    return (1.0f - uniformProbability) * pdf + uniformProbability * (0.5f * invPi);
}

inline V azimuth(float radius, float height, float v)
{
    const float phi = 2.0f * pi * v;
    return xyz(radius * PATH_MATH(cos)(phi), radius * PATH_MATH(sin)(phi), height);
}

inline V sampleEon(float mu, float r, float u, float v)
{
    if (r == 0.0f) {
        return azimuth(root(u), root(1.0f - u), v);
    }
    const float uniformProbability = eonUniformProbability(mu, r);
    if (u < uniformProbability) {
        const float z = u / uniformProbability;
        return azimuth(root((1.0f - z) * (1.0f + z)), z, v);
    }
    const Cltc m = eonCltc(mu, r);
    const float area = eonAreaFraction(m.d);
    const float radius = root((u - uniformProbability) / (1.0f - uniformProbability));
    const V disk = azimuth(radius, 0.0f, v);
    const float halfWidth = root((1.0f - disk.y) * (1.0f + disk.y));
    const float shift = (1.0f - area) * halfWidth;
    const float x = area * disk.x + (m.d < 0.0f ? -shift : shift);
    const float z = root((halfWidth - x) * (halfWidth + x));
    return unit(xyz(m.a * x + m.b * z, m.c * disk.y, maximum(0.0f, m.d * x + z)));
}

struct Material {
    V albedo;
    float roughness, alpha;
    uint model;
};

struct Bsdf {
    V f;
    float pdf;
};

inline float dielectricFresnel(float cosOutside, float cosInside)
{
    constexpr float ior = 1.5f;
    const float rs = (cosOutside - ior * cosInside) / (cosOutside + ior * cosInside);
    const float rp = (ior * cosOutside - cosInside) / (ior * cosOutside + cosInside);
    return 0.5f * (rs * rs + rp * rp);
}

inline float coatCosine(float cosine)
{
    return root(1.0f - (1.0f - cosine * cosine) * (1.0f / 2.25f));
}

// Cook-Torrance GGX with Smith separable masking and NDF sampling,
// as in the uncompensated branch of the fork's GGXCookTorranceBsdfLobe.
inline Bsdf evaluateBsdf(Material m, Frame frame, V wo, V wi)
{
    const float no = saturate(inner(frame.z, wo));
    const float ni = saturate(inner(frame.z, wi));
    if (no <= 0.0f || ni <= 0.0f) {
        return {gray(0.0f), 0.0f};
    }
    const float projected = inner(wo, wi) - no * ni;
    const V localWi = xyz(inner(frame.x, wi), inner(frame.y, wi), ni);
    if (m.model == 0u) {
        return {eonValue(m.albedo, m.roughness, no, ni, projected),
                eonDensity(no, localWi, m.roughness)};
    }

    const float a2 = square(m.alpha);
    const V halfVector = unit(wo + wi);
    const float nh = saturate(inner(frame.z, halfVector));
    const float oh = saturate(inner(wo, halfVector));
    const float d = a2 * invPi / square((1.0f - nh * nh) + a2 * nh * nh);
    const float go = no + root(a2 + (1.0f - a2) * no * no);
    const float gi = ni + root(a2 + (1.0f - a2) * ni * ni);
    const float specularShape = d / (go * gi);
    const float specularPdf = d * nh / (4.0f * oh);

    if (m.model == 1u) {
        const V f0 = xyz(0.23f, 0.14f, 0.07f);
        const float grazing = 1.0f - oh;
        const V fresnel = f0 + (gray(1.0f) - f0) * (square(square(grazing)) * grazing);
        const V base = eonValue(m.albedo, m.roughness, no, ni, projected);
        const float basePdf = eonDensity(no, localWi, m.roughness);
        return {specularShape * fresnel + 0.5f * base, 0.5f * (basePdf + specularPdf)};
    }

    // First pass through a clear dielectric, patterned after UnderClearcoat's
    // refracted base coordinates and transmission. Beer depth is RGB optical depth.
    constexpr float eta2 = 1.0f / 2.25f;
    const float noInside = coatCosine(no);
    const float niInside = coatCosine(ni);
    const float transmission = eta2 * (1.0f - dielectricFresnel(no, noInside))
        * (1.0f - dielectricFresnel(ni, niInside));
    const float distance = 1.0f / noInside + 1.0f / niInside;
    const V beer = xyz(PATH_MATH(exp)(-0.09f * distance),
                       PATH_MATH(exp)(-0.25f * distance),
                       PATH_MATH(exp)(-0.37f * distance));
    const V base = eonValue(m.albedo, m.roughness, noInside, niInside, projected * eta2);
    const float fresnel = dielectricFresnel(oh, coatCosine(oh));
    return {gray(specularShape * fresnel) + transmission * beer * base,
            0.65f * ni * invPi + 0.35f * specularPdf};
}

inline V sampleBsdf(Material m, Frame frame, V wo, float selector, float u, float v)
{
    const float specularChance = m.model == 0u ? 0.0f : (m.model == 1u ? 0.5f : 0.35f);
    if (selector < specularChance) {
        const float tan2 = square(m.alpha) * u / (1.0f - u);
        const float cosine = 1.0f / root(1.0f + tan2);
        const V halfVector = fromLocal(frame, azimuth(cosine * root(tan2), cosine, v));
        const float oh = inner(wo, halfVector);
        if (oh <= 0.0f) {
            return gray(0.0f);
        }
        return unit(2.0f * oh * halfVector - wo);
    }

    const float no = saturate(inner(frame.z, wo));
    const V wi = m.model == 2u ? azimuth(root(u), root(1.0f - u), v)
                               : sampleEon(no, m.roughness, u, v);
    return unit(fromLocal(frame, wi));
}

enum Surface : uint { miss, sculpture, plinth, floor, wall, emitter };
PATH_CONST float lightY = 3.65f;
PATH_CONST float lightX = -1.02f;
PATH_CONST float lightZ = 1.12f;
PATH_CONST float lightHalfX = 0.88f;
PATH_CONST float lightHalfZ = 0.72f;
PATH_CONST float rayEpsilon = 2e-5f;

struct Hit {
    V normal;
    float t;
    uint surface;
};

inline void ellipsoid(THREAD Hit& hit, V origin, V direction, V center, V radius, uint surface)
{
    const V delta = (origin - center) / radius;
    const V slope = direction / radius;
    const float a = inner(slope, slope);
    const float b = inner(delta, slope);
    // Opaque convex solids, with every camera outside. Only entering
    // roots are visible. Never re-hit the exit root when a rounded hit
    // point lies just inside its own ellipsoid. Form the discriminant
    // from closest approach to avoid cancellation at the silhouette.
    if (b >= 0.0f) return;
    const float closest = -b / a;
    const V radial = delta + closest * slope;
    const float h2 = 1.0f - inner(radial, radial);
    if (h2 <= 0.0f) return;
    const float t = closest - root(h2 / a);
    if (t > rayEpsilon && t < hit.t) {
        hit = {unit((delta + t * slope) / radius), t, surface};
    }
}

inline void plane(THREAD Hit& hit, V origin, V direction, V n, float offset, uint surface)
{
    const float cosine = inner(direction, n);
    if (cosine > -1e-6f) {
        return;
    }
    const float t = (offset - inner(origin, n)) / cosine;
    if (t > rayEpsilon && t < hit.t) {
        hit = {n, t, surface};
    }
}

inline V meshNormal(Mesh mesh, uint triangle, V direction)
{
#ifdef __METAL_VERSION__
    const metal::uint3 id = metal::uint3(mesh.triangles[triangle]);
    const V a = V(mesh.points[id.x]), b = V(mesh.points[id.y]), c = V(mesh.points[id.z]);
#else
    const uint* id = mesh.triangles + 3 * triangle;
    const float *p = mesh.points + 3 * id[0], *q = mesh.points + 3 * id[1], *r = mesh.points + 3 * id[2];
    const V a = xyz(p[0], p[1], p[2]), b = xyz(q[0], q[1], q[2]), c = xyz(r[0], r[1], r[2]);
#endif
    const V n = unit(perpendicular(b - a, c - a));
    return inner(n, direction) > 0.0f ? -n : n;
}

// True if anything is hit. The normal is only found if it is needed.
inline bool traceMesh(THREAD Hit& hit, Mesh mesh, V origin, V direction, bool any)
{
#ifdef __METAL_VERSION__
    metal::raytracing::intersector<metal::raytracing::triangle_data> query;
    query.assume_geometry_type(metal::raytracing::geometry_type::triangle);
    query.force_opacity(metal::raytracing::forced_opacity::opaque);
    query.accept_any_intersection(any);
    const metal::raytracing::ray ray(origin, direction, rayEpsilon, hit.t);
    const auto found = query.intersect(ray, mesh.tree);
    if (found.type == metal::raytracing::intersection_type::none) return false;
    if (any) return true;
    hit = {meshNormal(mesh, found.primitive_id, direction), found.distance, sculpture};
    return true;
#else
    RTCRay ray = {origin.x, origin.y, origin.z, rayEpsilon, direction.x, direction.y, direction.z,
                  0.0f, hit.t, ~0u, 0u, 0u};
    if (any) {
        rtcOccluded1(mesh.tree, &ray);
        return ray.tfar < 0.0f;
    }
    RTCRayHit query = {};
    query.ray = ray;
    query.hit.geomID = RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(mesh.tree, &query);
    if (query.hit.geomID == RTC_INVALID_GEOMETRY_ID) return false;
    hit = {meshNormal(mesh, query.hit.primID, direction), query.ray.tfar, sculpture};
    return true;
#endif
}

inline Hit traceGeometry(uint scene, Mesh mesh, V origin, V direction, float maximumT, bool any)
{
    Hit hit = {gray(0.0f), maximumT, miss};
    if (scene == 3u) {
        ellipsoid(hit, origin, direction, xyz(0.0f, 1.0f, 0.0f), gray(1.0f), sculpture);
        return hit;
    }

    plane(hit, origin, direction, xyz(0.0f, 1.0f, 0.0f), 0.0f, floor);
    plane(hit, origin, direction, xyz(0.0f, 0.0f, 1.0f), -3.1f, wall);
    plane(hit, origin, direction, xyz(1.0f, 0.0f, 0.0f), -3.3f, wall);
    if (scene >= 4u) {
        if ((!any || hit.surface == miss) && traceMesh(hit, mesh, origin, direction, any)) {
            hit.surface = sculpture;
        }
        return hit;
    }
    ellipsoid(hit, origin, direction, xyz(0.0f, 0.17f, 0.0f),
              xyz(1.60f, 0.19f, 1.10f), plinth);

    if (scene == 0u) {
        ellipsoid(hit, origin, direction, xyz(-0.49f, 1.08f, -0.07f),
                  xyz(0.61f, 0.92f, 0.62f), sculpture);
        ellipsoid(hit, origin, direction, xyz(0.49f, 0.91f, 0.24f),
                  xyz(0.60f, 0.68f, 0.53f), sculpture);
        ellipsoid(hit, origin, direction, xyz(0.08f, 1.82f, -0.18f),
                  xyz(0.44f, 0.42f, 0.43f), sculpture);
    } else if (scene == 1u) {
        ellipsoid(hit, origin, direction, xyz(-0.62f, 0.73f, 0.03f),
                  xyz(0.63f, 0.50f, 0.72f), sculpture);
        ellipsoid(hit, origin, direction, xyz(0.49f, 0.78f, 0.10f),
                  xyz(0.63f, 0.55f, 0.56f), sculpture);
        ellipsoid(hit, origin, direction, xyz(-0.04f, 1.46f, -0.10f),
                  xyz(0.69f, 0.65f, 0.58f), sculpture);
    } else {
        ellipsoid(hit, origin, direction, xyz(0.23f, 1.23f, -0.15f),
                  xyz(0.67f, 0.96f, 0.59f), sculpture);
        ellipsoid(hit, origin, direction, xyz(-0.61f, 0.75f, 0.21f),
                  xyz(0.51f, 0.54f, 0.48f), sculpture);
        ellipsoid(hit, origin, direction, xyz(0.68f, 1.92f, -0.13f),
                  xyz(0.36f, 0.48f, 0.43f), sculpture);
    }
    return hit;
}

inline Hit traceRay(uint scene, Mesh mesh, V origin, V direction)
{
    Hit hit = traceGeometry(scene, mesh, origin, direction, 1e20f, false);
    if (scene != 3u && direction.y > 1e-6f) {
        const float t = (lightY - origin.y) / direction.y;
        const V at = origin + t * direction;
        if (t > rayEpsilon && t < hit.t
            && PATH_MATH(fabs)(at.x - lightX) <= lightHalfX
            && PATH_MATH(fabs)(at.z - lightZ) <= lightHalfZ) {
            hit = {xyz(0.0f, -1.0f, 0.0f), t, emitter};
        }
    }
    return hit;
}

inline Material materialFor(Params p, uint surface)
{
    if (p.scene >= 4u) p.scene -= 4u;
    const float r = saturate(p.roughness);
    const float alpha = maximum(0.015f, r * r);
    if (surface == sculpture) {
        if (p.scene == 0u) {
            return {xyz(0.25f, 0.62f, 0.70f), r, alpha, 0u};
        }
        if (p.scene == 1u) {
            return {xyz(0.78f, 0.32f, 0.12f), r, alpha, 1u};
        }
        if (p.scene == 2u) {
            return {xyz(0.62f, 0.32f, 0.73f), r, alpha, 2u};
        }
        return {gray(1.0f), r, alpha, 0u};
    }
    if (surface == plinth) {
        return {xyz(0.24f, 0.26f, 0.32f), 0.28f, 0.0f, 0u};
    }
    if (surface == floor) {
        return {xyz(0.43f, 0.44f, 0.47f), 0.2f, 0.0f, 0u};
    }
    return {xyz(0.50f, 0.49f, 0.43f), 0.25f, 0.0f, 0u};
}

inline V lightEmission() { return xyz(20.0f, 18.5f, 16.4f); }

inline float lightDensity(float distanceSquared, float lightCosine)
{
    return distanceSquared / (4.0f * lightHalfX * lightHalfZ * lightCosine);
}

inline float powerWeight(float first, float second)
{
    if (second <= 0.0f) {
        return 1.0f;
    }
    if (second >= first) {
        const float ratio = first / second;
        return square(ratio) / (1.0f + square(ratio));
    }
    return 1.0f / (1.0f + square(second / first));
}

inline void addEmitter(THREAD Path& path, Params p, Hit hit)
{
    const float weight = path.previousPdf > 0.0f && p.brute == 0u
        ? powerWeight(path.previousPdf, lightDensity(square(hit.t), path.direction.y)) : 1.0f;
    path.radiance += path.throughput * lightEmission() * weight;
}

inline void sampleDirect(THREAD Path& path, Params p, Mesh mesh, V point, Frame frame, V wo,
                         Material material, float u, float v)
{
    const V light = xyz(lightX + lightHalfX * (2.0f * u - 1.0f), lightY,
                        lightZ + lightHalfZ * (2.0f * v - 1.0f));
    const V toLight = light - point;
    const float distanceSquared = inner(toLight, toLight);
    const float distance = root(distanceSquared);
    const V wi = toLight / distance;
    const float cosine = inner(frame.z, wi);
    if (wi.y <= 1e-6f || cosine <= 0.0f) {
        return;
    }
    if (traceGeometry(p.scene, mesh, point, wi, distance, true).surface != miss) {
        return;
    }
    const Bsdf bsdf = evaluateBsdf(material, frame, wo, wi);
    const float pdf = lightDensity(distanceSquared, wi.y);
    const float weight = powerWeight(pdf, bsdf.pdf);
    path.radiance += path.throughput * lightEmission() * bsdf.f * (cosine * weight / pdf);
}

} // namespace transport

inline Path cameraRay(Params p, uint pixel)
{
    using namespace transport;
    Path path = {};
    path.throughput = gray(1.0f);
    path.key = mixBits(pixel ^ mixBits(p.seed + 0x84f58b17u) ^ mixBits(p.sampleIndex + 0xa39e57bdu));
    path.alive = 1;
    const float angle = 0.43f + p.camera;
    const V eye = xyz(6.6f * PATH_MATH(sin)(angle), 2.85f, 6.6f * PATH_MATH(cos)(angle));
    // The mesh lies on the floor and fills the picture
    const bool close = p.scene >= 4u;
    const V forward = unit(xyz(0.0f, close ? 0.42f : 1.00f, 0.0f) - eye);
    const V right = unit(perpendicular(forward, xyz(0.0f, 1.0f, 0.0f)));
    const V up = perpendicular(right, forward);
    const float height = float(p.height);
    const float x = (2.0f * (float(pixel % p.width) + randomFloat(path.key, 0u)) - float(p.width))
        / height;
    const float y = 1.0f - 2.0f * (float(pixel / p.width) + randomFloat(path.key, 1u)) / height;
    path.origin = eye * sceneScale(p);
    path.direction = unit(forward + (close ? 0.11f : 0.31f) * (x * right + y * up));
    return path;
}

inline void bounce(THREAD Path& path, Params p, Mesh mesh, uint depth)
{
    using namespace transport;
    if (!path.alive) {
        return;
    }

    const float scale = sceneScale(p);
    const V origin = path.origin / scale;
    const Hit hit = traceRay(p.scene, mesh, origin, path.direction);
    if (hit.surface == emitter) {
        addEmitter(path, p, hit);
        path.alive = 0u;
        return;
    }
    if (hit.surface == miss) {
        if (p.scene == 3u) {
            path.radiance += path.throughput;
        }
        path.alive = 0u;
        return;
    }

    const Material material = materialFor(p, hit.surface);
    if (depth == 0u) {
        path.albedo = material.albedo;
        path.normal = hit.normal;
    }
    V point = origin + path.direction * hit.t;
    // A point computed on a triangle can lie behind it
    if (p.scene >= 4u) point += 1e-4f * hit.normal;
    const V wo = -path.direction;
    const Frame frame = tangentFrame(hit.normal, wo);
    const uint dimension = 2u + 5u * depth;
    if (p.scene != 3u && p.brute == 0u) {
        sampleDirect(path, p, mesh, point, frame, wo, material,
                     randomFloat(path.key, dimension), randomFloat(path.key, dimension + 1u));
    }

    const V wi = sampleBsdf(material, frame, wo, randomFloat(path.key, dimension + 2u),
                            randomFloat(path.key, dimension + 3u), randomFloat(path.key, dimension + 4u));
    const float cosine = inner(hit.normal, wi);
    const Bsdf bsdf = evaluateBsdf(material, frame, wo, wi);
    if (bsdf.pdf <= 0.0f || cosine <= 0.0f) {
        path.alive = 0u;
        return;
    }
    path.direction = wi;
    path.origin = point * scale;
    path.previousPdf = bsdf.pdf;
    path.throughput *= bsdf.f * (cosine / bsdf.pdf);

    if (depth + 1u == bounceCount) {
        // Keep the paired BSDF sample for one final light connection.
        const Hit last = traceRay(p.scene, mesh, point, wi);
        if (last.surface == emitter) {
            addEmitter(path, p, last);
        } else if (last.surface == miss && p.scene == 3u) {
            path.radiance += path.throughput;
        }
        path.alive = 0u;
    }
}

#undef PATH_PI
#undef PATH_MATH
#undef PATH_CONST
