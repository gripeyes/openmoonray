# Batch 52 • native Metal

Started at superproject 255974a and renderer 2453710. The independent source review covered 2453710 through 6a905fd and the hosted-worker change. Subsequent visible-session work is identified separately. Batch 46 remains installed. No binary, artwork or local logs are stored here.

## Measured in a running renderer

[Paired comparisons](results.tsv) use the existing vectorized and strict Metal runners. Each row represents a pair on an incremental candidate, with identical scene hash and actual native completion. The sample setting is per axis. Compare normalized standard deviation and signed channel mean shifts together. A small global mean difference can conceal large local or indirect-light errors.

* Layer and Mix passed eleven tests including mapped nested parameters. Mean shifts were at most 0.12%. Rough glass remains noisy. Incompatible children stay on the reference path.
* Instanced autobump has ten pairs. The matte variants give a clearer comparison, with residuals around 4–5% and mean shifts within 0.06%. Glossy fireflies raised residuals as high as 75.67%. The mirror and relief comparisons retain the main highlight shapes but show isolated speckles. A relief on/off comparison changed the image on both backends.
* The four interface-normal tests cover a coat, a furnace, layers and a flat control. The coat residual was about 11%, including visible grain on the rightmost sphere. These comparisons do not establish conservation for every multilayer combination.
* Four Fabric pairs include mapped inputs. Comparing the mapped scene with a common 0.45 linear exposure multiplier shows two pale green highlights with more grain in the Metal image. The largest mean shift was 0.61%. See the sampling caveat below.
* Seven projected texture pairs cover transforms and hex tiling. Fine secondary filtering remains uncertain on the small subjects.
* [Close lights](studio.tsv) compare the previous area proposal with solid-angle sampling. See [methods](studio.md). At 4 spp the static rectangle residual dropped from 24.15% to 8.84%, the disk from 24.37% to 9.68%. Moving shapes also improved. At 100 spp the four new estimates were within 0.03% of reference channel means. Eight mesh pairs over seven setups include split, reversed, distant and moving emitters. Mean shifts stayed within 0.10%. A quad compared with an equivalent rectangle differed by 0.02% in brightness.

## Numerically tested

Run check.mm from the renderer's lib/rendering directory. Compile with clang++ -std=c++17 -fobjc-arc -framework Metal -framework Foundation and put the executable in scratch. The Metal kernel tests the actual shared close-light helpers with a small Light record. The final 40,960 draws produced zero invalid cases and worst relative PDF error 4.53e-7 or lower. The extraction boundary now stops before the new mesh helpers. Run tests/lib/rendering/pbr/test_spherical_lights.py for the CPU and ISPC math.

Run fabric-quadrature.py with NativeSurface.h, BsdfDwaFabric.cc and BsdfFabric.isph as its three arguments. [Six cases](quadrature.tsv) checked the proposal in a Python mirror and checked the source tables. Maximum accepted-mass or Cartesian first-moment disagreement was 0.00082. Reciprocity agreed to 1e-12 and directional furnace response ranged from 0.0196 to 0.9976. The most oblique case accepted only 6.65% of proposals.

For thread axis T the half-vector density is proportional to (1 − |T·H|)^n with full-sphere integral 4π/(n + 1). Folding doubles the density. Reflection divides it by 4|H·wo|. Rejected proposals stay in the denominator. The old CPU sample couples angle sign and azimuth and reports twice the normalized half-vector density. The legacy sampling code remains unchanged. Expect possible differences in indirect light even with the same BRDF.

## Source map and limits

The renderer changes are in lib/rendering. See rndr/native/NativeScene.cc for host lowering, NativeRenderer.mm for GPU timings and rt/gpu/metal/native for the Metal program. NativeSurface.h handles lobe and graph evaluation, NativeMapTriplanar.h handles projection, NativeLight.h handles both light sampling directions and Native.metal.h handles hit processing and output routing. The CPU parser selection lives in pbr/core/Aov.cc.

For the remaining gates see the [capability matrix](../CAPABILITIES.md). DWA glitter requires a seeded Worley gather with up to 1,500 candidates, reference position derivatives, four explicit tilted lobes and a stochastic payload with matched evaluation and PDF. The bounded surface record lacks that payload. The current native microflake implementation cannot replace it.

## Graph and output follow-up

Three seven-axis mask tests and five MaterialX tests covered range, remap, floating-point conditions and nine conversions including the clamped UV chain. The largest mean shifts were 0.05% or less. Two enabled glitter fixtures and a lobe-label fixture explicitly refused native execution. The glitter-off control rendered natively.

