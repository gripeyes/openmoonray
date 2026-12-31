# How to test, again and by anyone

Everything here is in `tools/native`. It writes to `~/coding/moonray-dev/native-test` (`WORK`) and tests the staged
MoonRay in `~/coding/moonray-build/install` (`INST`). Both can be set to something else. Needs `oiiotool`.

Rules: **one render or build at a time**, at most 4 threads, at least 2 GB of disk free, nothing while the owner works in
Houdini or SpektraSynthetic builds. The scripts refuse when another job runs. Do not test after every small step: write
the whole topic, then run what it touches once.

All commands start in `fork-notes/tools/native`. Each was run once on 29 December 2026, except
those under a line that says **not run yet**.

## 1. Prepare, half a minute

```bash
source env.sh && python3 scenes.py "$WORK/scenes" && bash live/build.sh
```

## 2. Same picture as the CPU

```bash
bash compare.sh vectorized metal gloss metal glass2 coat skin ly1
```

Prints noise and the difference in average color. Good is below 0.3 percent, and `blocks.py vectorized metal gloss`
shows no patch that repeats at more samples. Above that, raise `pixel_samples` in the scene before you look for a
fault: 8 x 8 samples of a small bright light can be 0.5 percent off by chance.

| Scenes | What is in them |
| --- | --- |
| `diffuse gloss metal usd porous brushed optics` | base lobes, measured metal, film |
| `glass glass2 glassk glasse translucent u-opacity presence presence2` | light passing through |
| `coat fuzz skin skin2 ref-w one0 one1 one2 nb1 nb2 nb3` | layers of the old kind, skin, white furnaces |
| `ly1 ly2 ly3 lyF` | physical layers, `lyF` is a white furnace |
| `l-* s-*` | light types, spread, shaping, spots |
| `f-*` | light filters, `f-combine-*` the five modes |
| `i-one i-two flags` | instances in one and two levels, visibility and light linking |
| `i-default i-nested i-offset` | reference attributes on, one and two levels and a nonzero inner offset |
| `map-constants map-constants-ref map-image map-blend` | folded constants, image control and nested blends |
| `map-blend-fallback map-blend-deep` | native bound thresholds and deep blends |
| `register-chain register-depth register-pressure register-subtract` | native temporary reuse and operand order |
| `register-limit` | must fail native execution for excessive depth |

A line "cannot draw this scene exactly" means the picture is GPU + CPU and proves nothing about native Metal.

```bash
bash lpe.sh glass2 coat
```

The same for ten light path layers. For adaptive sampling:

```bash
FRESH=1 ARGS="-scene_var sampling_mode 2 -scene_var max_adaptive_samples 144" bash compare.sh vectorized metal coat
```

```bash
bash cryptomatte.sh
```

Coverage of every object on CPU and GPU through husk, and a deep file. Ids have to be the same, coverage within 0.1 percent.

## 3. Old scenes unchanged on the CPU

```bash
bash same.sh /Applications/MoonRay/installs/openmoonray diffuse porous ly1
```

Compares the installed and the staged MoonRay. Scalar must say PASS. Vectorized differs from itself by up to 0.03.

## 4. Edits while it renders, without a window

```bash
bash live/run.sh direct metal basic,look
```

`direct` or `arras`, then the mode, then the tests. Must end with ALL PASS.

| Test | Checks |
| --- | --- |
| `basic pause size denoise aov` | light edits, pause, resize, denoise, layers |
| `geo look moved` | geometry, UDIM, texture, displacement, material color, assignment, deletion, moved objects against a fresh view |
| `two cycle mode switch` | two viewports, eight times open and close with memory, modes, both renderers. `aov mode switch` only with `direct` |
| `feature` | clearcoat, fuzz and glass switched on while it renders, so new GPU programs are needed |
| `drag` | pictures per second and the longest call |

"Cannot find material" lines in `look` are expected, the test deletes one. Before a merge that touches Hydra or the
engine run all of them for direct metal, direct vectorized and arras vectorized.

Empty programs, as after an update: move `~/Library/Caches/MoonRay` away, run `feature`, look for a frozen host call.

## 5. Speed and memory

```bash
bash picture.sh scene.rdlb metal name -scene_var sampling_mode 0 -scene_var pixel_samples 4
```

