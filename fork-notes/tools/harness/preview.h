#pragma once

// Standalone preview of the scalar MoonRay lobes in Lobes, included after its definition.
#include <moonray/rendering/shading/bsdf/Fresnel.h>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <limits>
#include <optional>
#include <string>
#ifdef COMPARE_VMF
#include "Vmf.h"
#endif

namespace material_preview {
using scene_rdl2::math::Color;
using scene_rdl2::math::Vec3f;
using moonray::shading::BsdfSlice;
using moonray::shading::OneMinusVelvetFresnel;
constexpr float pi = 3.141592653589793238f;
constexpr float epsilon = 0.00015f;
constexpr int width = 356, height = 216;
constexpr float infinity = std::numeric_limits<float>::infinity();

struct Ray {
    Vec3f origin, direction, inverse;
    Ray(Vec3f o, Vec3f d) : origin(o), direction(d), inverse(1 / d.x, 1 / d.y, 1 / d.z) {}
};

struct Box {
    Vec3f lo = Vec3f(infinity), hi = Vec3f(-infinity);
    void extend(Vec3f p) {
        for (int axis = 0; axis < 3; ++axis) {
            lo[axis] = std::min(lo[axis], p[axis]);
            hi[axis] = std::max(hi[axis], p[axis]);
        }
    }
    bool intersects(const Ray& ray, float limit) const {
        float near = epsilon, far = limit;
        for (int axis = 0; axis < 3; ++axis) {
            const float a = (lo[axis] - ray.origin[axis]) * ray.inverse[axis];
            const float b = (hi[axis] - ray.origin[axis]) * ray.inverse[axis];
            near = std::max(near, std::min(a, b));
            far = std::min(far, std::max(a, b));
        }
        return near <= far;
    }
};

struct Vertex { Vec3f p, n; };
struct Triangle { int a, b, c; Vec3f center; };
struct Node { Box box; int first, count, right; };
struct Hit {
    float t = infinity;
    Vec3f normal, geometric;
    bool ground = false;
};

class Scene {
    std::vector<Vertex> vertices;
    std::vector<Triangle> triangles;
    std::vector<Node> nodes;

    static Vec3f cloth(float u, float angle) {
        const float phase = angle + .13f * u * std::sin(3 * angle);
        const float folds = .77f * std::cos(8 * phase + 1.65f * u) +
                            .23f * std::sin(5 * phase - .24f);
        const float radius = .72f * std::sin(2.07f * u) + .29f * u +
                             .19f * u * u * folds;
        const float hem = std::pow(u, 5) * (.10f + .070f * std::sin(3 * angle - .9f)
                                                 + .055f * std::cos(8 * phase));
        const float z = 1.73f - 1.51f * (1 - std::cos(1.63f * u)) + hem;
        return Vec3f(1.04f + radius * std::cos(angle), .03f + radius * std::sin(angle), z);
    }

    void triangle(int a, int b, int c) {
        triangles.push_back({a, b, c, (vertices[a].p + vertices[b].p + vertices[c].p) / 3.f});
    }

    int build(int first, int end) {
        Box bounds, centers;
        for (int i = first; i < end; ++i) {
            const Triangle& t = triangles[i];
            bounds.extend(vertices[t.a].p);
            bounds.extend(vertices[t.b].p);
            bounds.extend(vertices[t.c].p);
            centers.extend(t.center);
        }
        const int node = static_cast<int>(nodes.size());
        const int count = end - first;
        nodes.push_back({bounds, first, count, 0});
        if (count > 5) {
            const Vec3f extent = centers.hi - centers.lo;
            int axis = extent.x < extent.y ? 1 : 0;
            if (extent[axis] < extent.z) axis = 2;
            const int middle = first + count / 2;
            std::nth_element(triangles.begin() + first, triangles.begin() + middle,
                             triangles.begin() + end, [axis](const Triangle& a, const Triangle& b) {
                                 return a.center[axis] < b.center[axis];
                             });
            build(first, middle);
            const int right = build(middle, end);
            nodes[node] = {bounds, node + 1, 0, right};
        }
        return node;
    }

