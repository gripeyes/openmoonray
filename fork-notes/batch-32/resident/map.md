# Camera to film in a standalone bench

| MoonRay in lib/rendering | Bench in path.h |
|---|---|
| pbr/camera/PerspectiveCamera.cc createSimpleRay | cameraRay, fixed pinhole |
| pbr/integrator/PathIntegrator.cc intersectRay and intersectVisibleLight calls | traceGeometry, traceRay, analytic ellipsoids and planes |
| pbr/light/RectLight.cc sample, intersect and eval | sampleDirect, addEmitter |
| pbr/integrator/PathIntegratorUtil.cc drawBsdfSamples and drawLightSamples, pbr/core/Util.h powerHeuristic | bounce and powerWeight |
| shading/bsdf/Eon.h eonEval, eonPdf, eonSample | eonValue, eonDensity, sampleEon |
| shading/bsdf/cook_torrance/BsdfCookTorrance.cc GGXCookTorranceBsdfLobe and shading/bsdf/under/BsdfUnderClearcoat.cc | evaluateBsdf, sampleBsdf, uncompensated GGX and first transmission only |
| rndr/Film.cc addSamplesToRenderBuffer and addSamplesToAovBuffer | film.h addSample, RGB, first hit albedo and normal, Welford variance |

No renderer hook or shared state with Houdini. All transport stays on the GPU until film readback. The wave variant queues active pixel IDs between bounces, dispatches from GPU counts and fuses hit, shading, shadow, continuation and termination per bounce. No material sort or separate shadow queue. At most 256² paths, one sample per pixel at a time. Metal serial encoders order queue writes. Camera and material edits start a new job at sample zero. Finite six-surface integral with the final light connection included on both strategies. No external renderer code.

From scratch run bash build.sh and sh lobes.sh, then ./lobes. Run python3 run.py for smoke, check, edge and time separately, in that order. Each table resumes after completed rows. Use a fresh scratch directory for changed sources. Run python3 report.py check time, python3 edges.py and python3 compare.py. Images are linear float films, previews use a simple power of 1/2.2. The CPU uses four workers with interleaved rows. A warmup precedes five rotated triplets per scene. Wait includes GPU execution. Copy is one shared film memcpy. Timing excludes disk I/O. Compare median wall time times RGB sample variance at fixed spp, assuming inverse-spp variance. The independent BSDF-only control uses different seeds and twice the samples. No production parity inference.