```bash
MOVE=1 bash live/sculpture.sh direct metal
```

Ten minutes of edits, watch the memory, **not run yet**:

```bash
SOAK=600 LIM=700 bash live/sculpture.sh direct metal
```

The sculpture is private and not in the repository. Export the Houdini scene to `$WORK/veiled.usdc`, and set
`HDMOONRAY_RDLA_OUTPUT` during one render to get a file for `picture.sh`. Any scene works for `picture.sh`.

Speed counts only at equal quality. Make a long reference, `-scene_var pixel_samples 14`, then:

```bash
python3 equal_quality.py ref.exr name-vectorized name-metal
```

Batch 49 requires `.exr`, `.log` and `.provenance.json` for every input, including the reference.
Use `picture.sh` for all of them. Set `NATIVE_INPUTS` to a newline-separated list of the assets for binary
scenes, procedural paths or indirect dependencies. `compare.sh` validates the current request before reusing A.
Analysis compares recorded input identities, current image/log hashes and MoonRay Total time. It does not
rediscover undeclared dependencies. Only use `--allow-different-runtime` for deliberate comparisons of builds.
`python3 test_equal_quality.py` runs the mocked regression tests. Noise goes down with the square root of time, so speed = time x noise².
Compare total time with total time. Memory is the peak footprint that `picture.sh` prints.

## 6. In a visible Houdini window

**Partially exercised with batch 49.** Only with the owner's yes, when nobody uses the Mac: the test needs its window in
front and takes pictures of it. Source: `fork-notes/batch-36/window-test`. A run ends its own Houdini only.

By hand, with the staged build and preferences of its own. The installed MoonRay stays untouched.
**Not run yet**:

```bash
source env.sh && use_houdini metal && "$HOUDINI_INSTALL_DIR/Houdini FX 22.0.508.app/Contents/MacOS/houdinifx" -foreground
```

Save under another name first. Do the list with Moonray (Direct) in GPU (Metal) and vectorized, then with Moonray.

| Step | Good |
| --- | --- |
| Open the scene, choose the renderer | first picture in a few seconds, once up to 20 s after an update, Houdini reacts |
| Drag light, camera, a color | picture follows, no freeze |
| Edit points, displacement, subdivision | old picture stays, new one comes, no freeze |
| Undo and redo each of them five times | same picture as before |
| Change and rebind a texture, delete a material, undo | right at once |
| Two viewports with two cameras, close one | both finish, no restart loop |
| Switch renderer and mode, pause, resume, restart, resize | no black or stale picture |
| Denoise on a finished picture, on and off | changes at once |
| Barn door, rod and decay handles | handle and picture agree |
| Every tab of DwaBase, layers, MoonRay node, light filters | no dead or red control, texture builder graphs load |
| One hour of normal work | memory stops growing after some minutes |
| Delete the MoonRay view, quit Houdini | quits, no process left |

Write down the build, the mode and each failure in `fork-notes/batch-NN/README.md`, also when all is good.

## 7. Files for production

From the MoonRay node, to disk: beauty with layers, Cryptomatte, deep. Then in Nuke, the Cryptomatte node picks an
object by name, DeepRead shows depth, layers add up to the beauty, colors match the linear EXR without a second view
transform. The batch 49 terminal test reads layers, flattens CPU deep and picks /b0 by name. GUI colour and reconstruction checks remain.


## Batch 49 additions

Run one command at a time from the native tools directory with the environment above.

```bash
S="$WORK/instances.usda" bash live/run.sh direct vectorized instances
S="$WORK/instances.usda" bash live/run.sh direct metal instances
bash auxiliary.sh
bash guides.sh
bash cryptomatte.sh
```

`instances` checks picking, blend edit/reset, deletion against a fresh view and restoration. Use `geo`
with the original scene because its deletion check assumes an empty right quarter. Mixed stress tests
can pass interaction checks yet fail native parity. Inspect fallback lines and the final exit code.
A uniform auxiliary-only product must be zero and finite. `guides.sh` checks the OIDN input signatures and
alpha. Run `batch-49/read_outputs.py` under Nuke terminal mode in the product directory.

