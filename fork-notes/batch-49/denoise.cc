// Exercise the staged MoonRay wrapper, including destruction after failed setup.
#include <mcrt_denoise/denoiser/Denoiser.h>
#include <mach-o/dyld.h>
#include <cmath>
#include <cstdio>
#include <vector>
#include <string>

int main()
{
    using namespace moonray::denoiser;
    for (auto mode : {OPEN_IMAGE_DENOISE_CPU, METAL}) {
        for (int width : {0, 64, 32, 96}) {
            const int height = 40;
            std::string error;
            Denoiser filter(mode, width, height, true, true, &error);
            if (!width) {
                if (error.empty()) return 1;
                continue;
            }
            if (!error.empty()) { std::fprintf(stderr, "%s\n", error.c_str()); return 2; }
            std::vector<float> pixels(width * height * 4, .45f), normal(pixels.size()), out(pixels.size());
            for (size_t i = 0; i < pixels.size(); i += 4) {
                normal[i+2] = 1.f;
                pixels[i+3] = .25f;
            }
            filter.denoise(pixels.data(), pixels.data(), normal.data(), out.data(), &error);
            if (!error.empty()) return 3;
            double sum = 0;
            for (size_t i = 0; i < pixels.size(); ++i) {
                if (!std::isfinite(out[i])) return 4;
                if (i % 4 == 3) { if (out[i] != .25f) return 5; }
                else sum += out[i];
            }
            double mean = sum / (width * height * 3);
            std::printf("%s %d mean %.6f\n", mode == METAL ? "Metal" : "CPU", width, mean);
            if (std::abs(mean - .45) > .05) return 6;
        }
    }
    bool metal = false, cpu = false;
    for (uint32_t i = 0; i < _dyld_image_count(); ++i) {
        const std::string name = _dyld_get_image_name(i);
        metal |= name.find("libOpenImageDenoise_device_metal.2.5.1") != std::string::npos;
        cpu |= name.find("libOpenImageDenoise_device_cpu.2.5.1") != std::string::npos;
    }
    return metal && cpu ? 0 : 7;
}
