# Batch 49 • Native instances, maps and production checks

29 December 2026. **Partial qualification.** The installed renderer remains batch 46. The incremental
candidate lives in the build tree. No installation switch, full dependency build or public push.

## Pictures and failures first

- Veiled Face retains the silhouette, folds and broad lighting. Bright flecks and grain remain in the lower
  folds on CPU at 16 spp and Metal at 49 spp. The bright left highlight clips in the display previews.
  This observation does not establish clipping in the linear EXR.
- A visible Houdini 22.0.508 window using an isolated copy of the sculpture chose Moonray (Direct).
  Gain and tint changed visibly. Several other captures showed content outside the intended viewport.
  Reassignment and pause/resume reported zero final difference. The process exited normally after
  45.5 s of scripted interaction. Its log lacks proof of Metal execution. Discard the timings and
  do not count this as a native viewport or UI pass.
- The initial Hydra PointInstancer run fell back on the picking ID even after the shadow-offset fix.
  An old deletion assertion also assumed an empty right quarter, now occupied by an instance.
  A dedicated test checks removal against a fresh view and checks the IDs after restoration.
- A mixed Direct run passed the interaction assertions but failed the native gate on AttributeMap and
  clearcoat on glass. The pre-fix denoised drag changed zero pictures in four seconds at 1280 × 720.
  The new preview path displayed 42 updates during the same interval. Short convergence budgets still
  expired. The 384 × 96 return to plain rendering completed in 1.238 s. The historical timeout remains
  unexplained. Neither this run nor the device cleanup repair establishes its cause.
- Installed versus staged CPU, two-by-two pixel samples. Scalar `i-default` and `gloss` matched exactly.
  Vectorized `i-default` peaked at 0.01575. Vectorized `gloss` exceeded 0.03 at 11 of 51,200 pixels
  (peak 0.06810, RMS 0.000702). Do not attribute this to normal variation without a controlled baseline.
- First build wrapper was modified while executing. Make finished and staging was completed explicitly.
  The first map kernel compile rejected a program-scope constexpr. An enum now sets the instruction count.
  The first auxiliary checker matched fatal-color setting names and expected a prefixed beauty layer.
  It now checks actual diagnostics and RGB. A first standalone OIDN test lacked the Houdini TBB rpath.
  The initial quality command lacked the reference extension. Analysis used the verified .exr and sidecars.
  A later live wrapper edit produced a shell diagnostic during the vectorized run. See final results below.

## Measured in a running renderer

| Test | Result |
| --- | --- |
| CPU vectorized versus native Metal, mean RGB shifts at 64 spp | default instance +0.57/+0.46/+0.31%, nested +0.17/+0.13/+0.09%, nested nonzero offset +0.16/+0.12/+0.08% |
| USD PointInstancer, Direct Hydra with no window | CPU and native Metal passed picking, beauty return, textured blend edit/reset, deletion vs fresh view and restoration. ID 1 covered 1,751 CPU and 1,750 GPU pixels, none in the wrong half |
| Cold initial PointInstancer scene | First visible buffer 7.744 s CPU and 11.962 s Metal, longest host calls 72 and 24 ms. Startup remains slow |
| Nested blend, constants, image control | RGB shifts +0.01/+0.03/+0.05%, +0.04/+0.04/+0.04%, +0.02/+0.02/+0.02%. Native constants matched their literal scene pixel for pixel |
| Excessive graph depth, bound thresholds | Both fell back. The harness rejected each and published no success manifest |
| Gloss LPEs | All-light mean +0.07%, diffuse +0.01%, glossy +0.54%, indirect +0.48%, individual lights +0.07% and −0.13% |
| Uniform auxiliary-only output | Before repair, beauty contained values up to 1.57e34. After repair, 20 alpha and 20 beauty Direct vectorized husk processes exited cleanly with finite zero samples. Uniform sampling has no odd film |
| Direct husk denoising with vectorized rendering | OIDN 2.5.1 reported HDR alone, HDR + albedo, HDR + albedo + normal. Each preserved plain alpha exactly. Guides require tagged RenderVars |
| Cryptomatte and deep | Four matching CPU/GPU IDs within 0.1% coverage. CPU deep product had 13 channels. Nuke 18 beta terminal read the native manifest, selected /b0 (left alpha 1, right 0), read CPU deep and flattened alpha. No GUI colour validation or proof of native deep |

## Code map and branch bases

| Repository | Topic and base | Source and merge |
| --- | --- | --- |
| moonray | feature/metal-instance-shadow from 749016b | 4a79e34, 4d40032 → 04b48b0. InstanceAttributes, MetalGPUAccelerator, NativeRenderer, NativeScene, NativeTypes and Native.metal |
| moonray | fix/clear-unavailable-odd-buffer from 749016b | 55e8e3e → e3bd6c7. RenderDriver::snapshotRenderBufferSub |
| moonray | feature/metal-blend-program from 749016b | 8ceb13d → ed78b24. NativeScene::mapSlot, addMapInstruction, native::MapInstruction, NativeSurface::evaluateMap, NativeRenderer buffers |
| mcrt_denoise | fix/oidn-partial-initialization from 398e612 | 9afead8 → 8b5f766. Corrective sign-off f2ac9cc covers both empty-email trailers without a source change. OIDNDenoiserImpl ownership and invalid dimensions |
| hdMoonray | feature/direct-oidn-guides from 0c576e6 | 9bb8ff4, 1841a73 → ae1a073. DirectEngine::withPicture frame identity, RndrRenderer::resolveDenoised and resolveBeauty |
| super-repository | mac-houdini22 from cde741e | Native tools, VFX 2026 dependency pins, notes and submodule pins |