On an idle Mac only, `bash live/window.sh /path/to/exported.usdc metal` reuses the batch 36 edits on a
private copy. Inspect every capture for occlusion and confirm the native log marker. A successful process
exit or an environment mode setting alone does not qualify the viewport.

## Batch 50 native checks

Generate fixtures with scenes.py, then run in an isolated batch directory with WORK and NATIVE_TOOLS set as above.

```bash
bash "$NATIVE_TOOLS/material_outputs.sh" attributes translucent coat map-graph-texture
MODE=metal bash "$NATIVE_TOOLS/guides.sh"
ARGS='-scene_var pixel_samples 4' bash "$NATIVE_TOOLS/compare.sh" vectorized metal lyNormals f-combine-nested film-dielectrics film-metals normal-variance-texture
python3 "$NATIVE_TOOLS/test_sobol.py"
```

Check constant covariance without an input normal against scalar. Use variance-bound to compare with ISPC. Require identical native images for film-folded versus film-reference, film-zero versus film-off and normal-variance-zero versus its reference. The mixed variance and unsupported OpMap fixtures must fail native provenance. See the [batch report](batch-50/README.md) for tolerances and failures.

## Batch 51 additions

After generating fixtures, use material_outputs.sh with specular-guides, camera-pan, camera-turn, motion-mesh, motion-instance or motion-both. The script checks exact channel names, finite values and maximum absolute channel mean difference at 0.002. These are aggregate tests. Use compare.sh vectorized metal with the scene names in [results.tsv](batch-51/results.tsv), removing the historical -fixed, -new or -tilt suffix. Set ARGS to -scene_var pixel_samples followed by the table value. Preserve provenance for each render. Photometric fixtures require the IES file. The residual tool reports absolute values for channels whose CPU mean is zero.

Run python3 glass_pdf.py for the independent transmission PDF quadrature. Compare peak and residual as well as mean on brushed-furnace.

For wide-base compare scalar, vectorized and Metal. The -new rows include the corrected no-texture ISPC branch. The shared DWA library must be staged alongside the material DSOs. Batch 51 scratch preserves some generated scene inputs as lossless .rdla.gz copies. Restore those inputs in scratch before running provenance checks.

Run python3 fork-notes/tools/native/subsurface_numeric.py for 20 probability checks and continuous normalized and dipole integrals before footprint clamping. The analytic checks passed within 1e-8. Use the paired scenes for GPU behavior.

Use fork-notes/tools/native/visibility.sh with moving-active-rect, moving-rod, moving-sun-matte and map-image. Inspect both key.vis and total.vis. The moving-active fixtures set the per-light mb switch. The moving fixtures without it exercise the static control. The lpe.sh output includes pre and preDiffuse alongside beauty.

Batch 51 camera fixtures use proj-* in scenes.py. Run material_outputs.sh proj-track proj-eye proj-ortho-move to compare motion channels separately. Include corners.tx in aperture provenance.

The spectral-* scenes use pixel_samples 8, the cookie-* scenes use 5. Check native completion and texture provenance. Inspect spectral residuals separately from channel means.

For substrate-conductor use SECONDS_EACH=360 and pixel_samples 4. Use 6 for substrate-variance and substrate-dielectric, 8 for control51-bare and control51-filtered. Compare the 80×90 crop starting at (240,25) on the variance fixture.

Run interface51-*, wrapper51-* and adjust51-* with pixel_samples 4. The historical wrapper51-presence-reject filename predates support for fractional coverage. Use the trace51 coverage cases for the current positive test. The adjustments use a mesh with fields, a mesh missing those fields and the unwrapped base.

For analytic motion use material_outputs.sh with motion-points51-small motion-points51 motion-analytic51 motion-swept51. Check native completion even when the image exists. An XPU retry can produce a valid file.

Run material_outputs.sh derivatives51-perspective derivatives51-ortho derivatives51-skew for polygon wire and UV derivatives. The skewed case requires nonzero dTdx. Compare channel means and inspect edges separately.

Use pixel_samples 4 for fields51-* and stillpaint51-*. Check both moving cards against one another and the CPU. Constant and repeated velocity keys should produce identical pixels. For stillpaint51-early, compare the 23 × 22 left card crop at (48,13). Red should exceed blue. At zero bias both cards should average purple with no black patches.

