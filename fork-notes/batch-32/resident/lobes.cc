#include "path.h"
#include "lobes_ispc.h"

#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <vector>

namespace {

using Clock = std::chrono::steady_clock;
using transport::Frame;
using transport::Material;
using transport::xyz;

constexpr int count = 32771;
constexpr int trials = 7;

struct Inputs {
    std::vector<float> no, ix, iy, iz, roughness;

    Inputs() : no(count), ix(count), iy(count), iz(count), roughness(count)
    {
        for (int i = 0; i < count; ++i) {
            const uint key = transport::mixBits(uint(i));
            no[i] = transport::randomFloat(key, 1u);
            const float ni = transport::randomFloat(key, 2u);
            const float azimuth = transport::randomFloat(key, 3u);
            const V wi = transport::azimuth(transport::root((1.0f - ni) * (1.0f + ni)), ni, azimuth);
            ix[i] = wi.x;
            iy[i] = wi.y;
            iz[i] = i % 23 == 0 ? -wi.z : wi.z;
            roughness[i] = transport::randomFloat(key, 4u);
            if (i % 19 == 0) {
                roughness[i] = 0.0f;
            } else if (i % 19 == 1) {
                roughness[i] = 1.0f;
            }
            if (i % 29 == 0) {
                no[i] = 1.0f;
            } else if (i % 29 == 1) {
                no[i] = 1e-4f;
            }
        }
    }
};

void sharedEval(const Inputs& in, Material material, float* output)
{
    const Frame frame = {xyz(1.0f, 0.0f, 0.0f), xyz(0.0f, 1.0f, 0.0f), xyz(0.0f, 0.0f, 1.0f)};
    for (int i = 0; i < count; ++i) {
        const float no = in.no[i];
        const V wo = xyz(transport::root((1.0f - no) * (1.0f + no)), 0.0f, no);
        const V wi = xyz(in.ix[i], in.iy[i], in.iz[i]);
        material.roughness = in.roughness[i];
        material.alpha = std::max(0.015f, material.roughness * material.roughness);
        const auto result = transport::evaluateBsdf(material, frame, wo, wi);
        output[i] = result.f.x;
        output[count + i] = result.f.y;
        output[2 * count + i] = result.f.z;
        output[3 * count + i] = result.pdf;
    }
}

void generatedEval(const Inputs& in, Material material, float* output)
{
    ispc::evaluateLobes(count, material.model, material.albedo.x, material.albedo.y, material.albedo.z,
                       in.no.data(), in.ix.data(), in.iy.data(), in.iz.data(), in.roughness.data(), output);
}

template<class Evaluate>
double timeEval(Evaluate evaluate, const Inputs& in, Material material, std::vector<float>& output)
{
    const auto start = Clock::now();
    evaluate(in, material, output.data());
    const auto end = Clock::now();
    return std::chrono::duration<double, std::nano>(end - start).count() / count;
}

struct Error {
    float absolute = 0.0f;
    float scaled = 0.0f;
    int failures = 0;
};

Error compare(const std::vector<float>& shared, const std::vector<float>& generated, int start, int end)
{
    Error result;
    for (int i = start; i < end; ++i) {
        const float a = shared[i];
        const float b = generated[i];
        if (!std::isfinite(a) || !std::isfinite(b) || a < 0.0f || b < 0.0f) {
            ++result.failures;
            continue;
        }
        const float absolute = std::abs(a - b);
        const float scaled = absolute / (1e-5f + 1e-3f * std::max(std::abs(a), std::abs(b)));
        result.absolute = std::max(result.absolute, absolute);
        result.scaled = std::max(result.scaled, scaled);
        result.failures += scaled > 1.0f;
    }
    return result;
}

} // namespace

int main()
{
    const Inputs in;
    std::vector<float> shared(4 * count);
    std::vector<float> generated(4 * count);
    const char* names[] = {"eon", "ggx+eon", "coat+eon"};
    int failures = 0;
    std::puts("lobe\tcases\tshared_ns_per_eval\tispc_ns_per_eval\tmax_f_error\tmax_pdf_error\tmax_tolerance_ratio\tfailures");
    for (uint model = 0; model < 3u; ++model) {
        const Material material = transport::materialFor(Params{1, 1, model, 0, 0, 0, 0, 0.35f, 1},
                                                         transport::sculpture);
        sharedEval(in, material, shared.data());
        generatedEval(in, material, generated.data());
        std::array<double, trials> sharedTime{}, generatedTime{};
        for (int trial = 0; trial < trials; ++trial) {
            if (trial % 2 == 0) {
                sharedTime[trial] = timeEval(sharedEval, in, material, shared);
                generatedTime[trial] = timeEval(generatedEval, in, material, generated);
            } else {
                generatedTime[trial] = timeEval(generatedEval, in, material, generated);
                sharedTime[trial] = timeEval(sharedEval, in, material, shared);
            }
        }
        const Error f = compare(shared, generated, 0, 3 * count);
        const Error pdf = compare(shared, generated, 3 * count, 4 * count);
        std::sort(sharedTime.begin(), sharedTime.end());
        std::sort(generatedTime.begin(), generatedTime.end());
        std::printf("%s\t%d\t%.3f\t%.3f\t%.8g\t%.8g\t%.6g\t%d\n", names[model], count,
                    sharedTime[trials / 2], generatedTime[trials / 2], f.absolute, pdf.absolute,
                    std::max(f.scaled, pdf.scaled), f.failures + pdf.failures);
        failures += f.failures + pdf.failures;
    }
    return failures != 0;
}
