# Houdini 22 on Apple Silicon

**Source only** for the following build. The macOS profile and target names are from building/CMakePresets.json and building/recipes/moonray.cmake. All 92 build contract tests passed. No configure, full build or install was run here.

## Capacity and isolation

Use the 16 GB machine with painterly stopped, two jobs for dependencies and compilation, one outer job. A clean dependency build has no measured peak on this checkout. Budget 60 GiB free as a planning estimate including an 18 GiB reserve, on a larger APFS volume if necessary. At the observed 22 GiB free, postpone the clean build. Monitor memory pressure, use one job if needed and stop before crossing the reserve. The 200 MB scratch limit rules out running this procedure during a development batch.

## Future build in a fresh shell

Use an empty work root separate from /Applications/MoonRay/installs. The moonray target fetches dependencies, builds, installs into the profile prefix and runs unit tests. Run only on a future authorized build day.

```bash
set -e
cd /Applications/MoonRay/source/openmoonray-v2026.51.0
export HOUDINI_INSTALL_DIR=/Applications/Houdini/Houdini22.0.508
export MOONRAY_WORK_ROOT="$HOME/coding/moonray-h22-build-02"
export CMAKE_BUILD_PARALLEL_LEVEL=2
profile=macos-vfx2026-houdini22
build="$MOONRAY_WORK_ROOT/build/$profile"
prefix="$MOONRAY_WORK_ROOT/install/${profile}-moonray-release"
df -h "$HOME"
git status --short --branch
git submodule status --recursive
cmake -S building --preset "$profile" -B "$build" \
  -DMOONRAY_WORK_ROOT="$MOONRAY_WORK_ROOT" \
  -DHOUDINI_INSTALL_DIR="$HOUDINI_INSTALL_DIR" -DMOONRAY_JOBS=2
cmake --build "$build" --target moonray --parallel 1
bash building/scripts/smoke-test-houdini.sh "$prefix" "$MOONRAY_WORK_ROOT/renders/$profile" scalar vectorized auto
unset DYLD_LIBRARY_PATH DYLD_FALLBACK_LIBRARY_PATH
source "$prefix/scripts/macOS/setupHoudini.sh"
"$HOUDINI_INSTALL_DIR/Houdini FX 22.0.508.app/Contents/MacOS/houdini"
```

Check the plugin paths in Houdini before saving anything. The delegate, shader proxies and VOP definitions must all resolve to this prefix. Authored MaterialX spaces are merged. Keep the review builder out of the baseline launch.

## Checks in priority order

These are integrated checks still unproved. Use a separate prefix. Check the batch 10 pins in batch-10/commits.txt. Budget from the capacity section above, as only about 22 GiB was available for source review.

First compare all 15 DWA definitions against pre-batch scenes using matching old and new proxies. Capture evaluation, sampled directions, PDF and EXR output with additions off. Separate intended authored-space and vector fixes. Then test film on coat over random walk, sheen over flakes and textured masks in both modes. Record memory per shading point, path labels, error at equal wall time and edit latency. Replace an IES file in place, reload resources and check the next frame. Recreate a native delegate after the config warning.

1. Repeat the 40 RenderVar fixtures in /Applications/MoonRay/runtime-fixtures/moonray_rendervars with outputs redirected to scratch. Require valid channels, finite pixels, correct alpha and beauty aux, and zero exit on healthy frames. Repeat P and both auxiliary cases 20 times. Capture a symbolized stack on any abort. Stop a local worker mid-frame and verify a nonzero husk exit. Verify an intentional retry succeeds.
2. In IPR resize, rebind a buffer shared by two AOV clients, clear settings, disconnect and reconnect, pause and close during render 20 times. Check no orphaned worker, stale image or hung quit. Replace a light rig A/B/A and detach a nested prototype. Clear and restore a procedural class, including material and transform.
3. Render a fixed-seed baseline and compare linear EXRs with optional features off. Compare scalar and vector, a curved coated metal at 0, 45, 75 and 85 degrees, layered glass, black and white bases, and both scene scales. Measure frame time at equal error and edit-to-visible latency.
4. Check OCIO ramps, active config changes, Raw normal/roughness and baked TX in UV, hex and triplanar. Test camera, filters, light shape and handle against the actual beam in Solaris. Test separate Nuke products only after the Cryptomatte transport work in PROGRAMME.md.

