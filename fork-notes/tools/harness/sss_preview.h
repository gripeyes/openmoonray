#pragma once

// Include after the scalar Medium type and medium() declaration.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <string>

namespace sss_preview {

struct Vec {
    float x, y, z;
    Vec operator+(Vec b) const { return {x + b.x, y + b.y, z + b.z}; }
    Vec operator-(Vec b) const { return {x - b.x, y - b.y, z - b.z}; }
    Vec operator*(float s) const { return {x * s, y * s, z * s}; }
    Vec scaled(Vec b) const { return {x * b.x, y * b.y, z * b.z}; }
    float dot(Vec b) const { return x * b.x + y * b.y + z * b.z; }
    Vec cross(Vec b) const { return {y * b.z - z * b.y, z * b.x - x * b.z, x * b.y - y * b.x}; }
    Vec unit() const { return *this * (1.0f / std::sqrt(dot(*this))); }
};

constexpr float pi = 3.14159265359f;
constexpr float infinity = std::numeric_limits<float>::infinity();
constexpr float epsilon = 0.00004f;
constexpr float metersPerShapeUnit = 0.068f;

struct Ray { Vec origin, direction; };
struct Interval { float enter = infinity, exit = -infinity; };

struct Ellipsoid {
    Vec center, inverseRadius;
    float c, s;

    Ellipsoid(Vec p, Vec radius, float degrees = 0)
        : center(p), inverseRadius{1 / radius.x, 1 / radius.y, 1 / radius.z},
          c(std::cos(degrees * pi / 180)), s(std::sin(degrees * pi / 180)) {}

    Vec local(Vec p) const { return {c * p.x + s * p.y, c * p.y - s * p.x, p.z}; }

    Interval interval(const Ray& ray) const
    {
        const Vec p = local(ray.origin - center).scaled(inverseRadius);
        const Vec d = local(ray.direction).scaled(inverseRadius);
        const float a = d.dot(d);
        const float b = p.dot(d);
        const float discriminant = b * b - a * (p.dot(p) - 1);
        if (discriminant <= 0) return {};
        const float root = std::sqrt(discriminant);
        const float inverseA = 1 / a;
        return {(-b - root) * inverseA, (-b + root) * inverseA};
    }

    Vec normal(Vec p) const
    {
        const Vec n = local(p - center).scaled(inverseRadius).scaled(inverseRadius);
        return Vec{c * n.x - s * n.y, s * n.x + c * n.y, n.z}.unit();
    }
};

const Ellipsoid marble[] = {
    {{0, -.99f, -.07f}, {.55f, .17f, .31f}},     // Base and shoulder line
    {{0, -.79f, -.08f}, {.45f, .21f, .28f}},
    {{0, -.60f, -.10f}, {.73f, .27f, .31f}},
    {{-.22f, -.40f, -.11f}, {.23f, .38f, .25f}, -43},
    {{ .22f, -.40f, -.11f}, {.23f, .38f, .25f},  43},
    {{0, -.27f, -.03f}, {.23f, .38f, .23f}},     // Neck and head
    {{-.03f, .45f, -.04f}, {.39f, .58f, .34f}, 7},
    {{ .02f, .22f,  .10f}, {.29f, .36f, .29f}, 8},
    {{ .04f, .06f,  .20f}, {.22f, .21f, .21f}, 5},
    {{-.19f, .49f,  .21f}, {.16f, .135f, .16f}, 13},
    {{ .14f, .52f,  .22f}, {.14f, .115f, .17f}, -11},
    {{ .045f, .38f, .34f}, {.099f, .176f, .16f}, 17},  // Nose
    {{ .06f, .36f,  .43f}, {.10f, .076f, .091f}},
    {{ .026f, .176f, .32f}, {.16f, .053f, .085f}, 7},
    {{-.39f, .41f, -.02f}, {.090f, .15f, .090f}, 5},
    {{ .34f, .48f, -.02f}, {.088f, .15f, .090f}, 15},
};

const Ellipsoid skin[] = {
    {{-.02f, .10f, -.13f}, {.47f, .77f, .18f}, -13},   // Pinna
    {{-.26f, .51f, -.025f}, {.17f, .42f, .16f}, -28},
    {{ .01f, .745f, -.025f}, {.31f, .17f, .17f}, -14},
    {{ .34f, .47f, -.045f}, {.19f, .39f, .17f}, 16},
    {{ .34f, .14f, -.055f}, {.17f, .39f, .19f}, -8},
    {{ .18f, -.30f, -.06f}, {.17f, .37f, .21f}, -33},
    {{-.12f, -.65f, -.035f}, {.25f, .27f, .20f}, -9},  // Lobule
    {{-.30f, -.27f, -.02f}, {.14f, .30f, .19f}, -3},  // Tragus
    {{ .005f, -.40f, .065f}, {.23f, .15f, .115f}, 16},
    {{ .115f, .19f, .010f}, {.11f, .44f, .16f}, -14},  // Antihelix
    {{-.033f, .245f, .015f}, {.105f, .27f, .14f}, -40},
};

struct Plane { Vec normal; float distance; };

struct Shape {
    const Ellipsoid* ellipsoids = nullptr;
    unsigned count = 0;
    std::array<Plane, 20> planes{};
    unsigned planeCount = 0;

