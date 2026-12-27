# MoonRay batch 2 review

Twenty local topics merged, not built. The integration head is caa3b9f. See commits.txt for the repository, branch, tip, local merge and super-repo pin in that order. Each of the 20 pins matches its merge. All 68 new commits carry sign-offs. The 20 submodules and parent are clean on mac-houdini22.

| Point | Disposition | Evidence |
| --- | --- | --- |
| 0 Setup and history | Fixed | Source only. Setup files are ignored. The batch 1 feature had already landed. The new rules and local README cover autonomous local merging. |
| 0B Darkening | Fixed for the smooth bent-metal loss | Numerically tested. At IOR 1.5, reflectance 0.8, normal incidence, base return was 0.596143 with duplicate loss and 0.761653 after correction. The walk gave 0.760644. The diffuse walk gave 0.590322, close to the retained 0.596143. See dark.md and dark.tsv. |
| 0B Width and controls | Fixed | Numerically tested. One off-by-default control, 420 widths, maximum scalar-versus-vector difference 5.96e-8. Reviewed 184 macro uses and tested 32 Boolean cases. Ten wires survived upgrading installed definitions. Two wires were lost on the synthetic, never-installed two-switch definition. |
| 0B Grazing | Blocked for a symmetric replacement | Numerically tested. Reject the candidate below. Keep the one IOR width until the layer system can conserve energy. |
| 0C Texture builder | Fixed in review copy | Numerically tested. Both live and copy finished 120/120 map cases. Five modes, three file formats, two configurations and four map roles. 55 tests and five validators passed. Patch applies forward and in reverse. No live change. |
| 0C Native projections | Fixed for tested inputs | Measured in a running renderer. Installed MoonRay read 20 prepared textures through native projection probes. Max absolute error 1.79e-7. These are constant swatches, not complete rendered networks. Mixed UDIMs warn and use the first tile. Projected UDIMs fall back to UVs. |
| 1 Old work | No further port needed | Source only. inventory.tsv covers 89 historical entries plus 78 progress rows. Both worktree patches matched. Numerically tested. Houdini 22 resolved both dome names to domeLight. |
| 2 Long | Fixed | Numerically tested. All five old conversions failed. The new proxy test passed the two signed limits, zero, −1, 2³¹ and default reset. The original setter also referenced the wrong native type on Apple Silicon. |
| 2 Nested lights | Fixed | Numerically tested. Three levels, 24 matrix products at scales 0.01 and 1. Source only for in-host copy lifetime, parent removal, overrides and category changes. |
| 2 Procedural overrides | Fixed | Source only. Ordinary removal already reset. A descriptor without a value and a class removed and restored now have explicit handling. |
| 2 Auxiliary crashes | Fixed at the unsafe read | Numerically tested. alpha_aux and beauty_aux crashed in untileAlphaAux and untileBeautyAux respectively. Their common input is the odd buffer. Tested absent, active and reset states plus heat and weight references. Only a rebuilt render can show the original two scenes pass. |
| 2 Shutdown | Blocked on rebuilt host | Measured in a running renderer, historical logs only. shutdown.tsv records 30 clean exits, 8 SIGABRT and 2 crashes. All 8 abort logs report a pure virtual call. Eight zero-exit logs contain the same message. No abort stack identifies the caller or even which process wrote it. Source only. The existing teardown joins workers before endpoint destruction and releases the SDK before receiver and scene destruction. New fixes cover failed starts, callback lifetime and reporting. They do not prove that the eight aborts are gone. |
| 2 husk status | Fixed in source | Numerically tested. Four completion and failure combinations. Only terminal failures set the integer huskErrorStatus. See the [SideFX HDK contract](https://www.sidefx.com/docs/hdk/_h_d_k__u_s_d_hydra.html). Process exit still needs a rebuilt delegate. |
| 2 Cryptomatte | Blocked on multi-component transport | Source only. The current single-float route cannot deliver ranked ID pairs with manifests. PROGRAMME.md describes three stages and an estimated 2–4 engineering weeks. Output ownership cleanup alone does not provide Nuke support. |
| 3 Lifecycle | Fixed identified gaps | Source only. See lifecycle.tsv for prim, settings, buffer and worker paths. AOV binding by path and live rebinding, clearing stale outputs, array and size guards, decoder rejection, worker error handling and callback teardown passed challenger review. |
| 4 Checks | Passed within standalone scope | Numerically tested. All three hdMoonray executables linked directly with current source objects. TestPrimvarSampling logged an empty points warning and passed its reset checks. Four texture tests and 67 profile tests passed. Three shapes passed testPixelFilterShapes, using TestSampler.cc without the unrelated suite registration. The whole source passed syntax checking. |
| 4 Source and pins | Passed | Source only. syntax.tsv lists 81 C++ sources, 25 ISPC sources, 17 Python scripts, 76 JSON files and two shell files. Shared shader fragments were checked through concrete wrappers. Scratch ISPC headers used PMJ02. Current pins match and all eligible topics are ancestors of their integration branch. |
| 5 Build and PR preparation | Complete | Source only. BUILD_AND_TEST.md and PRS.md cover the isolated profile and 101 branches including two reserved heads and the dropped startup hook. No remote action. |

## Rough coats on metal

Numerically tested against the stored Guo walk, 36 rough, IOR-above-one cases per row. Values are mean absolute errors for a 10° cone. The last column counts strict increases from legacy to IOR width using the saved CSV precision.

| View | Legacy | IOR width | Symmetric trial | Worse |
| --- | ---: | ---: | ---: | ---: |
| 0° | 0.208205 | 0.004815 | 0.005642 | 0 |
| 45° | 0.161379 | 0.031133 | 0.018721 | 0 |
| 75° | 0.062528 | 0.048567 | 0.026035 | 13 |
| 85° | 0.021939 | 0.009412 | 0.016128 | 5 |

The 75° count from the CSV is 13 rather than the review's 10. The symmetric under-lobe had reciprocity residual 4.16e-16 and sampling density residual 3.13e-13, but peak escape reached 1.1954. It was rejected. The normal-incidence smooth test does not establish accuracy at grazing.

## Timing and limitations

Numerically tested. The isolated scalar width probe took 6.677 ns per call for legacy width, 10.145 ns for the previous IOR option and 10.250 ns for the single IOR control. These are medians of 11 runs. Only the two IOR columns represent equal math. The 0.105 ns difference is within run variation. Median Houdini time for four map graphs was 221.9 ms live and 228.3 ms in the copy, with cache state affecting the result. No end-to-end render cost or live edit latency can be inferred. No full build, install or push. The developer files retained about 33 MiB.
