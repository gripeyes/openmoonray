"""Generate scratch walkbase.cc or walkprof.cc from the openmoonray root."""

import argparse
from pathlib import Path
import re
import subprocess
import sys


SCRATCH = Path(__file__).resolve().parent
INTEGRATOR = Path("lib/rendering/pbr/integrator/PathIntegratorSubsurface.cc")
FORK = Path("moonray/moonray") / INTEGRATOR
OLD = SCRATCH / "src" / INTEGRATOR
PROFILE = Path("fork-notes/batch-31/profile_walk.py")
FUNCTION = "scene_rdl2::math::Color\nPathIntegrator::computeRadiancePathTraceSubsurface"

EXTRA_HEADERS = """\
#include "WalkMedium.h"
#include "WalkExit.h"
#include <moonray/rendering/pbr/core/VolumePhase.h>
#include <moonray/rendering/shading/WalkInterior.h>
#include <scene_rdl2/scene/rdl2/SceneContext.h>
#include <scene_rdl2/scene/rdl2/SceneVariables.h>
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <optional>
#include <stdexcept>

namespace {
struct WalkInputs
{
    int mode = 0;
    scene_rdl2::math::Color color{0.f};
    float distanceMm = 0.f;
    float anisotropy = 0.f;
    bool interior = false;
};

const WalkInputs& walkInputs()
{
    static const WalkInputs inputs = [] {
        WalkInputs result;
        const char* mode = std::getenv("WALK_MODE");
        if (!mode || std::strcmp(mode, "0") == 0) return result;
        if (std::strcmp(mode, "1") == 0) {
            result.mode = 1;
        } else if (std::strcmp(mode, "2") == 0) {
            result.mode = 2;
        } else {
            throw std::runtime_error("Expected WALK_MODE 0, 1 or 2");
        }
        const char* color = std::getenv("WALK_COLOR");
        const char* distance = std::getenv("WALK_MM");
        const char* anisotropy = std::getenv("WALK_G");
        char extra;
        if (!color || std::sscanf(color, "%f,%f,%f%c", &result.color.r, &result.color.g,
                                   &result.color.b, &extra) != 3 ||
            !distance || std::sscanf(distance, "%f%c", &result.distanceMm, &extra) != 1 ||
            !anisotropy || std::sscanf(anisotropy, "%f%c", &result.anisotropy, &extra) != 1) {
            throw std::runtime_error("Expected WALK_COLOR, WALK_MM and WALK_G from the case manifest");
        }
        const char* interior = std::getenv("WALK_INTERIOR");
        result.interior = interior && std::strcmp(interior, "1") == 0;
        return result;
    }();
    return inputs;
}
} // namespace
"""

INTERIOR = """\
    shading::WalkInterior scratchInterior;
    const shading::WalkInterior* interior = nullptr;
    if (controlled && inputs.interior) {
        const auto* context = scene->getRdlSceneContext();
        const auto* material = context->getSceneObject("walk");
        if (material == isect.getMaterial()) {
            scratchInterior.mMaterial = material->asA<scene_rdl2::rdl2::Material>();
            scratchInterior.mColorMap = context->getSceneObject("pigment")->asA<scene_rdl2::rdl2::Map>();
            scratchInterior.mDensityMap = context->getSceneObject("density")->asA<scene_rdl2::rdl2::Map>();
            if (!scratchInterior.mMaterial || !scratchInterior.mColorMap || !scratchInterior.mDensityMap) {
                throw std::runtime_error("Expected the walk material and its pigment and density maps");
            }
            interior = &scratchInterior;
        }
    }"""


def replace(text, old, new, count=1):
    if (actual := text.count(old)) != count:
        raise ValueError(f"Expected {count} occurrences of {old!r}, found {actual}")
    return text.replace(old, new)


def remove_hooks(body):
    hooks = (
        (r"^ +if \(geom::hasAutobump\(sssRay\)\) \{\n.*?^ {20}\}\n", re.MULTILINE | re.DOTALL),
        (r"^ +geom::applyAutobump\(isectOut,[^;]*;\n", re.MULTILINE),
        (r"^ +lobeLocal\.setLabel\(volumeSubsurface\.getLabel\(\)\);[^\n]*\n", re.MULTILINE),
    )
    for pattern, flags in hooks:
        body, removed = re.subn(pattern, "", body, flags=flags)
        if removed != 2:
            raise ValueError(f"Expected two matches for {pattern!r}, found {removed}")
    return body


def generate(mode):
    old = OLD.read_text()
    current = FORK.read_text()
    old_prefix = old[:old.index(FUNCTION)]
    current_prefix = current[:current.index(FUNCTION)]
    profile_prefix = ""
    if mode == "walkprof":
        profiled = subprocess.check_output([sys.executable, PROFILE], text=True)
        profile_prefix, body = profiled.split(current_prefix, 1)
    else:
        body = current[len(current_prefix):]

    include_anchor = "#include <scene_rdl2/scene/rdl2/VisibilityFlags.h>\n"
    old_prefix = replace(old_prefix, include_anchor, include_anchor + "\n" + EXTRA_HEADERS)
    body = remove_hooks(body)
    body = replace(body, "    const int mode = volumeSubsurface.getWalkMode();",
                   "    const auto& inputs = walkInputs();\n    const int mode = inputs.mode;")
    body = replace(body, "volumeSubsurface.getScatteringColor()", "inputs.color", count=2)
    body = replace(body, "volumeSubsurface.getScatteringRadius()[c]", "inputs.distanceMm")
    body = replace(body, "volumeSubsurface.getAnisotropy()", "inputs.anisotropy")
    body = replace(body, "    const shading::WalkInterior* interior = controlled ? "
                   "volumeSubsurface.getWalkInterior() : nullptr;", INTERIOR)
    body = replace(body, "    std::optional<DielectricFresnel> boundary;",
                   "    constexpr float exitIor = 1.f, exitRoughness = 0.f;\n"
                   "    std::optional<DielectricFresnel> boundary;")
    body = replace(body, "volumeSubsurface.getExitIor()", "exitIor", count=2)
    body = replace(body, "volumeSubsurface.getExitRoughness()", "exitRoughness", count=2)
    return profile_prefix + old_prefix + body


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("walkbase", "walkprof"))
    mode = parser.parse_args().mode
    (SCRATCH / f"{mode}.cc").write_text(generate(mode))


if __name__ == "__main__":
    main()
