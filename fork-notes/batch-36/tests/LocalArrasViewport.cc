// Exercise the production Solaris renderer against a real local execComp, without Houdini.
#include "ArrasRenderer.h"

#include <scene_rdl2/scene/rdl2/AsciiReader.h>
#include <scene_rdl2/scene/rdl2/SceneContext.h>
#include <scene_rdl2/scene/rdl2/SceneObject.h>
#include <scene_rdl2/scene/rdl2/SceneVariables.h>

#include <algorithm>
#include <array>
#include <cerrno>
#include <chrono>
#include <csignal>
#include <cmath>
#include <optional>
#include <cstdlib>
#include <iostream>
#include <stdexcept>
#include <string_view>
#include <thread>

#include <libproc.h>
#include <unistd.h>

using namespace std::chrono_literals;
namespace rdl2 = scene_rdl2::rdl2;

namespace {

using Clock = std::chrono::steady_clock;

struct Film
{
    hdMoonray::MoonrayOutput output = hdMoonray::MoonrayOutput::beautyOutput();
    hdMoonray::PixelData pixels;

    double mean() const
    {
        if (pixels.mChannels < 3 || pixels.vec.empty()) {
            throw std::runtime_error("No beauty pixels");
        }
        double total = 0;
        size_t count = 0;
        for (size_t i = 0; i + 2 < pixels.vec.size(); i += pixels.mChannels) {
            for (size_t c = 0; c < 3; ++c) {
                if (!std::isfinite(pixels.vec[i + c])) {
                    throw std::runtime_error("Non-finite beauty pixel");
                }
                total += pixels.vec[i + c];
                ++count;
            }
        }
        return total / count;
    }
};

bool tick(hdMoonray::ArrasRenderer& renderer, Film& film)
{
    renderer.endUpdate();
    return renderer.resolve(film.output, film.pixels);
}

double waitForFilm(hdMoonray::ArrasRenderer& renderer, Film& film,
                   double threshold, bool expectBrighter)
{
    const auto deadline = Clock::now() + 25s;
    std::optional<double> mean;
    while (Clock::now() < deadline) {
        renderer.endUpdate();
        if (renderer.resolve(film.output, film.pixels)) {
            mean = film.mean();
        }
        if (mean && renderer.isFrameComplete() &&
            (expectBrighter ? *mean > threshold : *mean < threshold)) {
            return *mean;
        }
        std::this_thread::sleep_for(8ms);
    }
    throw std::runtime_error("Final beauty did not reach threshold " + std::to_string(threshold) +
                             "; last mean " + (mean ? std::to_string(*mean) : std::string("none")) +
                             "; " + renderer.getStatusString());
}

void editLight(hdMoonray::ArrasRenderer& renderer, rdl2::SceneObject& light, float intensity)
{
    renderer.beginUpdate();
    const rdl2::SceneObject::UpdateGuard edit(&light);
    light.set<rdl2::Float>("intensity", intensity);
}

pid_t workerPid()
{
    std::array<pid_t, 64> children{};
    proc_listchildpids(getpid(), children.data(), sizeof(children));
    pid_t worker = 0;
    for (const auto child : children) {
        if (child <= 0) continue;
        std::array<char, PROC_PIDPATHINFO_MAXSIZE> name{};
        if (proc_name(child, name.data(), name.size()) > 0 &&
            std::string_view(name.data()) == "execComp") {
            if (worker) throw std::runtime_error("More than one local render worker");
            worker = child;
        }
    }
    return worker;
}

void expectGone(pid_t pid)
{
    if (!pid) throw std::runtime_error("No render worker to reap");
    const auto deadline = Clock::now() + 2s;
    while (Clock::now() < deadline) {
        if (kill(pid, 0) == -1 && errno == ESRCH) return;
        std::this_thread::sleep_for(8ms);
    }
    throw std::runtime_error("Render worker was not reaped: " + std::to_string(pid));
}

pid_t waitForReplacement(hdMoonray::ArrasRenderer& renderer, pid_t previous,
                         std::chrono::seconds timeout)
{
    const auto deadline = Clock::now() + timeout;
    while (Clock::now() < deadline) {
        // Model the viewport after convergence. A dead worker must make Hydra
        // nonconverged without an edit before it can expect another execution.
        if (renderer.isUpdateActive()) renderer.endUpdate();
        const auto fresh = workerPid();
        if (fresh && fresh != previous) {
            expectGone(previous);
            return fresh;
        }
        std::this_thread::sleep_for(8ms);
    }
    throw std::runtime_error("Worker was not replaced: " + renderer.getStatusString());
}

void testRecovery(hdMoonray::ArrasRenderer& renderer, Film& film, rdl2::SceneObject& light,
                  double threshold, double expected)
{
    for (int i = 0; i < 10; ++i) {
        const auto dead = workerPid();
        if (!dead || kill(dead, SIGKILL) != 0) {
            throw std::runtime_error("Could not terminate the owned renderer");
        }
        // Do not edit the scene to trigger recovery. The latest committed
        // brightness must come back automatically from a fresh worker.
        const auto fresh = waitForReplacement(renderer, dead, 25s);
        const auto restored = waitForFilm(renderer, film, threshold, true);
        if (workerPid() != fresh) throw std::runtime_error("Recovery replaced a worker twice");
        if (std::abs(restored - expected) > 0.15 * expected) {
            throw std::runtime_error("Replacement worker rendered a different scene");
        }
        std::cout << "Recovered owned worker " << i + 1 << ", mean " << restored << std::endl;
    }
    editLight(renderer, light, 0.05f);
}

void configure(hdMoonray::ArrasRenderer& renderer, const char* scene)
{
    auto& context = renderer.getSceneContext();
    if (const char* path = std::getenv("RDL2_DSO_PATH")) {
        context.setDsoPath(path);
    }
    rdl2::AsciiReader(context).fromFile(scene);
    auto& options = context.getSceneVariables();
    const rdl2::SceneObject::UpdateGuard edit(&options);
    options.set<rdl2::Int>("image_width", 48);
    options.set<rdl2::Int>("image_height", 48);
    options.set<rdl2::Int>("pixel_samples", 2);
}

} // namespace