    static Shape wedge()
    {
        Shape shape;
        const Vec slope{-.51f, 0, 1};
        const Plane sides[] = {
            {{1, 0, 0}, .92f}, {{-1, 0, 0}, .92f},
            {{0, 1, 0}, .65f}, {{0, -1, 0}, .70f},
            {slope.unit(), .11f / std::sqrt(slope.dot(slope))},
            {{0, 0, -1}, .43f},
        };
        for (const Plane& side : sides) shape.planes[shape.planeCount++] = side;
        for (unsigned i = 0; i < 6; ++i) {
            for (unsigned j = i + 1; j < 6; ++j) {
                if (sides[i].normal.dot(sides[j].normal) < -.85f) continue;
                shape.planes[shape.planeCount++] = {sides[i].normal + sides[j].normal,
                    sides[i].distance + sides[j].distance - .047f};
            }
        }
        return shape;
    }

    // Merge the analytic intervals of overlapping ellipsoids. A flight can
    // cross any seam within a union before it reaches the exterior boundary.
    Interval intersect(const Ray& ray, int* entrySurface = nullptr) const
    {
        if (planeCount) {
            Interval chord{-infinity, infinity};
            for (unsigned index = 0; index < planeCount; ++index) {
                const Plane& plane = planes[index];
                const float offset = plane.distance - plane.normal.dot(ray.origin);
                const float cosine = plane.normal.dot(ray.direction);
                if (std::abs(cosine) < 1e-8f) {
                    if (offset < 0) return {};
                    continue;
                }
                const float distance = offset / cosine;
                if (cosine > 0) {
                    chord.exit = std::min(chord.exit, distance);
                } else if (distance > chord.enter) {
                    chord.enter = distance;
                    if (entrySurface) *entrySurface = int(index);
                }
                if (chord.exit <= chord.enter) return {};
            }
            return chord;
        }

        Interval intervals[16];
        unsigned intervalCount = 0;
        Interval first;
        for (unsigned index = 0; index < count; ++index) {
            const Interval chord = ellipsoids[index].interval(ray);
            if (chord.exit <= 0) continue;
            intervals[intervalCount++] = chord;
            if (chord.enter < first.enter) {
                first = chord;
                if (entrySurface) *entrySurface = int(index);
            }
        }
        float previousExit;
        do {
            previousExit = first.exit;
            for (unsigned index = 0; index < intervalCount; ++index) {
                const Interval& chord = intervals[index];
                if (chord.enter <= first.exit) first.exit = std::max(first.exit, chord.exit);
            }
        } while (first.exit > previousExit);
        return first;
    }