The staged rendering sources combine all three moonray branches. The final merged files matched the compiled
source copies byte for byte. The standalone profile pin is source only. The staged denoiser uses the
verified binary SDK and the build-tree helper in [BUILD_AND_TEST](../BUILD_AND_TEST.md).

## Numerically tested

- 92 build contract tests passed. Eight fake-renderer tests passed across the original suite and the
  corrected nested-library cache test. Library inventory detects ordinary rebuilds using metadata.
  Binary-scene dependencies require explicit declaration. The manifests cannot detect undeclared assets.
- [denoise.cc](denoise.cc) rejected invalid width and exercised guided CPU and Metal filters at widths
  64, 32 and 96. Means were 0.449687–0.450156 against 0.45, with exact alpha. Both 2.5.1 device modules
  were loaded. No OIDN 3 or temporal inference was enabled.

## Unresolved work and limits of the evidence

- Native graphs use one st footprint and up to 16 postorder instructions, eight levels. Preserve the refusal
  for other nodes until there is coordinate and derivative propagation, typed primvars, UDIM and OCIO
  comparison through mixed graphs, and MaterialX node-specific tests. Both blend endpoints can be evaluated.
- Instance picking covers four declared float keys. Other constant primvars need typed overrides in
  the shader and AOV readers. Only the single-level Hydra IDs were read back. Two-level offsets were
  exercised separately. No moving-instance parity claim.
- Unchanged material limits remain in [HANDOVER §3](../HANDOVER.md). The GPU lacks the requested
  combinations of layer normals, dense particles, legacy and varying scattering, coat internal returns,
  complex thin films, DWA families, filters and lobe linking. No changes were made to BSDF sampling,
  PDFs, MIS or furnace behaviour. No new furnace, reciprocity or general energy-conservation proof.
- Curves, points, motion, VDB volumes and autobump still need native hit attributes and transport.
  Mesh/IES light sampling and the full set of production layers require separate implementations.
  Material AOVs including D.albedo refuse native execution. Deep and checkpoint/resume need native
  storage and routing. Temporal denoising needs a supported model, motion, history and reset semantics.
- The edited Direct process remains in Houdini. Arras remains the isolated alternative. Visible undo/redo,
  handles, renderer and camera switching, other panels, texture-builder workflows and multi-hour stability
  remain unqualified. Geometry preparation still lacks cancellation inside one expensive mesh. No Max-class
  hardware measurements, shader occupancy measurements or proof of residency improvements.

## Veiled Face • 640 × 640, four threads, M2

Measured in a running renderer. The original sculpture export and declared texture assets were read only.
Uniform sampling, no denoising. The reference was vectorized CPU at 100 spp, 211.194 s. All timings
are MoonRay Total time. Error is green-channel relative RMS against this finite reference with a floor
of 5% of its mean. It includes any bias. Single observations, no uncertainty estimate.

| Candidate | spp | Total s | Wall s | Error | Peak MiB | Estimated equal-noise ratio |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Vectorized baseline | 16 | 32.618 | 34.02 | 10.76% | 647 | 1.00 |
| Early Metal, before slot programs and ID overrides | 16 | 8.754 | 9.06 | 19.04% | 1154 | 1.19 |
| Early Metal | 36 | 15.378 | 15.65 | 12.94% | 1159 | 1.47 |
| Early Metal | 49 | 20.471 | 20.77 | 11.30% | 1156 | 1.45 |
| Merged Metal, first program creation | 49 | 25.490 | 25.78 | 11.30% | 1156 | 1.16 |
| Merged Metal, warm | 49 | 21.181 | 21.48 | 11.30% | 1156 | 1.40 |
| Merged Metal, warm | 64 | 26.558 | 26.86 | 10.03% | 1163 | 1.41 |

Equal-noise estimates divide CPU time × error² by candidate time × error². The final two measurements
bracket CPU noise. The faster warm 64 spp image actually measured lower error than the CPU baseline,
with a direct time ratio of 1.23. The 1.4× figure is an estimate. The CPU reference and baseline predate
the later edits. The explicit cross-build option was used for the last three rows.
Program creation took 1,678 ms on the first new 49 spp run and 6 ms warm. Exact early versus late GPU
identity failed at 49 spp. Peak difference 9.54e-7, RMS 2.19e-8. No pixel exceeded 1e-6.

## Live tests without a window

| Test on the staged candidate | Result |
| --- | --- |
| Direct vectorized | Interaction assertions passed including renderer switching, two views, camera, textures, material deletion, geometry, feature edits, reset, denoise and eight cycles. A shell diagnostic occurred during setup. The stress executable logged ALL PASS and exited 0 |
| Arras vectorized | Light, size, camera, pause, denoise and two views passed |
| Direct XPU | Light, size, camera and denoise passed |
| Direct scalar | Light, pause, size and camera passed |
| Direct Metal | Dedicated instance and denoise/resize/settings runs passed with native completion. The broader mixed run fell back as recorded above |

After the 1280-wide denoised drag, returning to the plain small image took 3.117 s Direct vectorized,
4.960 s Arras vectorized and 4.895 s Direct XPU. The large preview had 54, 32 and 52 updates respectively
in four seconds. The short in-drag convergence deadlines were missed in each. Treat this as responsiveness
evidence only. The invalid sampling menu value and temporarily missing material are deliberate negative tests.