## Rollback

Quit the test Houdini and close its terminal. Launch Houdini with the existing launcher from a fresh environment. Confirm the original plugin and package paths. No package edits, changes to the live builder or replacement of the original prefix are required.

## Credits to retain with distribution

- EON by Portsmouth, Kutz and Hill. Retain the MIT notice and source attribution.
- LTC sheen data by Zeltner, Burley and Chiang. Preserve Apache 2.0 notices.
- CIE 1931 observer and D65 data, International Commission on Illumination. Adapted weights are CC BY-SA 4.0. Preserve attribution, modification notes and the licence for adapted data in FilmData.md and TemperatureObserver.inc.
- Optical constants from M. N. Polyanskiy’s RefractiveIndex.INFO database, CC0 1.0. FilmData.md lists individual measurements.
- Retain the upstream Apache 2.0 file notices. See papers.tsv for method citations, links and licences. The scratch reference programs are separate from the install.

## The build that is used every day

The section above is the plan for a new, separate build. It was not used. All builds since 28 December go through
`~/coding/moonray-build` (`src` a copy of the repository, `obj`, `install` the staged result), with the libraries of
`/Applications/MoonRay/installs`. Every build needs the owner's yes. At least 2 GB must stay free, a build that touches
`scene_rdl2` needs more. Leave 6 GB for it.

```bash
bash fork-notes/tools/native/build.sh moonray/moonray/lib/rendering/all
```

It copies the sources, compiles with two jobs, waits for SpektraSynthetic, stops when the disk gets full and stages the
result. Without a target it builds all of ours. The Houdini nodes are generated files and are only copied.

| Changed | Targets |
| --- | --- |
| renderer, Metal | `moonray/moonray/lib/rendering/all` |
| a header in `shading/` or `pbr/` | that, and `moonray/moonshine/dso/material/all moonray/moonray/cmd/all moonray/moonray_arras/all moonray/hydra/hdMoonray/all` |
| Hydra, Solaris | `moonray/hydra/hdMoonray/all` |
| `moonray_dcc_plugins/scripts/build_moonray_*.py` | run the script in hython, then `build.sh` with the Hydra target |

Only check the GPU program, a few seconds, from `moonray/moonray/lib/rendering`:

```bash
xcrun -sdk macosx metal -std=metal3.1 -ffast-math rt/gpu/metal/MetalGPUPrograms.metal -o /tmp/t.metallib
```

`-DMOONRAY_USE_METAL=ON` and plain Makefiles are set in that build folder. Unit tests: `ctest -R '^hdmoonray_'` in
`obj/moonray/hydra/hdMoonray`, 7 of 7 pass. The `hats_` picture tests lack their files here and prove nothing.

## Switching the install

Only after the owner says yes to that switch, with Houdini closed. `tools/install/promote.sh` moves the old install to
`openmoonray-before-live-<date>`, puts the candidate in its place, renders with it and moves the old one back if that
fails. Copy the three files into an empty
folder on the same volume, `cp -cR` the staged install there as `candidate`, replace the staged path in its setup
scripts with the final one, add a small `normal-smoke.usda` of the owner's scene, then `VERIFY_MODES="vectorized xpu metal"
bash promote.sh`. The metal check has not been run yet.
Six such backups exist. Deleting any of them needs its own yes.

## Batch 49 staging

The VFX 2026 profile pins OIDN 2.5.1 and its separate ISPC 1.30.0. The dependency recipe was not rebuilt.
The Houdini SDK adapter still links 2.3.3 at compile time. For the incremental candidate use the
[official arm64 macOS archive](https://github.com/RenderKit/oidn/releases/tag/v2.5.1), SHA-256
`98e0aca8e7ab69e9f4f0191582a500fd8b0d9085d68662f18ab6469e934a6efd`. Set `OIDN_SDK` to its
extracted directory for `tools/native/build.sh`. The stage helper binds only libdenoiser to the exact
versioned library and keeps the core and device modules together. It preserves the host TBB. Subsequent
builds reuse that staged directory. Set the Houdini Libraries rpath on standalone test programs or the CPU
device may be unavailable. Verify both modules via `batch-49/denoise.cc` and check OIDN verbose output
in husk. Avoid installing this experimental binding into the host. The helper also syncs MaterialX and
mcrt_denoise and includes their build targets by default.