An invalid space between adjacent quoted labels originally caused both CPU and GPU to skip an output. After correcting that fixture the material and geometry label partition tests passed, including a zero unmatched mask and a nonzero unlabeled control. Maximum absolute differences between channel means were 0.000026 for labels, 0.000033 for lobe properties and 0.000343 for specular guides. Nuke 18 beta terminal read the Direct husk flat native Cryptomatte file and selected /b0 with left/right maxima 1 and 0. DeepRead and DeepToImage passed on CPU deep output only.

## Performance

[Elapsed times and GPU pass measurements](times.tsv) use the saved 640 × 640 Veiled Face benchmark, CPU pixel_samples 4 and Metal pixel_samples 8, compared to the same finite CPU pixel_samples 10 reference. These are 16, 64 and 100 samples per pixel. The cached CPU estimate used 32.62 s and 10.76% relative green residual. The existing equal_quality.py divides CPU elapsed time times squared error by the corresponding Metal product. Estimation assumes inverse sample variance and ignores error floors. No timing uses GPU-only time in the denominator.

The table labels identify incremental measurements. Solid is c272273, final is the earlier 6ca66fb checkpoint, film is 4e46a25 and state is 6a905fd. Cold denotes the first measured process with that version. Driver caches were preserved. The warm state run took 29.72 s including 28.06 s summed GPU command time and 365 ms of scene preparation. Program preparation fell from 1,950 ms to 2 ms. The command profile reported a SIMD width of 32 and a threadgroup limit of 384. State and earlier checkpoint images matched pixel for pixel. The warm estimate recovered from Batch 51's 1.26× to 1.42×. Reduced noise accounts for most of this gain. Run-to-run timing variation precludes attributing a speedup to the last specialization in isolation.

The benchmark includes Hydra depth and ID outputs. The tested state program keeps those outputs and omits lobe sampling for material AOVs. A second check of labels and specular guides still passed after this change. Moving disk and rigid mesh light regression pairs also passed. No sustained hardware occupancy, CPU speedup or denoiser speedup is inferred from this profile.

[masks.py](masks.py) compared two double-precision formulations over 10,000 grid and random RGB inputs at five tolerances, with no mismatches. This checks branching independently of the three native scene pairs.

## Visible Solaris

[Trial history](visible.tsv) includes failures. Capture times are relative to the UI driver. Baseline change is a mean absolute image difference. A pass in the edit column records the scripted stage and image checks. A progressive reset can exceed the image threshold on its own. A blocked check had no distinct starting image. Window exposure was required during capture, although the exposed window sometimes lost focus. This was the real Houdini Indie UI with isolated preferences and a copy of the working Veiled Face scene at frame 32. The authored stage resolved twelve two-tile UDIM inputs. No scene edits were saved.

Early trials encountered launcher, focus, viewport bounds and black preparation frames. The original map chain also encountered native rejection on MultiChannelToFloatMap and the vector2 to vector3 conversion. The two graph changes above handle those cases. A temporary PNG checker could not be decoded by the available image toolchain. The tiled texture test used a real TX checker.

Direct Metal at 4e46a25 recorded 119 native progressive passes and no fallback, returning normally after 74.68 s. Redo and geometry deletion were inconclusive. The focal length change moved the central boundary. The intensity filter darkened the sculpture, then brightened it to clipping, then restored it on deletion. Grain obscured the albedo, texture, displacement and marker differences. The short Arras Metal sequence recorded 39 GPU passes, with worker shutdown and normal exit. Neither session established a finished frame from the IPR marker alone. Short Arras vectorized and XPU sessions completed with worker shutdown. Sampled renderer stacks distinguished CPU ray bundles from XPU. The Arras worker remains the isolation boundary.

## Direct scheduling

The original four-thread vectorized trial took 68.623 s to switch away and exited on the watchdog. Three Direct XPU threads still stalled during pause. A process sample showed Houdini waiting for an imaging update while long-lived TBB render tasks consumed workers. Dedicated hosted render lanes reduced the switch call to 0.658 s on the first vectorized trial and 0.575 s on XPU. On the gated version the CPU switch took 1.043 s. These individual timings show recovery from a stall, not latency guarantees.

[worker-test.py](worker-test.py) extracts the actual scheduler and links Houdini oneTBB. With one available TBB slot, all 20 bounded cases passed across one to four requested lanes. Tests cover each launch failure position, zero jobs on partial launch, exact-once successful work, all joins and exceptions after the barrier. A rejected launch now cancels the pass after joining every parked worker. The original fallback design could deadlock under a restricted host. Failure injection was a standalone test, not a forced resource failure in Houdini.

