"""From repo root, pipe stdout to a scratch PathIntegratorSubsurface.cc."""
from pathlib import Path

src = Path("moonray/moonray/lib/rendering/pbr/integrator/PathIntegratorSubsurface.cc").read_text()
start = src.index("// Start using Dwivedi Sampling")
hit = src.index("if (intersectSubsurfaceExit(", start)
end = src.index(")) {", hit)
print(r"""
#include <chrono>
#include <cstdio>
namespace {
using WalkClock = std::chrono::steady_clock;
struct WalkProfile {
    unsigned long long steps{}, exits{}, nulls{}, setup{}, trace{}, finish{};
    ~WalkProfile() {
        std::fprintf(stderr, "walk steps exits nulls setup_ns trace_ns finish_ns %llu %llu %llu %llu %llu %llu\n",
                     steps, exits, nulls, setup, trace, finish);
    }
};
struct WalkStep {
    WalkProfile& p;
    WalkClock::time_point last = WalkClock::now();
    void mark(unsigned long long& counter) {
        auto now = WalkClock::now();
        counter += std::chrono::duration_cast<std::chrono::nanoseconds>(now - last).count();
        last = now;
    }
    ~WalkStep() { mark(p.finish); }
};
}
""")
print(src[:start], """
            static thread_local WalkProfile profile;
            ++profile.steps;
            WalkStep step{profile};
""", src[start:hit], """
            step.mark(profile.setup);
            const bool hitShell = """, src[hit+4:end+1], """;
            step.mark(profile.trace);
            if (hitShell) {
                ++profile.exits;
""", src[end+4:].replace("if (uCollision >= interior->density(shadingTls, state)) {",
                         "if (uCollision >= interior->density(shadingTls, state)) { ++profile.nulls;"))