    bool mesh(const Ray& r, Hit& h, bool any) const {
        std::array<int, 64> pending;
        int count = 0;
        pending[count++] = 0;
        bool found = false;
        while (count) {
            const Node& n = nodes[pending[--count]];
            if (!n.box.intersects(r, h.t)) continue;
            if (!n.count) {
                pending[count++] = n.right;
                pending[count++] = n.first;
                continue;
            }
            for (int i = n.first; i < n.first + n.count; ++i) {
                const Triangle& t = triangles[i];
                const Vertex& a = vertices[t.a];
                const Vertex& b = vertices[t.b];
                const Vertex& c = vertices[t.c];
                const Vec3f ab = b.p - a.p, ac = c.p - a.p;
                const Vec3f p = cross(r.direction, ac);
                const float det = dot(ab, p);
                if (std::abs(det) < 1.e-9f) continue;
                const float inv = 1.f / det;
                const Vec3f s = r.origin - a.p;
                const float u = dot(s, p) * inv;
                if (u < 0.f || u > 1.f) continue;
                const Vec3f q = cross(s, ab);
                const float v = dot(r.direction, q) * inv;
                if (v < 0.f || u + v > 1.f) continue;
                const float d = dot(ac, q) * inv;
                if (d <= epsilon || d >= h.t) continue;
                if (any) return true;
                h = {d, normalize((1 - u - v) * a.n + u * b.n + v * c.n),
                        normalize(cross(ab, ac)), false};
                if (det < 0) {
                    h.geometric = -h.geometric;
                    h.normal = -h.normal;
                }
                if (dot(h.normal, r.direction) >= 0) h.normal = h.geometric;
                found = true;
            }
        }
        return found;
    }

public:
    Scene() {
        constexpr int rings = 29, around = 128;
        vertices.push_back({cloth(0, 0), Vec3f(0, 0, 1)});
        for (int ring = 1; ring <= rings; ++ring) {
            const float u = static_cast<float>(ring) / rings;
            for (int j = 0; j < around; ++j) {
                const float a = 2 * pi * j / around;
                const Vec3f du = cloth(u + .0005f, a) - cloth(u - .0005f, a);
                const Vec3f da = cloth(u, a + .0005f) - cloth(u, a - .0005f);
                vertices.push_back({cloth(u, a), normalize(cross(du, da))});
            }
        }
        for (int j = 0; j < around; ++j) triangle(0, 1 + j, 1 + (j + 1) % around);
        for (int ring = 1; ring < rings; ++ring) {
            for (int j = 0; j < around; ++j) {
                const int a = 1 + (ring - 1) * around + j;
                const int b = 1 + (ring - 1) * around + (j + 1) % around;
                triangle(a, a + around, b + around);
                triangle(a, b + around, b);
            }
        }
        build(0, static_cast<int>(triangles.size()));
    }

    bool intersect(const Ray& r, Hit& h, bool any = false) const {
        constexpr float radius = .82f;
        const Vec3f center(-1.04f, -.06f, radius);
        bool found = false;
        const Vec3f offset = r.origin - center;
        const float b = dot(offset, r.direction);
        const float discr = b * b - dot(offset, offset) + radius * radius;
        if (discr > 0.f) {
            const float root = std::sqrt(discr);
            float t = -b - root;
            if (t <= epsilon) t = -b + root;
            if (t > epsilon && t < h.t) {
                if (any) return true;
                const Vec3f normal = (offset + t * r.direction) / radius;
                h = {t, normal, normal, false};
                found = true;
            }
        }
        if (r.direction.z < 0.f) {
            const float t = -r.origin.z / r.direction.z;
            if (t > epsilon && t < h.t) {
                if (any) return true;
                h = {t, Vec3f(0, 0, 1), Vec3f(0, 0, 1), true};
                found = true;
            }
        }
        return mesh(r, h, any) || found;
    }
};

struct Material {
    const char* name;
    Color base, sheen;
    float diffuseRoughness, velvetRoughness, weight;
};

struct Basis {
    Vec3f x, y;
    explicit Basis(Vec3f n) {
        const auto axis = std::abs(n.z) > .9f ? Vec3f(0, 1, 0) : Vec3f(0, 0, 1);
        x = normalize(cross(axis, n));
        y = cross(n, x);
    }
};

struct Sampler {
    std::uint32_t state;
    unsigned sample, dimension = 0;
    float next() {
        // Per-pixel randomized Halton sequence, shared by every material/model.
        constexpr unsigned primes[] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37};
        const unsigned base = primes[dimension++];
        const float inverse = 1.f / base;
        float digit = inverse, value = 0;
        for (unsigned index = sample + 1; index; index /= base) {
            value += digit * (index % base);
            digit *= inverse;
        }
        state += 0x9e3779b9u;
        std::uint32_t hash = state;
        hash = (hash ^ (hash >> 16)) * 0x21f0aaadu;
        hash = (hash ^ (hash >> 15)) * 0x735a2d97u;
        hash ^= hash >> 15;
        value += static_cast<float>(hash >> 8) * (1.f / 16777216.f);
        return value >= 1.f ? value - 1.f : value;
    }
};

