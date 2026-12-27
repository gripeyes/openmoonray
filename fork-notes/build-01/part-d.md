# Build 01 — D. Hydra and Solaris

[Light edit](part-d-light.jpg) · [Material edit](part-d-material.jpg) · [Instance edit](part-d-instance.jpg) · [Camera edit](part-d-camera.jpg) · [Hidden geometry](part-d-hidden.jpg)

**Failures.** The staged pre-fix build routed an explicit OIDN request to OptiX, then returned success from husk after reporting an unsupported denoiser. The source RenderVars asset also lacked the husk-specific driver name and format. The regenerated asset now writes both and was tested directly in Houdini for beauty, depth and a custom half-precision AOV. The DCC topic is `a0411b3`, pinned at `7ef7e6c`.

**Measured in Houdini.** Two isolated Solaris viewport fixtures selected the staged Moonray delegate by display name and verified its plugin path. The lit fixture showed changed display pixels after 0.326 s for light, 0.347 s for material and 0.354 s for a USD instance. The other fixture showed camera, geometry, hide, add, remove and frame changes in 0.330–0.381 s. The times are single observations from the parameter edit to a change in the viewport screenshot, with roughly 120 ms observation granularity plus capture overhead. They are neither renderer-internal times nor time to convergence. Light, material and instance timings from the underlit fixture missed the threshold and are retained in the [table](part-d-viewport.tsv) as failures to measure. The lit session exercised undo, pause, resume, restart and switching to Houdini VK and back. The initial preliminary GUI timing with Houdini VK was discarded.

**Husk and persistent engine.** Husk wrote finite beauty RGBA and depth subimages from a temporary USD fixture. Depth ranged from 0.889082 to 1.000001. Husk warned that it could not transform the one-channel depth AOV. A separate running husk process group accepted SIGTERM, exited 143 and left no survivors. A persistent offscreen Hydra engine converged after creation, a light edit, light removal, reset and render-setting changes. It reported no native stop support. USD shutter and motion samples were authored in the husk fixture. Image-level motion blur verification and the OIDN repair test remain to be done on the next stage.

**Open coverage.** Interactive texture, light filter, displacement and volume edits, viewport AOV rebinding, render-settings changes in the actual viewport, and repeated close/reopen or long-load tests.

## Staged fix verification

The denoiser topic `48577a0` is pinned at `b339181`. The updated Houdini package rendered with Denoising on and the legacy OIDN switch off. The prior OptiX error was absent. The render differed from Denoising off by a mean absolute 0.000876 linear RGB, and had no nonfinite values. This checks the selected backend in a running local Arras session. Reconnect under live denoising remains untested.

The staged RenderVars HDA authored actual husk metadata for beauty, depth and custom half precision. Husk rendered its beauty and depth products with no missing-driver-name error. The depth color-transform warning persists. Switching motion blur off on the animated sphere changed the image (mean absolute 0.001869 linear RGB); both modes rendered finite output.

Visual review confirmed the lit light and material edits. The instance capture changed pixels, but the added instance is not distinguishable in the captured crop. The undo capture has dark speckling during progressive rendering, absent in the cleaner renderer-restored capture. These observations leave visual instance correctness and convergence after undo open.