    Vec normal(Vec p, int surface) const
    {
        return planeCount ? planes[surface].normal.unit() : ellipsoids[surface].normal(p);
    }

    float insideDistance(Vec p, Vec direction) const
    {
        const Interval chord = intersect({p, direction});
        return chord.enter <= epsilon && chord.exit > 0 ? chord.exit : 0;
    }
};

struct Sampler {
    std::uint32_t state;
    explicit Sampler(std::uint32_t seed) : state(seed)
    {
        state = (state ^ (state >> 16)) * 0x7feb352du;
        state = (state ^ (state >> 15)) * 0x846ca68bu;
        state ^= state >> 16;
        if (!state) state = 1;
    }

    float next()
    {
        state ^= state << 13;
        state ^= state >> 17;
        state ^= state << 5;
        return (float(state >> 9) + .5f) * (1.0f / 8388608.0f);
    }
};

using Spectrum = std::array<float, 3>;
struct Light { Vec direction; Spectrum irradiance; };

struct Scene {
    const char* name;
    Shape shape;
    Spectrum reflectance, distanceMM;
    float anisotropy;
    std::array<Light, 2> lights;
    Vec camera;
    float height, floor, gloss, glossPower, diffuseCoat;
    Spectrum ambient;
};

float phase(float cosine, float g)
{
    const float inverse = 1 + g * g - 2 * g * cosine;
    return (1 - g * g) / (4 * pi * inverse * std::sqrt(inverse));
}

Vec scatter(Vec direction, float g, Sampler& rng)
{
    const float u = rng.next();
    float cosine = 2 * u - 1;
    if (std::abs(g) > 1e-3f) {
        const float ratio = (1 - g * g) / (1 - g + 2 * g * u);
        cosine = std::clamp((1 + g * g - ratio * ratio) / (2 * g), -1.0f, 1.0f);
    }
    const float sine = std::sqrt(std::max(0.0f, 1 - cosine * cosine));
    const float phi = 2 * pi * rng.next();
    const Vec axis = std::abs(direction.y) > 0.95f ? Vec{1, 0, 0} : Vec{0, 1, 0};
    const Vec tangent = direction.cross(axis).unit();
    return direction * cosine + tangent * (sine * std::cos(phi))
           + direction.cross(tangent) * (sine * std::sin(phi));
}

float walk(const Scene& scene, const Medium& medium, unsigned channel,
           Vec p, Vec direction, float boundary, Sampler& rng)
{
    float value = 0;
    float weight = 1;
    for (unsigned bounce = 0; bounce < 48; ++bounce) {
        const float distance = moonray::pbr::walkFlight(1.f-rng.next(), medium.extinction);
        if (distance >= boundary) {
            Vec exit = p + direction * boundary;
            int id = 0;
            scene.shape.intersect({exit + direction * epsilon, direction * -1.f}, &id);
            Vec normal = scene.shape.normal(exit, id);
            value += weight * scene.ambient[channel];
            for (const Light& light : scene.lights) {
                const float c = normal.dot(light.direction);
                if (c > 0) value += weight * light.irradiance[channel] * c / pi;
            }
            break;
        }

        p = p + direction * distance;
        weight *= medium.albedo;
        if (weight <= 0) break;

        if (bounce >= 5) {
            const float survival = std::min(.89f, weight);
            if (rng.next() >= survival) break;
            weight /= survival;
        }
        direction = scatter(direction, medium.g, rng);
        boundary = scene.shape.insideDistance(p, direction);
    }
    return value;
}

Spectrum backdrop(const Scene& scene, const Ray& ray, float imageY)
{
    const float glow = std::exp(-2.2f * ray.origin.x * ray.origin.x - .5f * imageY * imageY);
    const float distance = (scene.floor - ray.origin.y) / ray.direction.y;
    if (distance <= 0) return {.014f, .017f, .024f};
    const Vec floor = ray.origin + ray.direction * distance;
    const float radius = 2.8f * floor.x * floor.x + 3.7f * (floor.z + .07f) * (floor.z + .07f);
    const float shadow = 1 - .73f * std::exp(-radius);
    const float light = .027f + .034f * glow * std::exp(-.10f * floor.dot(floor));
    return {light * shadow * .84f, light * shadow * .95f, light * shadow * 1.12f};
}

Spectrum sample(const Scene& scene, const std::array<Medium, 3>& media, const Ray& ray,
                float imageY, Sampler& rng)
{
    int surface = 0;
    const Interval chord = scene.shape.intersect(ray, &surface);
    const float floor = (scene.floor - ray.origin.y) / ray.direction.y;
    if (chord.enter >= chord.exit || chord.enter >= floor) return backdrop(scene, ray, imageY);
    const Vec p = ray.origin + ray.direction * chord.enter;
    const Vec n = scene.shape.normal(p, surface);
    const float facing = std::clamp(-n.dot(ray.direction), 0.0f, 1.0f);
    const float fresnel = .035f + .965f * std::pow(1 - facing, 5);
    Spectrum out{};
    for (const Light& light : scene.lights) {
        const float cosine = std::max(0.0f, n.dot(light.direction));
        if (cosine <= 0) continue;
        const Vec halfway = (light.direction - ray.direction).unit();
        const float diffuse = scene.diffuseCoat * cosine / pi;
        const float gloss = scene.gloss * std::pow(std::max(0.0f, n.dot(halfway)), scene.glossPower) * cosine;
        for (unsigned c = 0; c < 3; ++c) {
            out[c] += light.irradiance[c] * (diffuse * scene.reflectance[c] + gloss);
        }
    }

    // The thin display coat carries the surface sheen. Transport below uses
    // index-matched boundaries and the fitted, homogeneous RGB coefficients.
    float tint = 1;
    if (scene.shape.ellipsoids == marble) {
        const float vein = std::sin(15 * (p.x + .37f * p.y) + 1.9f * std::sin(7 * p.y + 2 * p.z));
        tint -= .075f * std::pow(std::abs(vein), 18);
    }
    const float width = chord.exit - chord.enter;
    const float offset = std::min(epsilon, .25f * width);
    constexpr unsigned paths = 128;
    const Sampler initial = rng;
    for (unsigned c = 0; c < 3; ++c) {
        rng = initial;
        float transport = 0;
        for (unsigned path = 0; path < paths; ++path) {
            const Vec axis = std::abs(n.y) > .95f ? Vec{1,0,0} : Vec{0,1,0};
            const Vec t = n.cross(axis).unit();
            const float u = rng.next(), phi = 2*pi*rng.next();
            const Vec d = n*(-std::sqrt(u)) + (t*std::cos(phi)+n.cross(t)*std::sin(phi))*std::sqrt(1-u);
            const Vec start = p - n*offset;
            transport += walk(scene, media[c], c, start, d, scene.shape.insideDistance(start, d), rng);
        }
        out[c] += tint * (1 - fresnel) * transport / paths;
    }
    return out;
}

unsigned char display(float value)
{
    value *= .48f;
    value = std::clamp(value * (1 + .35f * value) / (1 + value), 0.0f, 1.0f);
    const float srgb = value < .0031308f ? 12.92f * value : 1.055f * std::pow(value, 1 / 2.4f) - .055f;
    return static_cast<unsigned char>(255 * srgb + .5f);
}

constexpr int imageWidth = 264;
constexpr int imageHeight = 184;

bool render(const Scene& scene, float metersPerUnit, const char* scale)
{
    std::array<Medium, 3> media{};
    for (unsigned c = 0; c < 3; ++c) {
        media[c] = medium(scene.reflectance[c], scene.distanceMM[c], metersPerUnit, scene.anisotropy);
        // Directions and intersection distances use nominal shape units.
        // Convert inverse authored units to inverse shape units for flight sampling.
        media[c].extinction *= metersPerShapeUnit / metersPerUnit;
        if (!std::isfinite(media[c].extinction) || media[c].extinction <= 0 ||
            !std::isfinite(media[c].albedo) || media[c].albedo < 0 || media[c].albedo > 1 ||
            !std::isfinite(media[c].g) || std::abs(media[c].g) >= 1) return false;
    }

    const Vec towardCamera = scene.camera.unit();
    const Vec xAxis = Vec{0, 1, 0}.cross(towardCamera).unit();
    const Vec yAxis = towardCamera.cross(xAxis);
    const Vec camera = towardCamera * 6;
    const std::string file = std::string("sss-") + scene.name + "-" + scale + ".ppm";
    std::ofstream out(file, std::ios::binary);
    if (!out) return false;
    out << "P6\n" << imageWidth << ' ' << imageHeight << "\n255\n";
    for (int y = 0; y < imageHeight; ++y) {
        for (int x = 0; x < imageWidth; ++x) {
            Sampler rng(1u + unsigned(y * imageWidth + x));
            Spectrum pixel{};
            for (int sy = 0; sy < 2; ++sy) {
                for (int sx = 0; sx < 2; ++sx) {
                    const float u = x + (sx + rng.next()) * .5f - imageWidth * .5f;
                    const float v = imageHeight * .5f - y - (sy + rng.next()) * .5f;
                    const float imageX = u * scene.height / imageHeight;
                    const float imageY = v * scene.height / imageHeight;
                    const Ray ray{camera + xAxis * imageX + yAxis * imageY, towardCamera * -1};
                    const Spectrum color = sample(scene, media, ray, imageY, rng);
                    for (unsigned c = 0; c < 3; ++c) pixel[c] += color[c] * .25f;
                }
            }
            const unsigned char rgb[] = {display(pixel[0]), display(pixel[1]), display(pixel[2])};
            out.write(reinterpret_cast<const char*>(rgb), sizeof(rgb));
        }
    }
    out.close();
    if (out) std::cout << file << '\n';
    return bool(out);
}

} // namespace sss_preview

