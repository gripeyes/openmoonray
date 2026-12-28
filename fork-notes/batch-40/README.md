# Batch 40 Layer Walk and rendering checks

## Scope

Use a scratch USD overlay over the existing Veiled Face export. The overlay keeps its geometry, displacement, camera, lights and base-colour texture. It disables the normal-map input, metallic and coat on the test DwaBase and sets specular and diffuse roughness to zero so the pigment walk is eligible. Two covered layers have absorbing and scattering inputs, with unequal RGB scattering. The small test is a technical render, not a proposed look.

## Stock renderer profile

The installed Layer Walk render completed in a guarded Houdini 22 husk process at 64 × 48, one camera sample, vectorized, and wrote a four-channel EXR. The guard reported 21 s wall time including startup and shutdown. Sampling the owned execComp found the ISPC DwaBase shading entry calling the C++ `layer_walk::resolve` and `Walk::sample`. One render-tile branch contained 1,158 samples at the walk call out of 1,260 tile-render samples. Rough-interface `crossBoundary` was the largest single subroutine in that branch. Scope is this sculpt test with its deliberately eligible material.

## First speed trial

Moonshine `4a021b6` from `53f52c3` precomputes entering and exiting IOR ratios for the reachable layer pairs and defers normalization and weight work on rejected interface directions. The loaded scratch DSO produced bit-identical float32 values for 40 solver tables, 15,480 values in total. Five smooth white-furnace angles passed the analytical transmission check. The harness includes distinct and coincident indices, coverage changes, rough and smooth interfaces, absorbing and scattering layers, rough conductors and grazing views.

| Veiled Face vector, 96 × 72, one camera sample | Wall time | CPU user time |
| --- | ---: | ---: |
| Installed equation, first stock run | 18.45 s | 21.88 s |
| Installed equation, stock repeat | 14.33 s | 21.36 s |
| Scratch boundary candidate | 16.36 s | 21.62 s |

The scratch image was independently confirmed in the worker's loaded libraries. At matched settings, the two stock EXRs differ by 0.004485 RMS, and the candidate differs from the two stock EXRs by 0.004386 and 0.000939 RMS. Observed frame time is within the two stock runs' spread. These frame checks establish the size of ordinary renderer variation on this test. They do not measure a frame speedup.

## Exit-sector optimization

The boundary-only trial was also slower in the paired solver benchmark, 1.904 versus 1.851 ms/table median. It stays held. `e5d0a7a` on `perf/layer-walk-exact-exit-column` from `53f52c3` instead targets azimuth binning. The stock worker profile sampled `atan2` 87 times in the same 1,260-sample tile branch. The candidate uses comparisons inside a sector and retains `atan2` near sector edges. The boundary changes and stacked trial `112334d` remain on their own branches.

The numerical comparison examined 196,849 boundary and special directions and 200,000 random directions. The compiled stock and exit-only DSO produced bit-identical tables across the same 40 scenes and passed the analytical furnace check. Seven alternating warmed timings gave 1.854 ms/table stock and 1.733 ms/table candidate, a 6.5% solver reduction. The first guarded image comparison stopped when the shared build began. The retry finished with the scratch DSO confirmed in execComp. At 96 × 72 it took 18.40 s wall and 20.70 s user CPU, with 0.001078 RMS against the second stock EXR at the same sample settings. That difference is below the observed stock-to-stock variation. Wall time remains within the stock spread. The exact exit-sector change is merged, with the speed claim limited to the solver.

## Colour and glitter

The initial chart camera exposed only four center tiles. The translated RDL contained the intended `source_color_space` values and bindings. After fixing the framing, ImageMap and MaterialX Raw, Auto and named-space patches on both `.tx` and `.exr` matched their rendered constant controls at the reported precision in requested scalar, vector and XPU modes. The vector hex variant matched its controls within 0.001390. Controls in the one-sample chart differed from independent nominal OCIO values by up to 0.005470. At nine camera samples, all 16 patches passed the 0.003 absolute tolerance in each requested mode and in the vector hex variant. Scalar matched the nominal values at the reported six decimal places and the scalar, vector and XPU EXRs passed the stock image comparison. No colour engine change was needed for these fixtures. The numerical chart does not identify the cause of the one-sample film shift or prove Metal dispatch.

The guarded glitter atlas passed all six checks using the matched scratch delegate. Explicit `ref_P` and `rest` gave a mean blurred-crop difference of 0.015774. Explicit `ref_P` won when both were present, with a difference of 0.000001. Shifted positions and missing reference data produced distinct images. The one logged missing `ref_P` error belongs to the deliberate missing-reference control. Existing AttributeMap `rest` matched its explicit control within 0.000245. The rest-cache follow-up `73b41d2` is merged. It preserves geometry object layout, so the two changed translation units can be tested without replacing the production installation.

## Paper inventory and remaining work

No papers were downloaded in this batch. The local inventory found PDFs for Belcour 2018, Guo 2018, Jakob 2014, Weier and Belcour 2020, Donner and Jensen 2005, SpongeCake, Schüssler 2017, Dupuy 2018, Jarabo 2018 and Conty Estévez and Kulla 2018. The [paper ledger](../papers.tsv) also records online sources for EON, vMF diffuse, multiple-scattering sheen, controllable SSS and thin film. A filename inventory did not confirm local copies for every item, including Jakob 2010 and Papas 2014. Paper availability and production qualification are separate.

First finish old-scene, colour, glitter, camera and scalar/vector/XPU qualification, then close Solaris/Nuke output gaps in Cryptomatte, deep and LPEs. Advance reciprocal layering, buried reflections and anisotropic interfaces before expanding pigment and microflake layers, layered SSS and adaptive displacement. Painter masks have an initial rendered integration. Reusable Houdini weathering still needs qualification. Keep GPU material and lighting transport, HDRI-aware portals and guiding as measured follow-up work. [Programme](../PROGRAMME.md)

Helpers used were Luna low for inventory and test setup, Terra medium for the paper inventory, Sol medium for the shader, reference-position changes and fixtures, and Astra high for one independent review. Weekly usage was 33% at start and 36% at handoff. Free disk was 12 GiB. Guarded runs stopped when shared jobs started and were retried only in idle windows.