struct Light {
    Vec3f center, normal;
    Basis basis;
    float radius;
    Color emission;

    Light(Vec3f c, float r, Color e) :
        center(c), normal(normalize(Vec3f(0, 0, .6f) - c)), basis(normal), radius(r), emission(e) {}
};

struct Surface {
    const Hit& hit;
    const Material& material;
    const int model;
    const BsdfSlice slice;
    std::optional<Lobes> diffuse;
    std::optional<FabricVelvetBsdfLobe> sheen;
    Color attenuation = Color(1.f);

    Surface(const Hit& h, const Material& mat, int m, Vec3f wo) :
        hit(h), material(mat), model(m), slice(h.normal, wo, true, true, ShadowTerminatorFix(0)) {
        if (hit.ground) return;
        if (model != 4) diffuse.emplace(hit.normal, mat.base, mat.diffuseRoughness, model);
        if (mat.weight == 0) return;
        const float rough = std::clamp(.05f + mat.velvetRoughness, .05f, 1.f);
        sheen.emplace(hit.normal, rough, mat.sheen);
#ifdef NEW_MODELS
        if (model == 1) sheen->setLtcRoughness(mat.velvetRoughness);
        OneMinusVelvetFresnel fresnel(model == 1 ? mat.velvetRoughness : rough, model == 1);
#else
        OneMinusVelvetFresnel fresnel(rough);
#endif
        fresnel.setWeight(mat.weight);
        attenuation = fresnel.eval(dot(hit.normal, wo));
    }

    Color evaluate(Vec3f wi) const {
        const float cosine = dot(hit.normal, wi);
        if (cosine <= 0.f || dot(hit.geometric, wi) <= 0.f) return Color(0.f);
        if (hit.ground) return Color(.175f, .188f, .207f) * (cosine / pi);
#ifdef COMPARE_VMF
        if (model == 4) {
            const float mu = dot(hit.normal, slice.getWo());
            const float projected = dot(slice.getWo(), wi) - mu * cosine;
            // The analytic vMF harness only supports this endpoint.
            return Color(vmfEval(mu, cosine, projected, 1.f, material.base.r),
                         vmfEval(mu, cosine, projected, 1.f, material.base.g),
                         vmfEval(mu, cosine, projected, 1.f, material.base.b)) * cosine;
        }
#endif
        Color f = diffuse->at(model).eval(slice, wi) * attenuation;
        if (sheen) f += sheen->eval(slice, wi) * material.weight;
        return f;
    }
};

inline Color directLight(const Scene& scene, const Light& light, const Surface& surface,
                         Vec3f p, Vec3f origin, float u, float v) {
    const float r = light.radius * std::sqrt(u);
    const float a = 2 * pi * v;
    const Vec3f sample = light.center + r * (light.basis.x * std::cos(a) + light.basis.y * std::sin(a));
    const Vec3f delta = sample - p;
    const float distanceSquared = dot(delta, delta);
    const Vec3f wi = delta / std::sqrt(distanceSquared);
    const float emitterCosine = dot(light.normal, -wi);
    if (emitterCosine <= 0.f || dot(surface.hit.geometric, wi) <= 0.f ||
        dot(surface.hit.normal, wi) <= 0.f) return Color(0.f);
    const Vec3f shadow = sample - origin;
    const float distance = length(shadow);
    Hit blocker;
    blocker.t = distance - epsilon;
    if (scene.intersect(Ray(origin, shadow / distance), blocker, true)) return Color(0.f);
    return surface.evaluate(wi) * light.emission *
           (emitterCosine * pi * light.radius * light.radius / distanceSquared);
}