int main(int argc, char** argv)
{
    if (argc != 3) {
        std::cerr << "usage: LocalArrasViewport source.rdla smoke|burst|continuous|lifecycle|recovery|hang|gaveup\n";
        return 2;
    }
    try {
        pid_t closing = 0;
        {
            hdMoonray::ArrasRenderer renderer;
            renderer.setIsHoudini(true);
            configure(renderer, argv[1]);
            auto* light = renderer.getSceneContext().getSceneObject("key");
            if (!light) {
                throw std::runtime_error("Fixture has no key light");
            }

            Film film;
            renderer.allocate(film.output, film.pixels, {4, 48, 48});
            editLight(renderer, *light, 0.05f);
            const double dark = waitForFilm(renderer, film, -0.01, true);
            editLight(renderer, *light, 36.f);
            const double bright = waitForFilm(renderer, film, std::max(0.001, 4 * dark), true);
            std::cout << "Baseline mean: dark " << dark << ", bright " << bright << '\n';
            const double middle = (dark + bright) / 2;
            const double darkLimit = std::max(0.00015, 4 * dark);

            const std::string_view scenario = argv[2];
            if (scenario == "smoke") {
                editLight(renderer, *light, 0.05f);
            } else if (scenario == "burst") {
                for (int i = 0; i < 200; ++i) {
                    const float intensity = i == 199 ? 0.05f : (i % 2 == 0 ? 36.f : 9.f);
                    editLight(renderer, *light, intensity);
                    tick(renderer, film);
                }
                std::cout << "Authored 200 edits\n";
            } else if (scenario == "continuous") {
                int edits = 0;
                int pictures = 0;
                const auto deadline = Clock::now() + 10s;
                while (Clock::now() < deadline) {
                    editLight(renderer, *light, edits++ % 2 == 0 ? 9.f : 36.f);
                    pictures += tick(renderer, film);
                    std::this_thread::sleep_for(5ms);
                }
                editLight(renderer, *light, 0.05f);
                if (pictures < 2) throw std::runtime_error("No intermediate images during continuous edits");
                std::cout << "Authored " << edits << " edits and displayed " << pictures
                          << " images in ten seconds\n";
            } else if (scenario == "lifecycle") {
                renderer.pause();
                if (!renderer.isPaused()) throw std::runtime_error("Pause was not applied");
                editLight(renderer, *light, 0.05f);
                renderer.endUpdate();
                if (!renderer.isUpdateActive()) throw std::runtime_error("Pause lost a pending edit");
                renderer.resume();
                waitForFilm(renderer, film, middle, false);
                const auto previous = workerPid();
                const auto started = Clock::now();
                renderer.restartRenderer();
                if (Clock::now() - started > 200ms) throw std::runtime_error("Restart blocked the owner thread");
                waitForReplacement(renderer, previous, 25s);
                editLight(renderer, *light, 0.05f);
            } else if (scenario == "recovery") {
                testRecovery(renderer, film, *light, middle, bright);
            } else if (scenario == "gaveup") {
                // Kill every replacement before it can show a picture.
                pid_t last = 0;
                int killed = 0;
                const auto deadline = Clock::now() + 60s;
                while (!renderer.hasFailed()) {
                    if (Clock::now() > deadline) throw std::runtime_error("Recovery never gave up");
                    const auto pid = workerPid();
                    if (pid && pid != last && kill(pid, SIGKILL) == 0) {
                        last = pid;
                        ++killed;
                    }
                    if (renderer.isUpdateActive()) renderer.endUpdate();
                    std::this_thread::sleep_for(1ms);
                }
                renderer.endUpdate(); // reports the failure
                if (!renderer.isFrameComplete()) throw std::runtime_error("A failed viewport must be idle");
                std::this_thread::sleep_for(1s);
                if (workerPid()) throw std::runtime_error("A worker was started after giving up");
                std::cout << "Gave up after " << killed << " workers: " << renderer.getStatusString() << '\n';
                editLight(renderer, *light, 0.05f);
                std::cout << "New worker after an edit: " << waitForReplacement(renderer, last, 25s) << '\n';
            } else if (scenario == "hang") {
                const auto stalled = workerPid();
                if (!stalled || kill(stalled, SIGSTOP) != 0) {
                    throw std::runtime_error("Could not stall the owned renderer");
                }
                try {
                    editLight(renderer, *light, 0.05f);
                    waitForReplacement(renderer, stalled, 90s);
                } catch (...) {
                    kill(stalled, SIGCONT);
                    throw;
                }
            } else {
                throw std::runtime_error("Unknown scenario");
            }

            const auto finalMean = waitForFilm(renderer, film, darkLimit, false);
            std::cout << "Final beauty mean: " << finalMean << "\n";
            renderer.deallocate(film.output, film.pixels);
            closing = workerPid();
        }
        expectGone(closing);
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
