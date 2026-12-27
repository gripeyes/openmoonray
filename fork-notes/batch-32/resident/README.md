# A resident light path on Apple M2

**Measured on the GPU in a separate test program.** Three harness scenes, no MoonRay or Houdini pictures. Terra inspected nine 80×80 previews. CPU, megakernel and queued images looked alike. Glossy bronze still has bright speckles on the floor and background, diffuse shows fine grain and the coated scene looks cleaner. These small images cannot settle edge quality on a real sculpture.

## Failures first

The [first version](rejected.tsv) failed paired agreement by 7–19 standard errors. An origin rounded inside an ellipsoid could hit the exit root again. The corrected convex opaque test accepts entering roots only and computes the chord from closest approach. This is specific to exterior cameras and opaque solids. No glass.

All three sculpture scenes passed within two paired standard errors over eight seeds. The separate white furnace returned 0.99998808 on the CPU and 0.99998810 on Metal on the sphere alone, with standard error 0.000323 each. Both agree with 1.00. The full white frame CPU/GPU difference is **6.81 paired standard errors**, though well below one float spacing at 1. This strict parity check remains open. No tolerance changed. Adaptive stopping agrees between backends but lacks a high-sample bias test. The on-device command times include scheduling within the GPU. Hardware occupancy, divergence and traffic counters were unavailable in this run.

## Equal noise

Keep developing the resident queue on M2. At 144² and 16 spp, rotating execution order over five measured triplets after warmup, it took 43–50% of four-worker CPU time. The CPU runs optimized shared C++ SIMD math. This does not measure a complete ISPC renderer or production geometry. SpektraSynthetic qualification and rendering were excluded by process checks before jobs. The app was open and idle. Utilization is device-wide and includes our own preceding command. No per-process GPU attribution.

| Scene | Paired SE apart | CPU ms | Mega ms | Queue ms, range | Queue GPU ms | Wait ms | Copy ms | CPU → queue ns/sample |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| EON | 1.93 | 64.68 | 33.96 | 27.67 (20.88–32.88) | 26.22 | 27.34 | 0.051 | 195 → 83 |
| GGX and EON | 0.44 | 62.37 | 51.46 | 29.36 (21.21–36.23) | 27.50 | 28.98 | 0.061 | 188 → 89 |
| Coat and base | 1.30 | 60.33 | 50.38 | 30.30 (26.74–34.87) | 28.70 | 29.93 | 0.060 | 182 → 91 |

Wait overlaps GPU time. Each ray stays resident through camera, hit, light and BSDF sampling with MIS, shadow, continuation and film. One shared film copy at completion. MIS and the independent BSDF-only control agreed within 1.06 SE. Across seeds, RGB noise agreed to within 0.001%. [Quality](quality.tsv), [time](speed.tsv), [equal-noise cost](equal.tsv), [edge cases](audit.tsv) and [code map](map.md).

Use the shared header for C++ and Metal. The generated ISPC evaluation subset passed all 98,313 lobe checks and ran at 26.84, 22.44 and 13.20 ns per evaluation versus 81.35, 65.72 and 43.48 ns in shared C++. [Lobe results](lobes.tsv). Generation avoids a second physics implementation but the translator is tied to this subset. MaterialX MSL generation could serve node graphs later. It does not supply these transport kernels.

Move EON, GGX and direct rectangle lights first, then textures and the remaining light samplers, then compensated layers, thin film, flakes and fabrics. Defer random walks, volumes and hair. Retain the whole CPU path for unsupported scenes. This test has one light, analytic primitives, six surface events and a first-pass coat without trapped light compensation. No production material, light, USD, Hydra or Houdini integration. No inference to other chips.

Sol wrote shared math, generation and host code. Astra checked transport and test assumptions. Weekly usage was unavailable. About 14 GiB free.

[Longer run](steady-summary.tsv). 790 queued frames at 192² and 64 spp over 172.3 seconds. A painterly build interrupted the 180-second target. Per-scene medians 110, 145 and 157 ms. Worst four-sample command 23.2 ms. Last twenty were 1–3% faster than the first twenty. The 112-byte path stays indexed by pixel with two 4-byte ID queues and 64-byte film. Hardware SIMD width 32, reported limit 448 threads per step group, actual group size 64. No host handoff between bounces. The [edit and extremum test](edge-check.tsv) reproduced the original camera and material state exactly in each mode. At 128 spp adaptive, 157 of 2,304 pixels flagged convergence and all sample counts matched. No interactive UI test.

The C++ [challenger](challenge.cc) exercised 288 black, white, grazing, smooth and rough combinations per model. Maximum reciprocity errors normalized by max(1, BRDF) were 0, 0.0000161 and 0.0000203. No negative or invalid evaluations.