inline Color trace(const Scene& scene, const std::array<Light, 2>& lights,
                   const Material& material, int model, Ray ray, Sampler& rng) {
    Color result(0.f), throughput(1.f);
    for (int depth = 0; depth < 2; ++depth) {
        Hit hit;
        if (!scene.intersect(ray, hit)) break;
        const Vec3f p = ray.origin + hit.t * ray.direction;
        const Vec3f origin = p + (2 * epsilon) * hit.geometric;
        const Surface surface(hit, material, model, -ray.direction);
        for (const Light& light : lights) {
            const float u = rng.next(), v = rng.next();
            result += throughput * directLight(scene, light, surface, p, origin, u, v);
        }
        if (depth == 1) break;
        const float u = rng.next(), v = rng.next();
        const float z = std::sqrt(1.f - u);
        const float radial = std::sqrt(u), angle = 2 * pi * v;
        const Basis frame(hit.normal);
        const Vec3f wi = radial * (std::cos(angle) * frame.x + std::sin(angle) * frame.y) +
                         z * hit.normal;
        if (z <= 0.f || dot(hit.geometric, wi) <= 0.f) break;
        // Independent cosine proposal keeps the two estimators comparable.
        throughput = throughput * surface.evaluate(wi) * (pi / z);
        ray = Ray(origin, wi);
    }
    return result;
}

inline unsigned char display(float value) {
    const float mapped = 1.f - std::exp(-1.30f * std::max(0.f, value));
    const float srgb = mapped <= .0031308f ? 12.92f * mapped :
                       1.055f * std::pow(mapped, 1.f / 2.4f) - .055f;
    return static_cast<unsigned char>(std::lround(255.f * srgb));
}

inline bool render(const Scene& scene, const std::array<Light, 2>& lights,
                   const Material& material, int model, const std::string& path, int spp) {
    const Vec3f target(0, 0, .90f), camera(.22f, -6.8f, 3.60f);
    const Vec3f look = normalize(target - camera);
    const Vec3f right = normalize(cross(look, Vec3f(0, 0, 1)));
    const Vec3f up = cross(right, look);
    constexpr float scale = 4.65f / width;
    std::array<unsigned char, 3 * width> row;
    std::ofstream file(path, std::ios::binary);
    file << "P6\n" << width << " " << height << "\n255\n";
    for (int y = 0; y < height; ++y) {
        for (int x = 0; x < width; ++x) {
            Color radiance(0.f);
            for (int sample = 0; sample < spp; ++sample) {
                Sampler rng{static_cast<std::uint32_t>(x + width * y) * 0x85ebca6bu,
                            static_cast<unsigned>(sample)};
                const float u = (x + rng.next() - width * .5f) * scale;
                const float v = (height * .5f - y - rng.next()) * scale;
                const Ray ray(camera + u * right + v * up, look);
                radiance += trace(scene, lights, material, model, ray, rng);
            }
            row[3 * x] = display(radiance.r / spp);
            row[3 * x + 1] = display(radiance.g / spp);
            row[3 * x + 2] = display(radiance.b / spp);
        }
        file.write(reinterpret_cast<const char*>(row.data()), row.size());
    }
    file.close();
    if (!file) std::cerr << "Could not write " << path << "\n";
    return static_cast<bool>(file);
}

} // namespace material_preview

inline int preview() {
    using namespace material_preview;
    const Scene scene;
    const std::array<Light, 2> lights = {{
        {Vec3f(-3.10f, -4.25f, 4.65f), 1.65f, Color(5.5f, 5.2f, 4.8f)},
        {Vec3f(2.40f, 1.85f, 3.75f), 1.25f, Color(3.35f, 3.66f, 4.15f)}
    }};
    const Material materials[] = {
        {"chalk", Color(.77f, .73f, .64f), Color(0.f), .92f, 0.f, 0.f},
        {"terracotta", Color(.51f, .128f, .063f), Color(0.f), .86f, 0.f, 0.f},
        {"velvet", Color(.047f, .068f, .118f), Color(.52f, .41f, .68f), .47f, .48f, .85f},
        {"dusty", Color(.092f, .058f, .044f), Color(.63f, .45f, .32f), .77f, .73f, .44f}
    };
    const char* configured = std::getenv("MOONRAY_PREVIEW_SPP");
    const int spp = configured ? std::clamp(std::atoi(configured), 1, 128) : 16;
#ifdef NEW_MODELS
    constexpr int model = 1;
    const std::string prefix = "new-";
#else
    constexpr int model = 0;
    const std::string prefix = "old-";
#endif
    for (const Material& material : materials) {
        if (!render(scene, lights, material, model, prefix + material.name + ".ppm", spp)) return 1;
    }
#if defined(NEW_MODELS) && defined(COMPARE_VMF)
    const Material porous = {"porous", Color(.63f, .55f, .42f), Color(0.f), 1.f, 0.f, 0.f};
    if (!render(scene, lights, porous, 1, "eon-porous.ppm", spp) ||
        !render(scene, lights, porous, 4, "vmf-porous.ppm", spp)) return 1;
#endif
    return 0;
}