Use pixel_samples 4 for brushsheet51 caustic cases and 12 for the -direct and -metal cases. Compare scalar, vectorized and Metal for thin and matched-index inputs. The direct cases turn off caustics to isolate surface transport. Keep the high-variance caustic results separate.

Some retained references, logs, provenance and scenes are stored in lossless tar.xz archives. Restore only the required members in scratch and verify the original digests before comparison.

## Batch 52

Run the existing scenes.py generator in scratch. Native comparisons are listed in [the results](batch-52/results.tsv). Use the stated pixel_samples per axis with compare.sh vectorized metal. The duplicate motion regression called mesh52-moving uses a copy of mesh52-motion at pixel_samples 4. The two glitter52 fixtures ending in reject and blend52-incompatible must fail a strict Metal request. Check the fallback reason as well as the process result. For outputs use material_outputs.sh material-labels material-lobe-label lobe-properties specular-guides. The lobe-label case requires an explicit refusal. Adjacent quoted selectors have no intervening space.

For the private sculpture test, set WORK to batch scratch and pass the staged prefix and the working Indie project explicitly. Reserve the visible Mac first. From tools/native run the following command with those shell variables set.

```bash
bash live/visible/run.sh direct metal "$INST" "$PROJECT"
```

`live/visible/workflow.sh MODE PREFIX SHOWCASE.hip [PREFERENCES]` plays an artist session in a visible window: looks, fog, handles, every light filter, texture conversion, Render to Disk, save and quit with Direct open. MODE is set on the MoonRay node. The scene comes from `scripts/build_moonray_showcase.py` of the texture builder. Set ATB to that repository and OCIO to a config. Keep Houdini uncovered: macOS stops drawing a covered window, and the test then says that it was not judged. The mouse is not simulated. `hython live/visible/fog_handles_test.py` checks the fog handles without a window. With a preferences folder as the last argument the artist's own packages are loaded from a copy.

Before a run set HOUDINI_TEMP_DIR to a scratch folder, so that a crash log is kept. Houdini's log of the Batch 52 crash was lost from /tmp. Quit Houdini from a script only with hou.ui.postEventCallback, never from a Qt timer. The [crash report](batch-52/quit-crash/README.md) explains why and has a short quit test without MoonRay.

The launcher makes a copy of the HIP, links the read-only asset inputs, generates a tiled checker and isolates preferences. The driver requires the authored stage and named terminals. It does not save edits. Keep the viewport exposed. VIS52_SMOKE=1 selects a shorter material, undo, pause and switching sequence. Use direct or arras and vectorized, xpu or metal. Count native pass markers separately from full-frame completions. A complete IPR pass confirms GPU work even if editing interrupts the frame. The portable launcher additionally requires a finished native frame before reporting full success. The original qualification used a scratch launcher and tracked IPR passes separately.

Run live/visible/ui_table.py on the resulting run directories for a compact summary. Compare the pictures manually. Noise after a restart can exceed the numeric change threshold. The visible checks are distinct from the existing offscreen stress driver. Never equate parameter changes, shader compilation, IPR pass completion or an isolated headless comparison with full production approval.

Source tools/native/env.sh with WORK set to scratch, then run python3 fork-notes/batch-52/worker-test.py from the superproject. The script compiles the scheduler against Houdini oneTBB, sets a one-slot host limit and checks each launch failure position under a timeout. It exercises no renderer or viewport. Distinguish the low-contrast first visible material trial from the later diagnostic veil binding used to separate a true redraw from a grain change.


The offscreen stress driver now requires convergence for settled comparisons. Compile it with LIVE_TARGETS=stress using live/build.sh. STRESS_FINISH_MS sets the per-frame timeout, default 40000 ms. LIM limits the entire process in seconds. A timeout invalidates the corresponding comparison. For native regression runs keep the cumulative feature sequence separate because it adds transmission to a coated material, which the renderer deliberately rejects. An internal ALL PASS records edit behavior only. Always check the wrapper exit status and completion and fallback logs.

For the cold default shader case, run STRESS_FINISH_MS=120000 LIM=230 bash live/run.sh direct metal unbind from tools/native after building stress and generating the scene textures. The test removes the binding on the textured quad, compares it with a fresh view and restores it. Keep the 60 s cold failure in the record. A subsequent archive hit measures warm behavior only.