## Release blockers and focused follow-up

A later visible Direct Metal trial on 4625c52 ended with signal 11 and exit 139. The stage carried the sculpture edit but the camera crop still showed grey folds. The exposure check failed during the pause reset, so subsequent delegate checks did not run successfully. The application crash report ends in Qt QCoreApplication::notifyInternal2 during Houdini event dispatch. There was no renderer frame in that stack. This does not identify a root cause or rule out the renderer. Later analysis found that quit had already been requested. See the [crash report](quit-crash/README.md). The revised test uses Houdini event callbacks, detaches the callback before cooking and defers quit. It also switches the visible cloth binding on the scratch layer. The first attempt with this driver could not see an exposed viewport and exited before activation.

The original offscreen Direct sequence exceeded its 200 s watchdog while an unbound material triggered shader preparation. A nine-second wait compared stale content against a fresh black frame. The revised driver requires converged comparisons. A focused run with 60 s per frame matched fresh views for all three transforms and the reset. Two views, both edits and closing the second passed. Three reopen cycles measured 541 MB at cycles one and two. The cumulative clearcoat, fuzz, translucency and glass test switched to XPU for coated transmission. The wrapper rejected the combined run even though the edit checks themselves passed. This is a fallback observation.

The visible tests do not qualify direct handle manipulation, the panel and preset workflow, an hours-long session, UI denoising or full interactive delivery of Cryptomatte, LPEs and deep output. The Nuke checks were terminal reads. No installation or promotion took place.

## Final staged checks

The 16 renderer merges end at 4625c52. The incremental staged sources matched every renderer file changed from 2453710. All 59 regenerated Batch 52 scene files matched the scratch inputs byte for byte. The results table includes a second sample setting for the moving mesh emitter under the alias mesh52-moving. These are incremental tests. They were not all repeated with the last scheduling change.

The stricter offscreen suite recorded 47 native frame completions on Direct, 41 passed checks and one failed unbinding timeout. No XPU fallback was observed. The first picture arrived at 2.779 s. Tested controls included 30 pause cycles, restart, reload, resize, camera, textures, material reassignment and deletion, 25 geometry edits, 20 rapid displacement edits and two independent views. The AOV checks read distinct values for depth, normal, primId, instanceId, elementId and cameraDepth. Memory rose from 379 MB at cycle one to 395 MB at cycle three. This is too short to establish a retention trend. Arras had 13 completed native frames, ten passes, no fallback and a first picture at 3.621 s. Its longest startup call took 2.468 s.

The Direct denoising grain statistic changed from 0.0502 to 0.0434 and returned to 0.0502 with brightness 0.3112. During a four-second light drag, median, 95th percentile and worst host call times were 0.3, 0.9 and 1.7 ms at 384 pixels wide, then 7.5, 17.6 and 36.9 ms at 1280. Framebuffer changes are not completed samples.

Unbinding selects the default USD preview material with displayColor and displayOpacity maps. The cold program took 72.337 s, exceeding the 60 s check. The new isolated unbind sequence verified a changed image, a fresh-view match and the restored binding in four finished native frames with five checks passed. The archive hit took 86 ms to prepare and 1.713 s for the complete edit. This preflight does not eliminate cold compilation for unseen combinations.

After exposing the Scene Viewer tab and moving the driver into Houdini's event loop, the full Direct session exited normally in 95.49 s with 127 Metal passes and no fallback. The green diagnostic veil, grey undo and green redo were visually distinct. Pause and resume, filter edits and switching away and back completed. Geometry deletion had no distinct starting image. The visible runner therefore returned failure. The earlier crash remains unresolved. See the [crash report](quit-crash/README.md).

The final Arras trial on 4625c52 took 137.15 s and recorded 100 native passes with no reported fallback. The red camera-relative marker appeared, moved across the veil, then disappeared. Undo and redo, pause and resume, switching delegates and worker shutdown passed. The sculpture restore check lacked a distinct image before restoration. The visible runner returned failure. In both final sessions the process exited normally but no full-frame completion marker was recorded. Earlier scratch launchers had no separate postflight field. No visible run establishes unattended production readiness.

Performance runs reused the earlier reference working directory. Auxiliary scene.exr files were also written in the earlier scratch directory and the system temporary directory. The reference images remained separate. Heavy work used the staged tree, a 2 GB free-space floor and a 500 MB scratch limit. A Swift build and Spektra activity resumed during some tests. Treat the interactive figures as observations under shared load.