inline int sssPreview()
{
    using namespace sss_preview;
    const Scene scenes[] = {
        {"marble", {marble, sizeof(marble) / sizeof(*marble)}, {.87f, .89f, .91f}, {8, 8, 9}, .14f,
         {{{Vec{-.58f, .75f, .73f}.unit(), {8.4f, 8.15f, 7.7f}},
           {Vec{.65f, .35f, -.55f}.unit(), {3.8f, 4.5f, 5.8f}}}},
         {.28f, .13f, 1}, 2.56f, -1.125f, .053f, 24, .061f, {.022f, .027f, .037f}},
        {"wax", Shape::wedge(), {.94f, .76f, .48f}, {15, 9, 5}, .52f,
         {{{Vec{-.35f, .38f, -.9f}.unit(), {15, 10.1f, 6.8f}},
           {Vec{.50f, .67f, .58f}.unit(), {2.6f, 2.5f, 2.3f}}}},
         {.36f, .18f, 1}, 2.12f, -.696f, .089f, 23, .052f, {.026f, .026f, .024f}},
        {"skin", {skin, sizeof(skin) / sizeof(*skin)}, {.78f, .45f, .31f}, {3.4f, 1.8f, 1.15f}, .54f,
         {{{Vec{-.55f, .62f, .73f}.unit(), {8.1f, 7.5f, 7.0f}},
           {Vec{.38f, .52f, -.83f}.unit(), {12.0f, 8.5f, 6.6f}}}},
         {.22f, .17f, 1}, 2.16f, -.911f, .14f, 38, .08f, {.023f, .018f, .018f}},
    };
    for (const Scene& scene : scenes) {
        if (!render(scene, 1.0f, "m") || !render(scene, .01f, "cm")) {
            std::cerr << "SSS preview failed for " << scene.name << '\n';
            return 1;
        }
    }
    return 0;
}
