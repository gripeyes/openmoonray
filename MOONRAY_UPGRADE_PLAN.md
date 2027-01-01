# MoonRay upgrade plan: v2026.51.0

Written 2026-12-26. Updated as each topic lands.

**Batches 1 to 46 are built and installed. Batches 47 through 52 are merged, built and staged, not installed. "Not built" in older rows is out of date. Where to continue: [handover](fork-notes/HANDOVER.md). Batch 43 published the source to the owner's fork, nothing after it was pushed.**

## Progress

The `mac-houdini22` recovery snapshot includes the unfinished light-temperature and render-node pins. The installed snapshot is `45c175c`. See [restore instructions](fork-notes/recovery/README.md) and [unfinished checks](fork-notes/UNFINISHED.md).

**Installed on 31 December 2026:** everything merged up to batch 53, with batch 46 kept for rollback. [Report](fork-notes/install-20261231/README.md). Older hold: Batch 52 release hold. The incremental candidate matches MoonRay 4625c52. Keep Batch 46 installed. One Direct Metal run exited 139 in Qt while Houdini was quitting. The cause is likely the test script but not reproduced, see the [crash report](fork-notes/batch-52/quit-crash/README.md). Later Direct and Arras tests had genuine native passes but incomplete visible checks. The cold default material pipeline took 72.337 s. See the [report](fork-notes/batch-52/README.md) and [remaining capability limits](fork-notes/CAPABILITIES.md). Batch 53 merge ff7be28 was compiled in scratch but not staged. A real build must also cover mcrt_computation, moonray_gui, hdMoonray debug and the test targets, whose headers changed.

| Topic | Repo and branch | Commits | State |
|---|---|---|---|
| Batch 52 • crash at quit | notes only, no source change | none | **Open, parked.** Likely cause: `quit -f` called from a Qt timer in the old test script. 1 crash in 14 such quits, 0 in 4 with the present driver. Source and logs only, not reproduced. MoonRay not ruled out. Batch 46 stays installed. [Report and next steps](fork-notes/batch-52/quit-crash/README.md). |
| Install • Direct and nodes | hdMoonray ae1a073, moonray_dcc_plugins ed06445 | hdMoonray 5c6ad95, moonray_dcc_plugins 9e8d994 | Installed 31 December. Volume-only meshes, GPU mode in the viewport, Direct in the MoonRay node, Volume Box. Not tested in a visible window. [Report](fork-notes/install-20261231/README.md) |
| Batch 53 • volumes, hair, deep images | moonray from 989fc3f | ff7be28 | Merged, built in scratch only. New Metal features stay switched off. Volume, curve, hair, frustum filter and deep fixtures measured in a running renderer. Veiled Face matches Batch 52 pixel for pixel at equal speed. Includes untested maps, lights, cameras, glitter, Toon and checkpoint candidates. **Parked** 30 December. Five branches left out, listed in the [handover](fork-notes/HANDOVER.md). See the [report](fork-notes/batch-53/README.md). |
| Batch 53 • Phase 1 | six renderer topics based on 989fc3f | [Feature commits](fork-notes/batch-53/to-test.tsv) | Feature work frozen. Combined branch `batch-53-together` at `af29a06` compiled through Metal and host objects. Superseded by the merge above. Retained cutoffs and exclusions are in the [handover](fork-notes/HANDOVER.md). |
| Batch 53 • feature constants | moonray from 30c4eec | 989fc3f | Vector VDB tiles on second word and plain control, native. |
| Batch 53 • VDB light filters | moonray from 4625c52 | 30c4eec | Seven CPU/native Metal pairs including nested remaps and correlated blur. [Results](fork-notes/batch-53/results.tsv) |
| Batch 52 • hosted rendering | moonray from 1849d1f | 4625c52 | Direct CPU and XPU recovered from visible scene-switch and pause stalls. 20 scheduler tests. See [production limits](fork-notes/batch-52/README.md) before promotion. |
| Batch 52 • specialized state outputs | moonray from 4e46a25 | 1849d1f | 29.72 s warm on Veiled Face at 64 spp, 9.48% residual and estimated 1.42x at equal quality. |
| Batch 52 • film-owned outputs | moonray from 6ca66fb | b1260ac | Leave ordinary beauty and alpha to the film. Preserve closest hit depth. |
| Batch 52 • MaterialX conversions | moonray from d4f24fe | 754c1a1 | Nine typed conversions including clamped atlas UVs. |
| Batch 52 • host pass timing | moonray from 101ec86 | 441fc6c | Profile completed command buffers independently of host info logging. |
| Batch 52 • seven-axis masks | moonray from 54a0cf7 | 7167c3c | Three native tests including tied and thresholded colors. |
| Batch 52 • MaterialX operators | moonray from e1c0877 | 9e34f8d | Range, remap and three float comparison branches. |
| Batch 52 • output labels | moonray from 4fb486c | 38ece2c | Primary geometry and material selectors. Keep specialized lobe selectors guarded. |
| Batch 52 • beauty specialization | moonray from f3074ff | a68b8c5 | Omit output work on beauty passes. Optional command buffer GPU timings. |
| Batch 52 • projected textures | moonray from 6491624 | 472252d | Seven native comparisons for triplanar projections including hex tiling. |
| Batch 52 • woven Fabric | moonray from 525adcc | f6e9f20 | Four native pairs and six proposal integrations. Legacy CPU sampling differs. |
| Batch 52 • interface normals | moonray from cb4a90d | 450602a | Four native comparisons including a furnace, coat and layers. |
| Batch 52 • mesh emitters | moonray from c272273 | 775701f | Seven native tests on small untextured emitters. Rigid light motion included. |
| Batch 52 • close lights | moonray from 6adc876 | b38e853 | Rectangle and disk solid angle MIS. Four studio tests at 4 and 100 spp. |
| Batch 52 • instance autobump | moonray from 407fc19 | 45ae089 | 10 native pairs. Matte mean shifts within 0.06%. Glossy fireflies remain. |
| Batch 52 • DWA Layer and Mix | moonray from 2453710 | 3827819 | 11 native comparisons. Shared parameter programs with model and topology guards. |
| Batch 51 • brushed sheets | moonray from 7d5fcd2 | 2453710 | Matched-index delta and rough thin brush, fixed phantom diffuse. Eight native pairs. Caustic variance remains high. |
| Batch 51 • animated paint | moonray from 7c5ebe0 | 7d5fcd2 | Static meshes sample continuous shutter attributes. Fixed invalid normal reads. Four native pairs within 0.16% mean. |
| Batch 51 • surface fields | moonray from 4cdf50c | 7c5ebe0 | Ten native pairs including integer and velocity data, derivatives and surface UV images. Closest-hit moving shadows corrected 56% loss to 0.12%. |
| Batch 51 • derivatives and wireframe | moonray from 4c16bc9 | 4cdf50c | All four primary UV derivatives and polygon wire output. Three native tests within 0.000010 absolute channel means. |
| Batch 51 • crease attenuation | moonray from 3c24660 | 4c16bc9 | Shared stable principal frame fixed CPU black triangles. Numeric residual 3.55e-6 and three native comparisons. |
| Batch 51 • subsurface membership | moonray from ca772e6 | 3c24660 | Six native cases covering trace sets, selected walks, diffusion and fractional cutouts. |
| Batch 51 • native autobump | moonray from 4593c0e | ca772e6 | Eight native cases including vector and normal sums, magnitude selection and switches. Maximum channel mean shift 0.28%. |
| Batch 51 • time-varying primvars | moonray from 3aa9f40 | 4593c0e | Authored shutter RGB forward, reversed and per vertex. Native means up to 2% high. |
| Batch 51 • nested lighting | moonray from e7191d4 | 3aa9f40 | Tested 36 and 13 levels natively. CPU comparisons within 0.05% in means. |
| Batch 51 • mixed walk attributes | moonray from ffb5793 | e7191d4 | Two native comparisons combining collision position, entry normals and authored color. Up to 0.02% mean shift. |
| Batch 51 • rough diffuse | moonray from f30df19 | ffb5793 | Legacy FlatDiffuse and mapped roughness matched three vectorized comparisons within 0.25% in means. Legacy MIS density is biased. |
| Batch 51 • ray termination | moonray from dc4f5c7 | f30df19 | Native transmission-only rule matches scalar. ISPC direct samples incorrectly illuminate diffuse receivers. |
| Batch 51 • analytic cutouts and motion | moonray from 6ef7ec3 | dc4f5c7 | Four native cutout comparisons, swept moving points on Metal and XPU, four native motion vector checks. Callback experiment 658123d remains unmerged. |
| Batch 51 • physical interface films and DWA wrappers | moonray from 9140e9c | 2235864, 5edd6f3, 6ef7ec3 | Six native film tests, four color stacks, ten adjustments. Fractional presence through ColorCorrect rejected as expected. |
| Batch 51 • layered optical bases | moonray from 5023be2 | 9140e9c | Measured and filmed substrates, iridescent base selection and directional variance. Five native comparisons including matched filtering controls. |
| Batch 51 • glass and cookie projections | moonray from 61d2fef | 27f3a60, 5023be2 | Three 64 spp glass and brush tests, nine 25 spp cookie tests. Staged and verified native. Spectral transmission remains noisy. |
| Batch 51 • MaterialX and camera | moonray from 802250b | c2452d8, 61d2fef | Staged and verified 25 native pairs and three motion outputs. Lens images remain noisy. |
| Batch 51 • iridescence and map scheduling | moonray from 25119d0 | b640cb4, 802250b | Staged and verified native hue, ramp, coat and mapped responses plus seven graph pairs. Excess depth correctly failed. |
| Batch 51 • visibility, texture footprints and lobe properties | moonray from 6041f07 | 6c7117c, 33fc620, 25119d0 | Staged and rendered natively. Visibility, signed and tiled normals, texture blur and 69 material channels tested. |
| Batch 51 • lighting and LPEs | moonray feature/metal-light-motion from 852788b | 6041f07 | Staged and rendered natively. 14 pairs and a paired unoccluded LPE product. Glossy moving sun remains noisy. |
| Batch 51 • legacy walk and diffusion | moonray from 2848d6f | e05aedb, 852788b | Staged and rendered natively. Seven pairs plus kernel checks. Trace sets and creases remain open. |
| Batch 51 • directional and facet normals, Skin, Velvet | moonray from 06b511a, moonshine from 29d541b | 3cfa793, a32f358, 2848d6f, moonshine ec0b72f | Staged rendering and material targets. Ten native pairs and a scalar check. ISPC now respects explicit directional covariance without a normal texture. |
| Batch 51 • brushed transmission | moonray feature/metal-brushed-transmission from dacaab0 | 5ac35e1, 06b511a | Staged, three native pairs, four PDF checks, guide regression and Veiled Face warm 26.39 s. Outliers remain. |
| Batch 51 • native graph and transport | moonray feature/metal-graph-transport from de0ebe8 and dependent topics | e3179ed, c48a100, dacaab0 | Incrementally built and staged, 75 paired beauty fixtures plus state, guide, husk and Nuke terminal checks across builds. [Limits and results](fork-notes/batch-51/README.md). |
| Batch 50 • native shading and outputs | moonray `feature/metal-material-parity` from `ed78b24` | eight commits through `cc0b676`, merged `de0ebe8` | [Staged, native runtime and limitations](fork-notes/batch-50/README.md). Films, independent normals, directional variance, fiber walks, graph operations, instance outputs, filters and diffuse guides. Veiled Face warm 64 spp 27.54 s, 1.36× estimated equal quality. Full parity and visible production qualification remain open. |
| Batch 49 • instances, map programs, auxiliary snapshots and Direct guides | moonray, mcrt_denoise, hdMoonray, native tools | moonray `04b48b0`, `e3bd6c7`, `ed78b24` · mcrt_denoise `8b5f766` + sign-off `f2ac9cc` · hdMoonray `ae1a073` | Locally merged, incrementally built and staged, main install at 46. [Report, failures and open qualification](fork-notes/batch-49/README.md). Native PointInstancer picking, blends, 40 uniform aux runs, OIDN 2.5.1 and Nuke terminal checks. Visible Direct trial inconclusive. Veiled Face warm estimate 1.4× at matched noise. Still needs a real dependency build of the VFX 2026 OIDN/ISPC pins and host coexistence validation. |
| Handover after batch 48 | fork-notes only | this commit | [Handover](fork-notes/HANDOVER.md), [capabilities](fork-notes/CAPABILITIES.md), [architecture](fork-notes/ARCHITECTURE.md), [tests](fork-notes/TESTING.md). No renderer code changed |
| Batch 48 GPU (Metal) renderer | moonray, moonshine, hdMoonray `feature/metal-native` | merged `749016b`, `29d541b`, `0c576e6` | Built and staged, not installed. Measured without a Houdini window. Opt-in, Auto stays the CPU. [Report](fork-notes/batch-48/README.md) |
| Batch 48 Cryptomatte, light path layers, deep, deleted materials, Arras denoise | hdMoonray `feature/metal-native` | merged `0c576e6` | Built and staged, not installed. Measured. [Report](fork-notes/batch-48/README.md) |
| Batch 48 mode menu and nodes | moonray_dcc_plugins `feature/metal-native` | merged `ed06445` | Staged, not installed. Checked in Houdini's Python, not in a window. [Report](fork-notes/batch-48/README.md) |
| Batch 47 direct Solaris renderer | moonray `feature/embedded-render-driver`, hdMoonray `feature/direct-solaris-renderer` | merged `b6d6428`, `2b2c973` | Built and staged, not installed. Measured without a Houdini window. Opt-in, Arras stays the default. Also fixes two viewports restarting each other. [Report](fork-notes/batch-47/README.md) |
| Batch 47 denoising and panel of the direct renderer | hdMoonray `feature/direct-denoise` | merged `ecb2262` | Built and staged, not installed. Measured. Off by default. [Report](fork-notes/batch-47/README.md) |
| Batch 47 picture rate while dragging | hdMoonray `perf/viewport-picture-rate` | merged `8cbaee6` | Built and staged, not installed. Measured. [Report](fork-notes/batch-47/README.md) |
| Batch 47 subdivision preparation | moonray `perf/subdivision-prep` | merged `49716d0` | Built and staged, not installed. Measured, pictures bit identical. [Report](fork-notes/batch-47/README.md) |
| Batch 47 layer reflectance | moonshine `perf/layer-reflectance` | merged `308a943` | Built and staged, not installed. Measured, CPU. [Report](fork-notes/batch-47/README.md) |
| Batch 47 sampling overhead | moonray `perf/sampling-overhead` | merged `55379e0` | Built and staged, not installed. Measured, CPU. [Report](fork-notes/batch-47/README.md) |
| Batch 47 invalid sampling mode | moonray `fix/sampling-mode-exit` | merged `fd808c5` | Built and staged, not installed. Source only. [Report](fork-notes/batch-47/README.md) |
| Batch 46 accurate layers and particles | moonray, moonshine `feature/layered-transport` | merged `eb26139`, `767b7d6` | Installed 29 December 2026. Measured, CPU and XPU. Off by default. [Report](fork-notes/batch-46/README.md) |
| Batch 46 fibers in random walk | moonray, moonshine `feature/fibrous-interior` | merged `7c881fd`, `83f6442` | Installed 29 December 2026. Measured, CPU and XPU. Off by default. [Report](fork-notes/batch-46/README.md) |
| Batch 46 close lights | moonray `feature/close-light-sampling` | merged `a8f7aec` | Installed 29 December 2026. Measured, CPU and XPU. [Report](fork-notes/batch-46/README.md) |
| Batch 46 displacement memory | moonray `feature/displacement-memory` | merged `2378a1d` | Installed 29 December 2026. Measured, CPU. [Report](fork-notes/batch-46/README.md) |
| Batch 46 weathering over time | moonray_dcc_plugins `feature/weathering-over-time` | merged `4eab71b` | Installed 29 December 2026. Tested in Houdini without a window. [Report](fork-notes/batch-46/README.md) |
| Batch 46 panels for layers and fibers | moonray_dcc_plugins `feature/layer-and-fiber-controls` | merged `6b0f2af` | Installed 29 December 2026. Tested in Houdini without a window. [Report](fork-notes/batch-46/README.md) |
| Batch 46 path guiding | not merged | none | Tested in scratch, slower than plain sampling. [Report](fork-notes/batch-46/README.md) |
| Batch 45 subdivision budget | hdMoonray `fix/subdivision-budget` | merged `4e61bb6` | Installed 29 December 2026. Measured, CPU and XPU. [Report](fork-notes/batch-45/README.md) |
| Batch 45 primvar readers | hdMoonray `feature/materialx-primvar-reader` | merged `f11f24c` | Installed 29 December 2026. Measured, CPU and XPU. [Report](fork-notes/batch-45/README.md) |
| Batch 45 Metal memory budget | moonray `fix/metal-memory-budget` | merged `4dd0a35` | Installed 29 December 2026. The limit itself is source only. [Report](fork-notes/batch-45/README.md) |
| Batch 45 thread stacks | moonray `fix/macos-render-thread-stack`, arras4_core `fix/macos-thread-stack` | merged `7b42cbc`, `a603814` | Installed 29 December 2026. Measured in a live process. [Report](fork-notes/batch-45/README.md) |
| Batch 45 Houdini tools | moonray_dcc_plugins `fix/render-node-labels`, `fix/light-filter-tool-without-node`, `feature/weathering-node`, `fix/material-builder-start-values` | merged `16806b6` | Installed 29 December 2026. Tested in Houdini. [Report](fork-notes/batch-45/README.md) |
| Batch 44 build and install | hdMoonray `fix/materialx-colour-test-link` | Batches 38 to 43 built and installed. [Report](fork-notes/batch-44/README.md) | Installed 29 December 2026. Measured on CPU. XPU stopped for memory, as in the previous install |
| Batch 43 native implicit sidedness | hdMoonray `fix/implicit-shape-sidedness` | `e9d142a`, merged `aafb2ef` | SDK-tested with and without the adapter. Five shapes, versioned variants, control meshes and lifecycle checks passed with the adapter. Full-stage reset anomaly reproduces upstream with either version. Full build and live viewport pending. [Report](fork-notes/batch-43/README.md) |
| Batch 43 Volume Amount | MoonRay and scene_rdl2 `feature/volume-light-amount` | `3f30e92`, `833eb30` | Published for review and held from main. Existing layout offsets and exported schema verified. Guarded scratch render reached preparation and timed out before EXR output. [Report](fork-notes/batch-43/README.md) |
| Batch 42 unmerged branch check | [Closeout and fixtures](fork-notes/batch-42/README.md) | 255 local topic heads | Two active production topics. Volume light passed standalone C++ and ISPC layout checks. Implicit sidedness passed retained input and still fails native USD before the delegate. Diagnostics and rejected trials remain separate. |
| Batch 41 transparent Beer weights | moonshine `perf/layer-walk-transparent-beer` | `16a8f80` from `1e7964d`, merged `b19f515` | Numerically tested, 40 bit-identical tables for each solver mode. Clear solver 17.80% faster, Veiled solver unchanged within spread. Guarded vector scratch render completed. Frame speedup unproven. [Report](fork-notes/batch-41/README.md) |
| Batch 41 reciprocal smooth stack | [Reference and adding prototype](fork-notes/batch-41/README.md) | Standalone | Numerically tested. 8,400 directional checks, white furnace and reciprocal diffuse return. Matched smooth solver checks improved with draw count. Distinct buried smooth IOR remains held. No production lobe or eligibility change. |
| Batch 40 Layer Walk on Veiled Face | moonshine `perf/layer-walk-exact-exit-column` | `e5d0a7a` from `53f52c3` | Merged, tested in a guarded renderer with a scratch DwaBase DSO. 40 bit-identical response tables, 6.5% lower solver time. Frame speedup unproven. Rough-crossing and stacked trials held. [Report](fork-notes/batch-40/README.md) |
| Batch 40 reference-space glitter | hdMoonray `fix/rest-reference-positions-layout` | `73b41d2` from `097d644` | Merged. Scratch ABI-compatible delegate passed six real glitter and rest-map comparisons. Full build and live viewport check pending. |
| Batch 40 texture colour chart | [Checks](fork-notes/batch-40/checks.tsv) | ImageMap and MaterialX, `.tx` and `.exr` | Real scratch-delegate EXRs. Raw, Auto and named spaces passed the absolute OCIO check in requested scalar, vector and XPU and the vector hex variant at nine samples. |
| Batch 39 offline camera error | hdMoonray `fix/offline-missing-camera`, `fix/offline-camera-terminal-status` | `eb2a443`, `13e0a2d` | Merged, not built. Source only, render pass syntax-checked. Real husk exit check pending. [Report](fork-notes/batch-39/README.md) |
| Batch 39 Houdini `rest` to `ref_P` | hdMoonray `fix/rest-reference-positions` | `1cfa49f` from `ba95522` | Merged, not built. Source only, production files and test syntax-checked. Native glitter test pending. |
| Batch 39 implicit shape sidedness | hdMoonray `fix/implicit-shape-sidedness` | `918e800` from `4573d68` | Held. Standalone SDK retained-input test passed. Native USD source omitted authored sidedness for all five shapes. |
| Batch 39 MaterialX file colour | hdMoonray `fix/materialx-file-color-context` | `332e445`, `a46f0aa` | Merged, not built. SDK context and asset selection, authored edit/removal and invalidation tested. [File-to-EXR trace](fork-notes/batch-39/colour.md) |
| Batch 39 Layer Walk evidence | [Layer notes](fork-notes/LAYERS.md) | Source audit and earlier results | Batch 38's comparison never isolated Layer Walk. Performance proposals await a matched-error sculpture profile. |
| Batch 39 per-light volume amount | scene_rdl2 and MoonRay `feature/volume-light-amount` | `f4aa0eb`, `0dc855c` | Held for the next authorized build. Source only, C++ syntax-checked. ISPC layout, generated panel and renders pending. |
| Batch 38 both sides of geometry | hdMoonray `fix/show-both-sides` | Glass and random walk skin were wrong on all geometry from Houdini. [Report](fork-notes/batch-38/README.md) | Merged, staged, measured on CPU and XPU. Not installed |
| Batch 38 MoonRay render node and panels | moonray_dcc_plugins `feature/moonray-render-node` | One render node, dead and doubled settings hidden, glitter fix. [Panels](fork-notes/UI.md) | Merged, staged, node rendered on CPU and XPU. Panels not seen in a window. Not installed |
| Build 01 preparation | [Audit](fork-notes/build-01/work.tsv) | Regular Metal rays merged and Makefiles shader patch rescued. | Built and staged. Native scalar, vector and XPU plus isolated Houdini Solaris smoke passed. Awaiting promotion review. |
| Build 01 link fixes | mcrt_denoise private OIDN and macOS Houdini SDK order | Stops SDK headers leaking into the GUI and gives the host TBB precedence | Built and staged. GUI links. Smoke used a TBB loader override. Ordinary startup still loaded duplicate TBB and allocator. |
| Build 01 normal runtime | Houdini SDK dependency relocation and MaterialX native loader | Patch staged copies of Embree, OIIO, OIIO Util and OpenVDB to use the host TBB. | Normal CLI and GUI and all six renders passed without loader override. Solaris dispatched Metal intersection and shadow rays. See [A](fork-notes/build-01/part-a.md). |
| Build 01 Houdini panels | moonshine and DCC fuzz structure controls | Fuzz controls follow sheen, flakes and threads across seven materials. | Built and staged. 42 Houdini panel-state checks passed. Camera, light and subdivision control authoring tested. See [C](fork-notes/build-01/part-c.md). |
| Build 01 Hydra lifecycle | staged Houdini viewport and husk | Live edit timing, pause/resume, renderer switch, beauty/depth and cancellation. | Measured. Lit light/material/instance edits showed in 0.33–0.35 s. Fixed OIDN routing and RenderVars husk metadata, then rendered staged beauty and depth. See [D](fork-notes/build-01/part-d.md). |
| Build 01 Veiled Face transport | Arras framing and Solaris sender queue | Serialize complete outbound frames and leave receive, shutdown and viewport responsive during upload. | Targeted build passed, with 20 vectorized and 20 XPU renders of Veiled Face and no framing failure. See [transport](fork-notes/build-01/veiled-01-transport.md). |
| Build 01 Veiled Face promotion | owner-approved install replacement | Normal package validation at the final prefix with rollback backup. | Installed. Houdini 22 rendered Veiled Face in vector and GPU modes with valid alpha. See [promotion](fork-notes/build-01/veiled-promotion.md). |
| Build 01 Veiled Face working scene | copied scene, native DwaBase look and Solaris panels | 960 × 720 original and enhanced pictures, editable Houdini file and valid alpha. | Rendered with OIDN and reopened with the normal installed delegate. Artist-oriented material and light panels are staged. See [Veiled Face](fork-notes/build-01/veiled-finish.md). |
| Veiled Face technical controls | moonray_dcc_plugins `fix/solaris-subsurface-material-panels` | `c8a17fd`, `6a860b5`, `dde244b`, `c856c30`, `cddd240`, `1ce6fb7` | Installed 28 December 2026. Houdini reopened an older Skin scene, wrote layer and film overrides, and authored all 16 requested texture connections. [Checks](fork-notes/batch-35/README.md) |
| Solaris live viewport baseline fixes | scene_rdl2, mcrt_computation, hdMoonray | `cf58d1b`, `2fab9da`, `7b77162`, `e49dd91`, `3a9d551` | Installed 28 December 2026. Scratch reader, receive-policy, and snapshot-status tests passed. [Report](fork-notes/batch-36/README.md) |
| Solaris session-aware frame publication | hdMoonray `fix/monotonic-local-arras-publish` | `2f0fe06` | Installed 28 December 2026. Automatic policy test covers intermediate and late frames, same-revision refinements, session replacement and wrap. |
| Solaris single-flight updates | hdMoonray `fix/coalesce-local-viewport-updates` | `9c98435` | Installed 28 December 2026. Actual local worker delivered final state after 200 edits and ten seconds of continuous edits. |
| Solaris local session lifecycle | hdMoonray `fix/async-local-arras-lifecycle` | `424ad8d` | Installed 28 December 2026. The lifecycle test and real command-line pause, resume, restart and close passed. |
| Solaris local worker recovery | hdMoonray `fix/local-arras-watchdog-recovery` | `ed79832`, `4da5b4d`, `73ad03c` | Installed 28 December 2026. Real command-line worker recovered ten times after SIGKILL and once after a stall with a pending edit. Claude owns the full build and scripted Houdini test. |
| Solaris recovery follow-up | hdMoonray `fix/local-arras-busy-worker` | `9d8a2af` | Installed 28 December 2026. The watchdog keeps a worker that uses the CPU. An edit after the retry limit starts a new worker. Four real-worker scenarios passed. |
| Early exit of a local session | arras4_core `fix/local-start-exited-worker` | `ff386a2` | Installed 28 December 2026. A worker that dies before connecting is noticed at once instead of after 20 seconds. The session test passed. |
| Light near distance | moonray, hdMoonray `feature/light-near-distance` | `a244b96`, `b225d81`, `181a1ee` | Merged, installed. CPU and XPU renders agree. |
| Diffuse, specular and shadow color per light | scene_rdl2, moonray, hdMoonray `feature/light-diffuse-specular` | `0fd750c`, `20fff41`, `3aee89a` | Merged, installed. CPU and XPU renders agree and default images are unchanged. |
| Render device and denoising in Render Settings | hdMoonray `feature/light-diffuse-specular` | `49347e7`, `426b02d` | Merged, installed. Measured in husk in all modes. |
| One control per setting, filter and render tools, material controls | moonray_dcc_plugins `fix/one-control-per-light-setting` | `c5129fe`, `071f48c`, `2cf6111`, `692196b`, `85d832a` | Merged, installed. Nodes and tools tested in Houdini. |
| Painted layers from Painter masks | moonray_dcc_plugins `feature/painted-layers` | `3a457d6`, `9e1c3c9`, `d22886c` | Merged, installed. Rendered on a two UDIM test card, CPU and XPU agree. |
| husk no longer aborts after its image | arras4_core `fix/local-sessions-outlive-owners`, hdMoonray `fix/exit-after-local-render` | `83d397a`, `1f19b89` | Merged, installed. 7 of 7 runs clean, before that 8 of 11 aborted. |
| AOVs in the render setup tool | moonray_dcc_plugins `fix/render-setup-image-planes` | `67cb7eb` | Merged, installed. Measured through the render node. |
| Build 01 shader metadata | materialx_shaders `fix/houdini-shader-generator-tbb` | `6402425`. Give the generator process only the matching SDK TBB aliases after dual-library shutdown crash. | Built and generated shaders.py. |
| CPU finish 31B and 31C | [Profile and test matrix](fork-notes/batch-31/31B.md) | Measured with a scratch PBR library. Vector skin works. Rejected two roulette trials despite 33–35% savings on skin and marble. Skin and mapped interior failed paired means. | CPU unchanged. Solaris edit timings need a matched build. |
| Half-float conversion | moonray `fix/arm-half-conversion` | `d4cf52f` | Merged, not built |
| Half-float conversion | scene_rdl2 `fix/arm-half-conversion` | `138e1e0`, `a2b508d` | Merged, not built |
| Non-blocking logging | arras4_core `fix/nonblocking-udp-logging` | `1906011` | Merged, not built |
| 64-bit integers | hdMoonray `fix/int64-values` | `536e97d`, `b148081` | Merged, not built |
| Signing path | scene_rdl2 `fix/ispc-util-codesign-path` | `e0a262f` | Merged, not built |
| macOS library paths | materialx_shaders `fix/macos-install-rpath` | `7665d65` | Merged, not built |
| Obsolete warning flag | moonray, scene_rdl2 `cleanup/alignof-flag` | `a8c5494`, `ff200d3` | Merged, not built |
| `ndr` removal in USD 26.03 and later | moonray_sdr_plugins `fix/usd26-module-deps` | `5955073`, `492cb66` | Merged, not built |
| Houdini 22 build profile | openmoonray `feature/houdini22-profile` | `9c8384a`, `1f548a8`, `8dfbdc3`, `1e53746` | Merged, not built |
| Arras shutdown order | arras4_core `fix/client-teardown-order` | `1491091`, `7e2a7ce` | Merged, not built |
| AOV buffer reset | hdMoonray `fix/aov-buffer-allocation` | `0b46af2` | Merged, not built |
| Renderer session: reconnect, shutdown, failures | hdMoonray `fix/arras-session-lifecycle` | `cbe3f00`, `8e53c68`, `a9bb018`, `645caa7`, `5a39834`, `cb8295b` | Merged, not built |
| Keep the viewport live | hdMoonray `fix/houdini22-viewport-settings` | `5a8238b` | Merged, not built |
| Render again after convergence (needs `fix/houdini22-viewport-settings`) | hdMoonray `fix/viewport-restart-after-convergence` | `67f89aa` | Merged, not built |
| Light linking (needs `fix/viewport-restart-after-convergence`) | hdMoonray `fix/light-link-refresh` | `bab7145` | Merged, not built |
| AOV routing (needs `fix/houdini22-viewport-settings`) | hdMoonray `feature/client-aov-buffers` | `a7c3e06` | Merged, not built |
| Light filters | hdMoonray `feature/houdini-plugin-light-filters` | `44b331d` | Merged, not built |
| Stage units | hdMoonray `feature/stage-units-scene-scale` | `6aad0b0` | Merged, not built |
| Polygon mesh resolution | hdMoonray `fix/polygon-mesh-resolution` | `772ca38` | Merged, not built |
| `P` and `N` in AttributeMap | hdMoonray `fix/attribute-map-position-normal` | `cfbd075` | Merged, not built |
| Unresolved asset paths | hdMoonray `fix/unresolved-asset-paths` | `c1956ce` | Merged, not built |
| Ramp interpolation names | hdMoonray `feature/ramp-interpolation-names` | `2a2852b` | Merged, not built |
| Unit tests (needs all the hdMoonray topics) | hdMoonray `feature/unit-tests` | `79acfd0` | Merged, not built |
| Scene scale default in the UI | moonray_dcc_plugins `feature/houdini-metre-scene-scale` | `3cfd06b` | Merged, not built |
| Texture colour management | moonray `feature/ocio-textures` | `10bb24c`, `f0eba54` | Merged, not built |
| Texture colour management | moonshine `feature/ocio-textures` | `62aa397` | Merged, not built |
| Texture colour management | materialx_shaders `feature/ocio-textures` | `1d1b565` | Merged, not built |
| Hydra colour management (needs the hdMoonray topics) | hdMoonray `feature/ocio-color-management` | `ca11f5b` | Merged, not built |
| Houdini's OCIO library and default config | openmoonray `feature/houdini-ocio` | `c7ef886` | Merged, not built |
| Node outputs, spotlight, colour space menus, validation | moonray_dcc_plugins `feature/houdini-native-vops` | `f386842`, `615885e`, `3cc21d3`, `badf606`, `83f1921`, `b412295` | Merged, not built. Nodes tested in Houdini 22.0.508's Python |
| Light filter nodes | moonray_dcc_plugins `feature/houdini-light-filter-nodes` | `e5e44ad` | Merged, not built |
| Material builder | moonray_dcc_plugins `feature/houdini-material-builder` | `9956afc`, `51f5cb7`, `bc23902` | Merged, not built. Nodes tested in Houdini 22.0.508's Python |
| RenderVars node | moonray_dcc_plugins `feature/houdini-rendervars-node` | `301e498` | Merged, not built. Nodes tested in Houdini 22.0.508's Python |
| Ramps with any number of points | hdMoonray `fix/ramp-point-count` | `d7a1878` | Merged, not built |
| Authored subdivision settings, one-element arrays | hdMoonray `fix/geometry-setting-overrides` | `1414c28`, `b8eeff3` | Merged, not built |
| Render Settings node (from H20.5) | moonray_dcc_plugins `cleanup/custom-render-settings-node` | `009286f` | Added in `7365a19`, then removed. Houdini's own Render Settings has all of its MoonRay settings |
| Camera controls (from H20.5) | moonray_dcc_plugins `feature/houdini-camera-controls` | `90bd607` | Merged, not built. Panel tested in Houdini 22.0.508's Python |
| SpotLight panel, dome light settings, valid light classes (needs `feature/houdini-native-vops`) | moonray_dcc_plugins `fix/houdini22-light-panel` | `db5b044`, `82a4c53` | Merged, not built. Panel tested in Houdini 22.0.508's Python |
| Hex and tiled textures, UDIM in vector mode | materialx_shaders `fix/tiled-texture-lookups` | `3df9d50`, `5524938`, `2e0e243` | Merged, not built. Shaders compiled and rendered in scratch |
| MaterialX default values, paired mix types | materialx_shaders `fix/materialx-shader-defaults` | `120a9e0`, `2fa6d5c` | Merged, not built. Shaders compiled in scratch |
| MaterialX normal maps, no gamma on data textures | materialx_shaders `fix/materialx-normal-maps` | `0d4a2ed`, `1cb1fb7` | Merged, not built. Shaders compiled and rendered in scratch |
| Viewport clock (needs `fix/arras-session-lifecycle`) | hdMoonray `fix/viewport-elapsed-time` | `71bdee6` | Merged, not built |
| Shader outputs and bool defaults in the USD registry | moonray_sdr_plugins `fix/shader-outputs-and-bool-defaults` | `3cda014` | Merged, not built. Plugin tested in Houdini 22.0.508's Python |
| MaterialX texture nodes in the material builder (needs `feature/houdini-material-builder`) | moonray_dcc_plugins `feature/material-builder-texture-nodes` | `3e7114e` | Merged, not built. Tested in Houdini 22.0.508's Python |
| Black subsurface: vector mode, overlapping meshes, meter scenes | moonray `fix/overlapping-random-walk-sss` | `5eecea0`, `cecd7ab`, `05b8c9b` | Merged, not built. Random walk rendered in scratch; the diffusion radius change only compiled |
| UsdLux light normalization, SpotLight size | hdMoonray `fix/usdlux-light-normalization` | `ef67c5c`, `3235168` | Merged, not built. The same values match Karma within about 1% on the installed build |
| Scene scale off for normalized lights in the UI | moonray_dcc_plugins `fix/usdlux-normalize-panel-default` | `cd2e463` | Merged, not built. Panel tested in Houdini 22.0.508's Python |
| MaterialX build order (Nicolas Popravka, openmoonray PR 275) | openmoonray `fix/materialx-build-order` | `75b5338` | Merged, not built |
| Shader plugins without Python modules (Nicolas Popravka, moonray_sdr_plugins PR 5) | moonray_sdr_plugins `fix/skip-python-shader-modules` | `9fc104f` | Merged, not built |
| Live light filter and MoonRay light edits | hdMoonray `fix/light-filter-live-updates` | `27e941f` | Merged, not built. Light part tested in scratch |
| Orthographic cameras showed 10 times too much | hdMoonray `fix/orthographic-camera-width` | `de9b7d1` | Merged, not built |
| Secondary specular lobe, rough clearcoat blurs the layers below | moonshine `feature/dwa-secondary-specular` | `b3e52be`, `ced3a80` | Merged, not built. Shaders compiled and rendered in scratch; default looks are unchanged |
| Node settings for the above (needs `feature/houdini-native-vops`) | moonray_dcc_plugins `feature/dwa-secondary-specular-nodes` | `e202d97` | Merged, not built |
| Light Filter LOP with viewport handles (needs `feature/houdini-light-filter-nodes`) | moonray_dcc_plugins `feature/houdini-light-filter-lop` | `cc01c44` | Merged, not built. All handles dragged in Houdini 22.0.508; outlines checked against renders from the installed build |
| Instanced lights: position, live edits, no ghosts after deleting | hdMoonray `fix/stale-instances` | `359df6b` | Merged, not built. Placement maths matches Karma |
| Camera lens follows the scene scale, live camera edits (needs `feature/stage-units-scene-scale`, `fix/orthographic-camera-width`) | hdMoonray `fix/camera-live-updates` | `fd93379`, `add7e20` | Merged, not built. The same lens values match Karma on the installed build |
| Displacement, volume shaders and VDB files update live (needs `fix/light-link-refresh`) | hdMoonray `fix/material-volume-live-updates` | `1c1bd54` | Merged, not built |
| Global settings restart the render, removed settings revert (needs `fix/geometry-setting-overrides`) | hdMoonray `fix/removed-setting-overrides` | `4b367b9`, `8d51157` | Merged, not built |
| Triangle, gaussian and Blackman-Harris pixel filters | scene_rdl2, moonray, moonray_dcc_plugins `feature/pixel-filters` | `c399e09`, `2c8a33f`, `6fc154f` | Merged, not built. Filter shapes match OpenImageIO in a scratch test |
| Clearcoat darkening (needs `feature/dwa-secondary-specular`) | moonshine `feature/dwa-clearcoat-darkening` | `1282a2f` | Merged, not built. Shaders compiled and rendered in scratch; off by default |
| Node setting for the above (needs `feature/dwa-secondary-specular-nodes`) | moonray_dcc_plugins `feature/dwa-clearcoat-darkening-nodes` | `731d966` | Merged, not built |
| Limit optional IOR coat roughening to near-normal use (needs feature/dwa-clearcoat-darkening) | moonshine `feature/dwa-coat-refraction-width` | 7c46a5e, 3e8ef48 | Merged, not built |
| Preserve raw texture data without a usable OCIO config (needs feature/ocio-textures) | moonray `fix/ocio-data-bypass` | f9dd4a3 | Merged, not built |
| Refresh active OCIO config in Hydra (needs feature/ocio-color-management) | hdMoonray `fix/ocio-live-config` | 1b37632 | Merged, not built |
| Shape area emission with a soft cone and focus | moonray `feature/area-emission-shaping` | b53f31e | Merged, not built |
| Map UsdLux area shaping (needs fix/usdlux-light-normalization) | hdMoonray `feature/area-emission-shaping` | ba22d4d | Merged, not built |
| Generate area shaping panels (needs fix/usdlux-normalize-panel-default) | moonray_dcc_plugins `feature/area-emission-panel` | 41137b1 | Merged, not built |
| Expose optional near-normal coat blur on DWA nodes (needs feature/dwa-clearcoat-darkening-nodes) | moonray_dcc_plugins `feature/dwa-coat-refraction-width-nodes` | 720387f | Merged, not built |
| Sample area cones within spread and correct reverse and disk densities (needs feature/area-emission-shaping) | moonray `feature/area-emission-shaping-sampling` | 1237974, 203384d, ba4210d, d022cdd | Merged, not built |
| Apply focus tint to shaped area emission (needs feature/area-emission-shaping-sampling) | moonray `feature/area-focus-tint` | 6e9eb4d | Merged, not built |
| Map UsdLux focus tint on supported lights (needs feature/area-emission-shaping) | hdMoonray `feature/area-focus-tint` | 9a6ad46 | Merged, not built |
| Drag Spread on Solaris area lights (needs feature/area-emission-panel) | moonray_dcc_plugins `feature/solaris-spread-handle` | b131dcc | Merged, not built |
| Generate area focus tint panels (needs feature/solaris-spread-handle) | moonray_dcc_plugins `feature/area-focus-tint-panel` | 28c2acc | Merged, not built |
| Reduce spread guide redraw time (needs feature/solaris-spread-handle) | moonray_dcc_plugins `perf/solaris-spread-guide` | b98dc79 | Merged, not built |
| Avoid duplicate metal absorption under bending coats (needs feature/dwa-coat-refraction-width) | moonshine `fix/dwa-bent-metal-loss` | 8c57a49 | Merged, not built |
| Use one IOR-based roughening toggle on entry (needs fix/dwa-bent-metal-loss) | moonshine `fix/dwa-single-coat-width` | 596d4ec | Merged, not built |
| Group ISPC attribute ternaries (needs fix/dwa-single-coat-width) | moonshine `fix/dwa-attribute-precedence` | 12ff349 | Merged, not built |
| Regenerate single-toggle coat panels (needs feature/dwa-coat-refraction-width-nodes) | moonray_dcc_plugins `fix/dwa-single-coat-width-nodes` | 83b33d2 | Merged, not built |
| Accept signed Long input widths | hdMoonray `fix/long-long-values` | bc363d6 | Merged, not built |
| Compose nested light transforms and retire detached copies | hdMoonray `fix/nested-light-instances` | 73f8b42 | Merged, not built |
| Restore attributes when Hydra overrides lose values | hdMoonray `fix/empty-override-values` | 0670e91 | Merged, not built |
| Guard missing RenderVar backing pixels | scene_rdl2 `fix/absent-aux-buffer` | f6822a2 | Merged, not built |
| Return terminal failures through husk render stats | hdMoonray `fix/husk-failure-status` | d37bbbb | Merged, not built |
| Handle empty Hydra arrays | hdMoonray `fix/empty-attribute-arrays` | 7fd8808 | Merged, not built |
| Reject invalid render buffer dimensions | hdMoonray `fix/invalid-buffer-size` | d9bbebf | Merged, not built |
| Hide and restore procedural classes | hdMoonray `fix/removed-procedural-class` | 1fb33aa | Merged, not built |
| Resolve path-only AOV bindings | hdMoonray `fix/path-aov-binding` | 31100f6 | Merged, not built |
| Refresh changed AOV bindings per buffer | hdMoonray `fix/rebind-aov` | 7cb7f12 | Merged, not built |
| Reject incomplete frame decodes | hdMoonray `fix/rejected-frame` | ecd30f5 | Merged, not built |
| Clean up failed local session startup | arras4_core `fix/failed-local-start` | d642e1a | Merged, not built |
| Publish local session mode before worker startup | arras4_core `fix/client-session-mode` | 75afedc | Merged, not built |
| Contain worker exceptions and allow callback removal | arras4_core `fix/client-delivery-errors` | de66863 | Merged, not built |
| Bound coordinator reporting during shutdown | arras4_core `fix/disconnect-timeout` | 9e364e8 | Merged, not built |
| Use the current assignment API in the rig replacement test | hdMoonray `fix/assignment-test-api` | a874631 | Merged, not built |
| Read Linear bakes per tile and preserve Raw data | moonray `feature/linear-texture-policy` | 7e5daaa from f9dd4a3. Four OCIO tests and scalar and ISPC lane probes passed. | Merged, not built |
| Honour MaterialX file colour metadata by default | hdMoonray `feature/mtlx-authored-color-space` | a18562e from 9628ffd. Tested USD add, edit and clear. Live delegate needs a build. | Merged, not built |
| Apply authored spaces to image, tiled and hex readers | materialx_shaders `feature/mtlx-authored-color-space` | f5cfe3c from 1d1b565. Requires the Linear policy. Retain typed gamma and UV fixes. | Merged, not built |
| Pass source colour space through projection readers | moonshine `feature/projection-source-space` | ec7c11c from 62aa397. Five generated interfaces checked with scalar and ISPC sources. | Merged, not built |
| Declare the light texture source space | scene_rdl2 `feature/light-texture-space` | a8ae9e6 from 4e4a463. Default Auto retains legacy reads. | Merged, not built |
| Convert explicit light texture sources before importance sampling | moonray `feature/light-texture-space` | c4a7072 from f9dd4a3. Requires 7e5daaa and a8ae9e6. Light, cookie and lens syntax checked. | Merged, not built |
| Convert explicit display images before filtering | moonray `feature/display-image-source-space` | 84e2d7f from 7e5daaa. Auto preserves RGB, monochrome is expanded for RGB loads. | Merged, not built |
| Offer Auto, Linear and Raw on MoonRay source inputs | moonray_dcc_plugins `feature/linear-texture-menus` | 5e6ecb7 from feature/area-focus-tint-panel. Seven regenerated HDAs and the Solaris light and camera menus. | Merged, not built |
| Add optional EON diffuse, LTC velvet and measured GGX attenuation | moonray `feature/rough-diffuse-sheen` | 17b3d20 and 2860e09 from 68c3dee. Numerically tested on real lobes. Legacy controls match 90 baseline cases. The lossless common-normal stack with GGX in air returned 0.995535–1.00075. No live renderer test. | Merged, not built |
| Connect the new diffuse and sheen choices to DWA | moonshine `feature/dwa-diffuse-sheen` | 1b2036a and dc19468 from fix/dwa-single-coat-width (596d4ec). Both choices default off. Source only for DWA integration. The GGX correction excludes refracting coats. | Merged, not built |
| Refresh Solaris nodes for EON and LTC sheen | moonray_dcc_plugins `feature/dwa-diffuse-sheen-nodes` | fd3adfc from fix/dwa-single-coat-width-nodes (83b33d2). Eight definition inventories checked against generated metadata in scratch. Live node edits need the build. | Merged, not built |
| Calibrate finite random walks in millimetres | moonray `feature/controlled-subsurface` | bec7065, 0cc5e7a and 6ce8d26 from fix/overlapping-random-walk-sss (05b8c9b). Numerically tested. Maximum half-space inversion error 0.0005 across 2916 cases. Controlled walks use one extinction, HG and a normalized diffuse exit. Residual energy at the 4096-event limit is returned locally. No live mesh test. | Merged, not built |
| Add artist and physical inputs to DWA random walks | moonshine `feature/dwa-sss-controls` | 493c333 from feature/dwa-diffuse-sheen (dc19468). Legacy remains default. Artist uses apparent diffuse albedo, physical uses single-scatter albedo. RGB distance is in mm. DWA integration source only. | Merged, not built |
| Expose the controlled random walk on four Houdini materials | moonray_dcc_plugins `feature/dwa-sss-nodes` | 368b8d5 from feature/dwa-diffuse-sheen-nodes (fd3adfc). Base, Skin, Solid Dielectric and Toon regenerated in scratch. Control inventories and legacy defaults verified. Live edits need the build. | Merged, not built |
| Sum internal returns for smooth coated diffuse | moonray `feature/polished-pigment` | 73b3480 from 2860e09. Numerically tested scalar and ISPC. White error 1.38e-5, walk delta below 0.00046. Standalone kernel regression and 180 unchanged lobe rows. Air only. | Merged, not built |
| Route polished pigment on DwaBase | moonshine `feature/dwa-polished-pigment` | 6864bb1 from 493c333. Source only for DSO wiring. Off by default. Smooth bending coat and plain diffuse only, no darkening, stable indices and unchanged normals. Additive mirror avoids a second debit. | Merged, not built |
| Regenerate Solaris DwaBase for polished pigment | moonray_dcc_plugins `feature/dwa-polished-pigment-node` | 9e96f23 from 368b8d5. Houdini 22 inspected false default and show_clearcoat condition. Source only for live rendering. | Merged, not built |
| Pass physical layer response and RGB attenuation to native lobes | moonray `feature/physical-layers` | 6b131e1 from 73b3480. Numerically tested lookup, PDF and mixed lanes. | Merged, not built |
| Add three optional physical layers above DwaBase | moonshine `feature/physical-layers` | 90dd306 from 6864bb1. Numerically tested ten materials. Buried gloss is approximate and directional transport is nonreciprocal. | Merged, not built |
| Expose ordered DwaBase layers in Solaris | moonray_dcc_plugins `feature/physical-layers` | ef08f7d from 9e96f23. Houdini 22 authoring and disconnect tests on 27 inputs. Strict backend test remains on hdMoonray feature/layer-edit-tests pending rebuild. | Merged, not built |
| Evaluate tabulated thin-film Fresnel and rough conductor averages | moonray `feature/film-fresnel` | 9e88bbe from 6b131e1. Numerically tested 65539 mixed lanes and 18 rough lobe cases. | Merged, not built |
| Add measured metals and physical film to DwaBase and layer boundaries | moonshine `feature/dwa-film` | 5f4b5a5 from 90dd306. Requires film-fresnel and local OCIO texture integration. Numerically tested against 1 nm reference. Layer films use fast transport. | Merged, not built |
| Expose physical optics and film thickness in Solaris | moonray_dcc_plugins `feature/dwa-film-node` | 06b9a67 from ef08f7d. Tested USD authoring of 28 texture inputs and preserved nanometres at both stage scales. | Merged, not built |
| Keep shaped spheres and sample fitted rectangular beams as disks | moonray `feature/fixture-beams` | dec13da from 6e9eb4d. Numerically tested on 32 seeds, disk proposal 0.87 SE from the integrated reference. Clipped cones keep the conservative bounds. Renderer confirmation pending. | Merged, not built |
| Add directional LM-63 profiles to rect, disk, sphere and spot lights | moonray `feature/ies-profiles` | 79ee5aa from dec13da. Numerically tested on synthetic A/B/C files and 32 seeds with a disk receiver integral, within 0.87 SE. External TILT files unsupported. No renderer test. | Merged, not built |
| Unify scalar and vector light tree split decisions | moonray `fix/light-tree-splitting` | cc14018 from 3172888. Numerically tested on 36085 inputs and three 24-seed equal-time harness scenes. Angular rule won many and unequal, lost few. Vector noise patterns can change. | Merged, not built |
| Map opt-in fixture geometry, photometry and temperature in Hydra | hdMoonray `feature/fixture-lights` | 074ee56 from 1dd846c. Numerically tested Planck RGB against Houdini USD. Karma 22 measured separately. Hydra sync CTest source only pending build. | Merged, not built |
| Expose fixture shaping, IES and physical temperature in Solaris | moonray_dcc_plugins `feature/fixture-panels` | 043be38 from 702a20b. Numerically tested Light LOP create, edit and removal under Houdini 22 using generated dialogs. Viewport and renderer checks pending. | Merged, not built |
| Reuse prepared layer frames and equal channel walks | moonshine `perf/layer-walk-setup` | 63cfa3f from 2518bf9. Numerically tested. Unequal scattering setup 8.71 to 5.71 ms. Saved outputs identical. | Merged, not built |
| Reduce absorbing film root cost | moonshine `perf/film-roots` | bcde0d9 from 63cfa3f. Numerically tested. Measured metal setup 1.106 to 0.589 ms, spectral sweep unchanged. | Merged, not built |
| Reload same-path photometry on resource invalidation | moonray `fix/ies-resource-refresh` | c371c17 from 00dbc9f. Numerically tested with replacement, failure, retry and disable. Live frame pending. | Merged, not built |
| Retire stale AOVs and update fallback lights consistently | hdMoonray `fix/fixture-lifecycle-audit` | d92d82b from 8ab3646. Numerically tested against proxy classes. Native config changes warn and await delegate recreation. | Merged, not built |
| Exercise strict layer binding and deletion checks | hdMoonray `feature/layer-edit-tests` | 8605efb from 79acfd0. Numerically tested on fresh DwaBase proxy with the current delegate. | Merged, not built |
| Retire local session children safely on failure and shutdown | arras4_core `fix/local-session-retirement` | a5aa825 from e8f9af4. Numerically tested 201 reconnects plus active, abandoned and invalid registration shutdown. | Merged, not built |
| Close rectangular lights and portals sampled by solid angle | moonray `feature/rect-solid-angle-sampling` | `9ad7196` | Merged, not built |
| Flake and thread fuzz (SGGX, SpongeCake), off by default | moonray `feature/microflake-fuzz`, moonshine `feature/microflake-fuzz`, moonray_dcc_plugins `feature/microflake-fuzz-nodes` | `82ab105`, `246c503`, `e7dc56a` | Merged, not built |
| Porous diffuse (VMF Diffuse with an energy conserving tail), off by default | moonray and moonshine `feature/porous-diffuse`, moonray_dcc_plugins `feature/porous-diffuse-nodes` | `cde670d`, `a0f9d51`, `91d2065` | Merged, not built |
| Hex tiling in the triplanar color and normal maps, off by default, and the swap ST angle fix | moonshine `feature/triplanar-hex-tiling`, moonray_dcc_plugins `feature/triplanar-hex-tiling-nodes` | `61f239f`, `13e172d` | Merged, not built |
| Normal maps use authored tangents and follow rotated and mirrored textures. Changes scenes with rotated or mirrored normal maps, or reversed normals | moonray, moonshine, materialx_shaders and hdMoonray `feature/normal-map-tangents` | `3375be2`, `f44182c`, `192876f`, `6992443` | Merged, not built |
| Dwa materials: `microfacet_normals` for strong relief and a `directional` normal AA strategy fed by the new NormalVarianceMap. CombineNormalMap can add slopes. All off by default | moonray and moonshine `feature/bump-shading`, moonray_dcc_plugins `feature/bump-shading-nodes` | `f0ce56f`, `919a802`, `deba8c8`, `30808a7`, `bc73562`, `51f460c`, `b03297b` | Merged, not built. Lobes and maps numerically tested, material wiring only compile-checked |
| Dwa materials: `clearcoat_internal_reflections` keeps the light a bending clearcoat reflects back onto metal and specular layers. Off by default. `clearcoat_roughening` now follows the viewing angle | moonray and moonshine `feature/coat-returns`, moonray_dcc_plugins `feature/coat-returns-nodes` | `aeac5ed`, `53c1e50`, `2c198ce`, `8b1d431` | Merged, not built. Lobe numerically tested, material wiring only compile-checked |
| DwaTwoSided and DwaColorCorrect compile again after the film change | moonshine `fix/film-overrides` | `82aa7fe` | Merged, not built. Compile-checked |
| Polygon meshes displace along their smooth normals, which closes the cracks at polygon corners. Vector displacement on instances no longer changes with the camera. Changes how existing displaced polygon meshes look | moonray `fix/mesh-displacement-direction` | Measured in the installed renderer with a scratch geometry library. Scenes without displacement are pixel identical. Instance error with a rolled camera 3.64 to 0.00 degrees | Merged, not built |
| `autobump` on every displacement shader shades relief finer than the mesh. Off by default | scene_rdl2 and moonray `feature/autobump`, moonray_dcc_plugins `feature/autobump-nodes` | Measured the same way: normal error 13.0 to 2.5 degrees on quads, 12.4 to 1.9 on subdivision, about 40 percent more render time with the object filling the frame. Instances, flipped meshes, no UVs, motion blur and random walk checked. The call sites in pbr and the switch itself are compile checked only | Merged, not built |
| Dense random walks lost about half their light in meter scenes, because the start offset was too small for a float | moonray `fix/dense-walk-start` | Rendered with the installed MoonRay and a scratch build of pbr. A 1.5 mm distance in meter units was 50 percent dark and is now within noise of a brute force reference. Legacy walks are pixel identical | Merged, not built |
| Color and density maps inside random walk materials, for veins and pigment. Artist and physical walk inputs only. Defaults are uniform | moonray and moonshine `feature/walk-interior`, moonray_dcc_plugins `feature/walk-interior-nodes` | Rendered the same way, scalar and vector. Within 0.7 percent of an independent reference with varying color, density and anisotropy. White returns 1.00. All Dwa materials compile. The material inputs and layered blending are compile checked only | Merged, not built |
| Metal shadow fixes against Embree: points, quadrics, moving instances, motion blurred curves and shadow receiver sets were wrong, and the code no longer compiled. Round bezier and bspline curves fall back to the CPU. Affects XPU mode only, included by default in Houdini 22 (`MOONRAY_USE_METAL=ON`) | moonray `fix/metal-occlusion` | Measured in the installed renderer with a scratch rt library, every shadow ray compared with Embree: 1 in 7,000 to 1 in 23,000 differ, flat and linear curves 0.1 to 3 percent | Merged, not built |
| Restore scene scale when buffered settings are removed | hdMoonray `fix/buffered-scene-scale-removal` | b1c5033 from 0925259. Numerically tested in Houdini 22 standalone delegate for edit, block, reset, deletion, host and stage fallback. Installed RDL defaults to 1, checkout to 0.01. | Merged, not built |
| Route failed Metal shadow batches to CPU without consuming GPU results | moonray `fix/metal-batch-fallback` | 466eac0 from d2523e0. Numerically tested 98,317 entries through extracted queue with forced failure, partial, reset and drain. Integrated GPU failure needs rebuilt PBR. | Merged, not built |
| Refresh cached normalized light flux on scale changes | moonray `fix/scene-scale-light-refresh` | bb323e3 from d2523e0. Source only. Scene preFrame invalidates light and filter caches for changed scene scale. Live comparison pending. | Merged, not built |
| Size shared Metal shadow queues to 32,768 and report storage | moonray `feature/metal-shared-queues` | 5a1bf46 from 466eac0. Measured in a running renderer with scratch RT. Four workers need 2.125 MiB for rays and flags, down from 17 MiB. | Merged, not built |
| Metal 4 queue, residency and reusable command storage | moonray `feature/metal-4` | f0024d3 from 5a1bf46. Measured in a running renderer on M2, preserving the 3.1 shader. 25 scene variants, four CPU fallbacks. Moving flat Bézier disagreement reached 2.99%. | Merged, not built |
| Overlap dispatch with an adaptive Embree suffix | moonray `feature/metal-overlap` | 9506a35 from f0024d3. Measured in a running renderer. Mixed timing results. No additional handle lifetime. | Merged, not built |
| Reuse device, pipeline and queues on asynchronous geometry refresh | moonray `feature/metal-scene-updates` | 795fd28 and 4956a51 from 9506a35. Use this tip for all experiments and corrections. Repeated scratch rebuilds returned in 0.11–0.24 ms initially, 22–36 ms when superseded. No selective refit yet. | Merged, not built |
| Closest-hit probe and wavefront design | Local batch 30 evidence | Numerically tested distances from 98,304 captured rays. Production blocked on visibility, instance and shading metadata. Wavefront plan only in METAL.md. | No production change |
| Correct the vector adaptive sampling comment | moonray `fix/adaptive-vector-comment` | 8f96d6a from 752978c. Source only, syntax checked. Installed scalar and vector both measured near 20 samples per pixel on the adaptive kit scene. | Merged, not built |
| Reuse RGB reflectance samples for coated layers | moonshine `perf/film-layer-rgb-samples` | 4bf7f1f from 2e12bb2. Numerically tested. Fast three-layer setup with one film took 33–38% less time. Identical output tables. No-film control cost 1.9% more in the same microbenchmark. No frame gain claimed. | Merged, not built |
| Clarify adaptive controls on Solaris Render Settings | moonray_dcc_plugins `docs/houdini-adaptive-sampling-help` | 8cb312a from 63eb76d. Numerically tested with Houdini 22.0.508. Generated panel, authoring, editing, removing, resetting and deleting. Defaults unchanged. | Merged, not built |
| Preroll frames below zero no longer read outside the time sample table and crash | moonray `fix/sample-partition-negative-frames` | 37a1b83 from 6d15547. Numerically tested. Frames 0 to 2499 are identical, 12 negative and extreme frames pass AddressSanitizer, the old code aborts on them. | Merged, not built |
| Metal XPU shadow defaults and failure handling | moonray `fix/metal-xpu-safety` from 4956a51 | 8eabfcf, 8409e84, ece3b51, ec04d04, 93762e5 merged as 3a06cda. Numerically tested queue fallback. Source only for device failures. Curves use CPU. Metal 4 where supported, split and async off. | Merged, not built |
| Static surface closest hits | moonray `feature/metal-regular-rays` from 3a06cda | f9a3841. Numerically tested. 13 UV and one normal outlier in 229,376 comparisons. No full frame verification. | Committed, not built. Unmerged |
| Motion, quadrics and instances | [Regular rays](fork-notes/batch-32/fields/README.md) | 90dde09 and c74ddc4. Fourteen precision exceptions explained. 893e540. 750,435 Metal comparisons passed plus 3,229 retries requested. Complex motion still falls back. | Unmerged for Claude. Matched build needed for pictures |
| Standalone shading | [Batch 32](fork-notes/batch-32/REPORT.md) | Numerically tested. ISPC faster end to end on all seven sizes. | No integration |
| Resident path on M2 | [Prototype and tables](fork-notes/batch-32/resident/README.md) | Three scene means within two paired SE. Queue 1.99–2.34× faster at matched noise. Small white furnace discrepancy. | Standalone only. Next real geometry and production lights. |
| MoonRay Atmosphere node, time limit and snapshots on the MoonRay node | moonray_dcc_plugins `feature/atmosphere-node` from 9e8d994 | 18ef361 and c4f610c, merged as 1425f5d. Tested in visible Houdini windows. | Installed 31 December 2026 |
| Fast GPU start, even fog on the GPU, fog handles | moonray and hdMoonray `feature/gpu-start-and-fog`, moonray_dcc_plugins `feature/fog-handles` | moonray 731c16e, hdMoonray b64b0e8, moonray_dcc_plugins 01009d4. Compared with the CPU in husk, and an artist session in a visible window on GPU (Metal). | Installed 31 December 2026 |
| **UNFINISHED:** light temperature as in Karma, Light Sampling disabled for native Metal | hdMoonray and moonray_dcc_plugins `feature/karma-light-temperature`, superproject `wip/karma-light-temperature` | hdMoonray aaad66c, moonray_dcc_plugins dc8fc0d and 44a5169 | **Not built, rendered, installed or merged.** [How to finish](fork-notes/UNFINISHED.md) |

Changes made while porting stage 1:

- `shmFbDump` had the same half-float bug and is fixed too.
- The float part of the integer fix is shorter: its range check could never fail, and it called a function upstream removed.
- The logging fix sits on upstream's newer Boost code.
- `afe804d` is split into the signing path and the warning flag.

Checks so far, none of which replace a build:

- All 39 hdMoonray source files pass a compiler syntax check against the Houdini 22.0.508 headers, in C++17. The three unit tests do too, but have not been run.
- The Houdini 22 build profile configures against the real Houdini 22.0.508. Only the configure step was run.
- The build system's own 92 tests pass. Four CI workflow tests fail, because the studio's CI file does not list the Houdini 22 profile. I left that file as upstream has it; `9c8384a` has a version that lists it, for a future PR.

Upstream's documentation and CI files are unchanged. This file is the only document added.

Not ported, on purpose:

- **Python 3.13 startup hook** (`1081be1`, dcc_plugins #8). Houdini 22 has its own version of the function it replaces, and the hook would remove Houdini's "Husk" parameter folder. My later `a3f26e8` had already stopped installing it. Kept on `dropped/python313-startup-hook`.
- **Python framework lookup** (`7e5764f`, scene_rdl2 #26). The build profile now handles this for every tool.
- **Skipping zero displacement** (part of `f40147f`). In Houdini 22 the mesh is not told when displacement is turned up from zero, so the edit could be missed in IPR.
- **`primvars:st` names and empty UV guard** (`deab184`). Hydra passes primvar names without the prefix, and MoonRay already ignores an empty UV list.
- **Skipping mismatched primitive data** (`263f4c4`, moonray #16). The release already handles it safely by truncating, with a warning.
- **Float defaults** (`6f167d8`). `10` and `10.0` are the same value.
- **Fresnel test** (`e58cc78`). Only a test, no fix.
- **Motion-sampled points** (`025118b`). Upstream has the same fix; only the test was ported.

The signed Long conversion gap was addressed in batch 2. See Progress above.

## How the branches work

- `mac-houdini22` is the main line, in this repo and in every submodule. It starts at v2026.51.0.
- Each topic has its own branch in its own repo, started from the release commit. It contains only that topic, so it can become a PR as it is.
- A finished topic is merged into `mac-houdini22`, followed by one commit here that moves the pin.
- This file lives only on `mac-houdini22` and never goes into a PR.

- Base: tag `v2026.51.0` (`b123489`, released 2026-12-18), the newest release.
- Upstream `main` is also merged, up to `4d9c3df` (2026-12-23). It adds a CI disk-space fix and a newer `moonray_sdr_plugins`.
- Source of my work: `test/houdini22-clean-build` (`aa4182d`, PR openmoonray#276) and the older `Moonray-Houdini21-macOS` (PR openmoonray#228) with its `h20.5-*` / `h21-*` submodule branches.

Status words used below:

| Word | Meaning |
|---|---|
| **Keep** | Still needed; port it |
| **Upstream** | The release already has it |
| **Superseded** | Replaced by later work of mine or by a different upstream solution |
| **Noise** | Debugging, reverts, or commits that only move submodule pins |
| **Unsure** | Needs a decision or a test |

---

## 1. Main points

1. **Most of the H22 work is still needed.** The largest pieces are colour management, the Houdini nodes and the render-update fixes in hdMoonray.
2. **The new build system does not support Houdini 22.** `building/cmake/Houdini.cmake` accepts only Houdini 21.0, Python 3.11 and the CY2025 profile. The old macOS build files were deleted upstream, so that work has to be rewritten as a Houdini 22 profile, not merged.
3. **The upstream crash fix covers half of my AOV buffer fix.** The other half is hdMoonray#26, which is still needed.
4. **The main cause of "IPR stops updating" is still in the release.** So is the blocking network logging that stalled Arras.
5. **PR openmoonray#276 cannot be checked out by anyone else.** It pins scene_rdl2 `d57e500`, which exists only on this Mac.
6. **The Houdini version the installed MoonRay was built for is gone.** Only 22.0.508 is installed. The `hd_moonray` plugin and `libhydramoonray` list library paths in 22.0.440, and `hdMoonrayAdapters` lists 22.0.408. I have not tested whether the installed build still loads.

---

## 2. Safety

### Commits that exist only on this Mac

| Repo | Commit | What it is |
|---|---|---|
| scene_rdl2 | `d57e500` | Scene scale default 0.01 → 1.0. Pinned by PR #276 |
| moonray_gui | `cdde7ca` | GUI build off by default. No fork of this repo exists |
| super, hdMoonray, dcc_plugins, materialx_shaders | `backup/pre-dco-*-20260921` | Old copies without sign-off. File contents identical to the current branches |
| several | reflog-only commits | Replaced versions of rewritten commits |

arras4_core `6e6d6ce`, `8f2f663`, `91da600` and the four mcrt_computation commits looked local but are on the fork.

### Backup

`/Applications/MoonRay/backup/pre-v2026.51.0-20261226/` (205 MB): 21 git bundles including reflogs, plus ref lists and submodule pins. All 21 pass `git bundle verify`. Four were test-restored and the Mac-only commits were recovered.

It is on the same disk as the originals, so it does not protect against disk failure.

### Suggested backup pushes (not done, need my OK)

| Repo | Commit | Suggested branch on my fork |
|---|---|---|
| scene_rdl2 | `d57e500` | `backup/scene-scale-default` |
| moonray_gui | `cdde7ca` | `backup/gui-off-by-default` (needs a fork created first) |

The pre-DCO branches do not need pushing.

---

## 3. Real merge conflicts

Checked with in-memory trial merges.

| Repo | Conflicts | How to resolve |
|---|---|---|
| openmoonray | **17** (an earlier check wrongly said 0) | 8 are submodule pins. 9 are files upstream deleted and I changed. Rewrite for the new build system |
| moonray | 1, `BasicTexture.cc` | Keep upstream's include change, add my logging include |
| scene_rdl2 | 0 | |
| moonshine | 0 | |
| arras4_core | 1, `UdpSyslog_boost.h` | Take upstream's Boost code, re-add non-blocking send |
| hdMoonray | 8 | By hand, see section 6 |
| materialx_shaders | 26 | Take upstream. It fixes the same calls with `scene_rdl2::math::`. Then re-apply two small changes |
| moonray_sdr_plugins | 9 | Take upstream. It covers the same USD change and also keeps older USD working |
| moonray_dcc_plugins | 122: 120 HDAs, `README.md`, `update_hdas.py` | Only `README.md` and one CMake file in practice. The release's HDAs match the ones my commits started from, so mine apply as they are |

**A clean merge is not proof of correctness.** moonray's `UsdUVTexture.cc` merges without conflict, but upstream added about 120 lines (ray derivatives) next to my colour code. It needs a careful read.

---

## 4. Inventory by repo

The H22 stack exists twice in git: once before the sign-off rewrite and once after. Both copies have the same contents. Only the current hashes are listed; the older twins are **Superseded**.

### moonray

| Commit | What it does | Status |
|---|---|---|
| `a536214` / `dc664c4` / `f030bea` | Fixes half-float conversion in `RenderOutputWriter.cc` on Apple Silicon. The release writes 16 bytes into a 4-byte value | **Keep** (#36) |
| `9343b32` / `78c4a95` | Removes one obsolete compiler warning flag. The title "USD 26 and oneTBB compatibility" is misleading | **Keep**, cleanup (#38) |
| `2aea790` / `a395b45` | `std::atomic` in the Metal map | **Upstream** (`df74102`, #37) |
| `09665be` | OCIO texture colour management, with tests | **Keep** |
| `e403e80`, `67ae54f` | Earlier OCIO versions | **Superseded** by `09665be` |
| `e58cc78` | Unit test for dielectric Fresnel energy | **Unsure**: optional extra, not in the H22 stack |
| `263f4c4` | Skips primitive data whose count matches no rate, instead of guessing | **Unsure** (#16): changes behaviour, not in the H22 stack |

### scene_rdl2

| Commit | What it does | Status |
|---|---|---|
| `f0185fa` / `346494e` / `e8baaa6` | Same half-float fix in `PackTiles.cc` | **Keep** (#25) |
| (new) | The same bug is in `cmd/mcrt_cmd/shmFbDump/main.cc:27`, which I never fixed | **Keep**, add to #25 |
| `afe804d` | Correct path when signing `rdl2_ispc_util`, plus the warning flag cleanup | **Keep**, split in two |
| `7e5764f` | Lets build tools find Houdini's Python framework | **Superseded** (#26) by the build profile |
| `d57e500` / `b7aa377` | Scene scale default 0.01 → 1.0 | **Superseded** by stage units, see section 7 |
| `729d874` | Python version text for Houdini 20.5 | **Superseded** (#16) |

### arras4_core

| Commit | What it does | Status |
|---|---|---|
| `91da600` / `54b3a7e` | Network logging can no longer block rendering | **Keep** (#11) |
| `8f2f663` | First attempt: only avoided an abort on send errors | **Superseded** by `91da600` |
| `6e6d6ce` | Newer Boost networking API | **Upstream** (`4559a5f`) |

### mcrt_computation

| Commit | What it does | Status |
|---|---|---|
| `74e393f`, `6c19ac5`, `9e554c2`, `6ca1617` | Update-queue logging and an experiment, both reverted. Net change is zero | **Noise** |

### hdMoonray: current H22 stack

| Commit | What it does | Status |
|---|---|---|
| `9c367ab` (also `0db9374`, `cea4442`) | Accepts 64-bit integers from Houdini and checks their range | **Keep** (#4) |
| `9240ba7` | Keeps the Solaris viewport live instead of rendering once | **Keep** (#17) |
| `78a7dbd` | Houdini light filters | **Keep** (#27, already rebased) |
| `6b817a0` and variants | AOV buffer allocation | **Keep** as #26, the reduced version |
| `46ae29a` | Restarts convergence after edits and refreshes light assignments | **Keep**, split in two |
| `62a9c95` | At least six fixes in one commit | **Keep**, split (section 6) |
| `83cc689` | Uses the stage's units for scene scale | **Keep** |
| `513a33d` | OCIO for Hydra colours | **Keep**. The hard-coded 22.0.440 path must become a setting |
| `025118b` | Motion-sampled points on timeline changes | **Upstream** (`98dc130`). My test is an optional extra |
| `e9d5937` | USD 26 renderer plugin API | **Upstream** |
| `457a8cd` | C++20 fixes | **Upstream** in effect |
| `10c1e23` | Moves documentation | **Superseded** |
| `c32b412`, `e1ad892`, `3ea73db`, `993ea59`, `d2c993d`, `6914de1`, `dc498e9`, `c3fb536`, `fab5f4b` | IPR workarounds, logging and their reverts, 29–30 August | **Noise** |

### hdMoonray: older H20.5 / H21 work

| Commit | What it does | Status |
|---|---|---|
| `77a673e` | H20.5 build, primitive type aliases (including `DomeLight_1`), primvar changes | **Superseded** mostly (#8). **Unsure**: the release has no `DomeLight_1` alias |
| `d85ec55` | Lets authored subdivision settings win over the automatic ones | **Unsure**: the release does this for resolution and adaptive error only, not `is_subd` or `subd_scheme` |
| `24bac7e` | Accepts 64-bit integers for float settings | **Keep**: `9c367ab` only fixed integer settings. Same small PR |
| `65e457b`, `4396439`, `27201a4`, `f5331a8` | Shaped USD lights become SpotLights | **Upstream** |
| `2ec7848`, `ad9442d` | Light filter lifecycle and links | **Upstream** |
| `636c69f` | Light filter exposure and adapter | **Superseded** by #27; confirm in the light filter test |
| `f3d66dc` | Expands light filter ramps to the number of authored points | **Unsure**: the H22 version only uses the default length, so ramps with extra points may regress |
| `2eb0808`, `2909d44`, `4234f27` | Beauty and AOV output for the USD Render ROP | **Superseded** by `62a9c95` and #26 |
| `c7bbd30`, `34d2d7e`, `95175df` | Earlier OCIO work | **Superseded** by `513a33d`. `34d2d7e` also skips deleting the renderer, which hides a crash by leaking. Do not port that |
| `f40147f` | Displacement and subdivision fixes | **Unsure**: upstream `35fabd3` targets the same binding problem. Single-value array handling is not upstream |
| `deab184` | Namespaced UV names and a guard for empty UVs | **Unsure**: not upstream, not in H22 |
| `89cadc9` | H21 USD alignment | **Superseded** |
| `82a80fb`, `2a52294`, `85f5f75`, `aa61f76`, `557e618`, `ccab930` | April experiments converting MaterialX surfaces and tiled images into MoonRay materials. Unfinished: messages include "tiling-not-working" and "not-working-still" | **Noise**, kept in the backup |
| `8d1ded4`, `688868e`, `8d15dc0`, `e9499af`, `f371e9a` | Documentation of the H20.5 state | **Superseded** |

### moonshine, moonshine_usd

| Commit | What it does | Status |
|---|---|---|
| moonshine `00a958f` | Passes each texture's colour space through | **Keep** |
| moonshine `5bec7a4`, `ee3c84c` | Earlier OCIO versions | **Superseded** |
| moonshine `c28fe13` / `1a6ad00` | C++20 fix in DwaBase | **Upstream** (#8) |
| moonshine_usd `495000e`, `071c2bc` | H20.5 comments, and removal of an old include | **Superseded** (#4) |

### materialx_shaders

| Commit | What it does | Status |
|---|---|---|
| `7285eff` | OCIO for MaterialX textures | **Keep** |
| `106d617` | Fixes library lookup on macOS. The release still uses the Linux-only `$ORIGIN`. The title mentions shader definitions, but it only changes library paths | **Keep** |
| `eec5e28`, `6f7666d`, `7d38d8f` | Math function and linker fixes | **Superseded** by upstream (#2). Check one leftover: calling the Python script through the configured Python |

Upstream now leaves `BUILD_MATERIALX_SHADERS` **off** by default. The Houdini 22 profile turns it on.

### moonray_sdr_plugins

| Commit | What it does | Status |
|---|---|---|
| `d063076` / `a53ef93` | USD 26.05 shader registry port | **Superseded** by `701586b` and `bd8a0d2` (#6) |
| part of `d063076`, `5d104e7` | Links Houdini's `libpxr_python` | **Unsure**: port only if the build fails without it |
| `643f962`, `3c7f9b6` | H20.5 Python stubs and type metadata | **Superseded** (#4) |

Upstream still lists `ndr` in two `moduleDeps.cpp` files, and Houdini 22 has no `ndr` library. My port removed those lines. This is a possible small upstream PR.

### moonray_dcc_plugins: current H22 stack

| Commit | What it does | Status |
|---|---|---|
| `4682bd1` | HDA generation with USD 26 | **Keep** (#7), compare with upstream's own edit |
| `1081be1` | Startup hook for Python 3.13 | **Dropped** (#8), see Progress |
| `a3f26e8`, `a7e72df`, `73c2187` | Native material builder | **Keep** (#9), combine |
| `3d542dc` | Spotlight controls | **Keep** (#10) |
| `3a01503` | Nine light filter HDAs | **Keep** (#6) |
| `70da0d3`, `505798c` | Correct node outputs: script changes plus 120 HDAs each | **Keep**, HDAs included |
| `09c4242` | Node validation script | **Keep**, with the outputs change |
| `699d0bf` | Colour space menus | **Keep**, with colour management |
| `fe2a90b` | RenderVars node | **Keep** |
| `711d7da`, `ff68857` | Documentation | **Keep** (#11), put with the feature described |
| `ed0e2c3` | Scene scale default of 1.0 in the UI | **Keep**, with stage units |

### moonray_dcc_plugins: older H20.5 / H21 work

| Commit | What it does | Status |
|---|---|---|
| `c92d89a` "init" | Bulk regeneration of all HDAs, plus stray `.DS_Store` files | **Superseded** |
| `4ad28a6`, `952eea3` | Regenerated HDAs and the first material builder | **Superseded** (#3) |
| `12bc2f4` | Restores a Python 3.9 folder dropped by mistake | **Superseded** |
| `0111d46`, `cbbf504` | Python 3.11 startup hook for Houdini 21 | **Superseded** |
| `9cfd73f`, `dbf22fa`, `b01d7e0`, `9bf4945` | Dome light and spotlight UI | **Superseded** by `3d542dc`; compare the dome light part |
| `f97e96f`, `ff3f904`, `0eab698`, `5aff92a`, `cff423d` | Steps in exposing light filters and ramps | **Superseded** by `3a01503`; compare the ramp controls |
| `37d0ef8`, `ece65c7` | Earlier colour controls | **Superseded** by `699d0bf` |
| `78ca757` | Subdivision controls in the geometry UI | **Unsure**: the release already has subdivision settings in that file; compare |
| `6f167d8` | Float defaults in the settings UI | **Unsure**: small, compare |
| `b12bd04` | Camera controls (186 lines) | **Unsure**: not in H22 |
| `8c995f8`, `5f96be9`, `68d7bc5`, `6cd0361`, `6890b91`, `e919e16`, `d066388`, `2a88d6e`, `e1980e5`, `467fcff`, `e2a56b6`, `03c8186`, `c0269b6`, `7364f54` | **MoonRay Render Settings node** and its fixes, including two "timedependency" commits that stop the node from marking static scenes as animated | **Unsure**: a complete feature that was never brought to H22 |

### Small repos

| Commit | What it does | Status |
|---|---|---|
| cmake_modules `a570357` | Boost version 1.82 | **Superseded** (#1). The new profiles set 1.88; confirm the old value is not used |
| render_profile_viewer `5b183d4` | Python version text | **Superseded** (#3) |
| moonray_gui `cdde7ca` | GUI off by default | **Superseded**: the new recipe sets `BUILD_QT_APPS=OFF` |

### openmoonray (super-repo)

| Commits | What they do | Status |
|---|---|---|
| `80dffdb`, `0591bd3` | OCIO pins, `docs/houdini-color-management.md`, OCIO lookup in the setup script | **Keep** the lookup. The document is not ported |
| `11c63bf`, `942bf38`, `fc694da`, `cda2718`, `f39e146`, `75eead4`, `d1fb025`, `35ef919`, `92d128d` | Houdini 22 toolchain, dependency versions, Python paths | **Superseded** as code. Requirements go into the new H22 profile |
| `98a0208`, `a39b768`, `4bf7b90`, `da274bc` | `Houdini22_build_notes.md` | **Keep** the findings, rewrite the build steps |
| `aa4182d`, `1d53b86`, `e22b02a`, `4c909c3`, `0b3942b`, `9010cbf`, `5dc6717`, `26f64ce` | Pins for the features above | **Noise** |
| `5b038bc`, `8a947de`, `ff44700`, `d855666`, `8bebbad`, `85dbf3a`, `f3135f6`, `f49fd8c`, `26c0bed`, `9f64bc3`, `962d63f`, `d2e03ba`, `d5ce80e`, `daa7bc1` | Pins for the features above | **Noise** |
| `1f27201`, `d8e2f20`, `e20cfa7`, `3cae76c`, `e80122b`, `c393320`, `445d726`, `6f00ac9`, `42747e2` | Pins for the IPR debugging | **Noise** |
| `9ee3070` | Fresnel audit document | **Unsure**: belongs with `e58cc78` |
| `63570f0`, `63298dc`, `aefd23b`, `9ee53f2`, `a2216e1`, `f18e671`, `cc25a18`, `4b9bb50`, `74a5cef` | H20.5 / H21 build and setup-script fixes | **Superseded** by the new build system |
| `1a299f5`, `e43cc0b`, `179ea83`, `202fbaf` | H20.5 / H21 documentation | **Superseded** |
| `7d241b1`, `2e0e09b`, `55e5e6b`, `6878c2e` and the other June "Pin", "Checkpoint" and "Update ... pin" commits | Pins for the older branches | **Noise** |

---

## 5. Existing PRs

Nothing gets closed or commented on without my OK.

| PR | Proposal |
|---|---|
| hdMoonray #26, #27 | Keep. Already rebased; both merge cleanly |
| hdMoonray #16, #18 | Close, replaced by #26 and #27 |
| hdMoonray #4 | Refresh with `9c367ab` and `24bac7e` |
| hdMoonray #17 | Refresh on the release |
| hdMoonray #15, #8 | Close: upstream or superseded |
| moonray #36, #38 | Refresh |
| moonray #37 | Close: upstream |
| moonray #16 | Decide |
| scene_rdl2 #25 | Refresh and add `shmFbDump` |
| scene_rdl2 #26 | Refresh with the signing path only |
| scene_rdl2 #16 | Close |
| arras4_core #11 | Refresh |
| dcc_plugins #6, #7, #9, #10, #11 | Refresh on `1f90953` |
| dcc_plugins #8 | Close: not needed with Houdini 22 |
| dcc_plugins #3 | Close |
| materialx_shaders #2 | Close; new small PR for `106d617` |
| sdr_plugins #4, #6 | Close; possible new PR for the leftover `ndr` lines |
| moonshine_usd #4, render_profile_viewer #3, cmake_modules #1 | Close |
| openmoonray #276 | Keep until replaced, then close |
| openmoonray #228, #272, #273, #274, #277, #278, #279 | Close: superseded by the new build system or by submodule PRs |
| moonshine #8 | Already closed |

---

## 6. Lifecycle issues

### Evidence: read directly from the release code (not run)

| Problem | State in v2026.51.0 | What fixes it |
|---|---|---|
| Solaris viewport renders once, then ignores edits | **Still there.** An active RenderSettings prim uses the one-shot path. The release checks only `houdini:interactive`; Houdini 22 also has `houdini:viewport` (present in 22.0.508) | `9240ba7` |
| Rendering stalls while logging | **Still there.** Network logging blocks and retries | `91da600` |
| Resized AOV buffer can stay black | **Half fixed.** The buffer is now reallocated, but the "nothing changed" counter is not reset | hdMoonray#26 |
| Crash from late buffer allocation | **Fixed** upstream (`02ae5f4`), related to my #16 | Nothing |
| Viewport reports "finished" while an edit is waiting | **Still there** | `46ae29a` |
| Batch render waits forever if the renderer stops | **Still there.** The wait loop never sees the stop | part of `62a9c95` |
| Extra restarts from redundant material bindings | **Fixed** upstream (HDM-424) | My ports must not bring back `_clearBinding` |
| Points wrong when scrubbing the timeline | **Fixed** upstream (`98dc130`) | Nothing |
| Light edits under native Hydra 2.0 | **At risk.** The release calls the old change tracker on every object. Houdini's USD library contains the error "Calling method on HdChangeTracker that requires emulation" | My guard in the light code |

**What replaced what.** On 29–30 August I tried forced refreshes, full scene reloads, pausing, serialised messages and queue draining. All were reverted once the two real causes were found: blocking logging and the one-shot render path.

### Found while porting stage 4 (by reading the code, not reproduced)

| Problem in the release | Fixed in |
|---|---|
| **Freeze on reconnect.** The old session's message thread was joined while holding a lock that thread needs | `fix/arras-session-lifecycle` |
| **Crash on exit.** Locks and client objects were destroyed while threads could still use them. Likely the cause of "Pure virtual function called" | `fix/arras-session-lifecycle`, arras4_core `fix/client-teardown-order` |
| **Crash on a bad frame.** A decoding error left the message thread, which ends the application | `fix/arras-session-lifecycle` |
| **Endless wait after a failure.** Lost connection, crashed renderer, failed send or no more retries | `fix/arras-session-lifecycle` |
| **Endless relaunch** of a renderer that exits at startup | `fix/arras-session-lifecycle` |
| Denoiser reset to OptiX after a reconnect, which macOS does not have | `fix/arras-session-lifecycle` |
| Execution mode and frame rate changes ignored until the next scene edit | `fix/arras-session-lifecycle` |
| Late exit status of the old process reported against the new session | arras4_core `fix/client-teardown-order` |

After the retry limit, the viewport stays stopped and shows the last error until "Restart Arras" is used or a session setting changes.

The earlier guess about a final frame carrying only a status message was wrong: the release handles it.

### Lifecycle tests to run after the first build

1. Edit lights, materials and geometry repeatedly while rendering and after it finishes.
2. Change execution mode, frame rate and denoiser in an idle viewport.
3. Use "Restart Arras" while rendering and while paused.
4. Kill the render process: the viewport should show the reason, and the next edit should recover.
5. Break the renderer path on purpose: it should give up after a few attempts.
6. Switch a light link A, B, A. Add and remove the last light.
7. Close the viewport and quit Houdini while rendering, 20 times, and check for crash reports.
8. Render with `husk`, with and without AOVs, and kill the renderer during one render.

### Known limits from my notes

Of 40 RenderVar test scenes, 30 exited cleanly, 8 aborted on shutdown after writing their image, and 2 crashed. Cryptomatte is not supported on this path. `husk` can report success after a renderer failure.

### Splitting `62a9c95`

1. Stop waiting when the renderer fails
2. AOV routing, plus `aovsupport` in `UsdRenderers.json`
3. Asset-path strings
4. Ramp interpolation names
5. `P` and `N` in AttributeMap
6. Mesh resolution of 1 for plain polygons

---

## 7. Decisions

Row 1 is decided. The others are recommendations.

| # | Question | Recommendation |
|---|---|---|
| 1 | Scene scale | **Decided: metres, as in Houdini/Solaris/Hydra.** Use the stage's units (`83cc689`), so a Solaris stage in metres gives 1.0 and a centimetre stage gives 0.01. An explicit Scene Scale still wins. Set the Houdini UI value to 1.0 (`ed0e2c3`). MoonRay's own default for non-Houdini scenes stays at 0.01, so `d57e500` is dropped |
| 2 | Bring back the Render Settings node and camera controls? | **Later**, as separate PRs after the core works |
| 3 | Small older fixes: UV names, subdivision overrides, long light filter ramps, `DomeLight_1` | **Test first** on the new build, port only what still fails |
| 4 | Strict primitive data (moonray #16) and the Fresnel test | **Leave out** for now |
| 5 | Which Houdini to target? | **22.0.508**, the only one installed, with the path as a setting |

---

## 8. Proposed PR order

One branch per topic per repo. My authorship is kept and every commit is signed off. Every item will be marked "merged, not built".

### Stage 1: Apple Silicon and compiler fixes (independent, merged, not built)

| # | Repo | Topic | Source |
|---|---|---|---|
| 1 | moonray | Half-float conversion | `a536214` |
| 2 | scene_rdl2 | Half-float conversion, plus `shmFbDump` | `f0185fa` + new |
| 3 | arras4_core | Non-blocking network logging | `91da600` |
| 4 | hdMoonray | 64-bit integers | `9c367ab`, `24bac7e` |
| 5 | scene_rdl2 | Signing path | `afe804d` |
| 6 | materialx_shaders | macOS library paths | `106d617` |
| 7 | moonray, scene_rdl2 | Remove the obsolete warning flag | `9343b32`, `afe804d` |

### Stage 2: Houdini 22 / USD compatibility

| # | Repo | Topic | Source |
|---|---|---|---|
| 8 | dcc_plugins | Python 3.13 startup hook: **dropped** | `1081be1` |
| 9 | scene_rdl2 | Python framework lookup: **not needed** | `7e5764f` |
| 10 | sdr_plugins | Remove leftover `ndr` lines | from `d063076` |

### Stage 3: Mac build setup

| # | Repo | Topic | Source |
|---|---|---|---|
| 11 | openmoonray | `macos-vfx2026-houdini22` profile: Houdini 22, Python 3.13, Houdini's own USD and TBB | rewritten |
| 12 | openmoonray | OCIO lookup in the setup script, build notes | `80dffdb`, notes |

C++17: the release uses it, while my Houdini 22 build used C++20. The Houdini 22 headers that hdMoonray needs accept C++17.

### Stage 4: hdMoonray lifecycle

| # | Topic | Source | Depends on |
|---|---|---|---|
| 13 | AOV buffer reset | #26 | |
| 14 | Keep the viewport live | `9240ba7` | |
| 15 | Restart convergence after edits | `46ae29a` | 14 |
| 16 | Refresh light assignments, native Hydra 2.0 guard | `46ae29a` | 15 |
| 17 | Stop waiting when the renderer fails | `62a9c95` | 14 |
| 18 | Light filters | #27 | |
| 19 | AOV routing | `62a9c95` | 13, 17 |
| 20 | Asset paths, ramps, `P`/`N`, polygon resolution (one commit each) | `62a9c95` | 18 |
| 21 | Stage units, plus the UI default in dcc_plugins | `83cc689`, `ed0e2c3` | |

### Stage 5: colour management (behaviour unchanged)

Items 22–24 change a shared function signature, so they must land together.

| # | Repo | Source |
|---|---|---|
| 22 | moonray | `09665be` |
| 23 | moonshine | `00a958f` |
| 24 | materialx_shaders | `7285eff` |
| 25 | hdMoonray | `513a33d` |
| 26 | dcc_plugins, menus | `699d0bf` |
| 27 | openmoonray, OCIO library and lookup | `80dffdb` |

### Stage 6: Houdini nodes

| # | Topic | Source |
|---|---|---|
| 28 | HDA generation script, outputs and validation | `4682bd1`, `70da0d3`, `505798c`, `09c4242` |
| 29 | Light filter HDAs | `3a01503` |
| 30 | Material builder | `a3f26e8`, `a7e72df`, `73c2187` |
| 31 | Spotlight controls | `3d542dc` |
| 32 | RenderVars node | `fe2a90b` |

**HDAs.** All of mine are in. Nothing has to be regenerated.

### After stage 6

`mac-houdini22` then holds everything with matching submodule pins. Next come the PR texts, the build and test checklist, and the material plan comparison (steps 6–8 of the brief).

---

## 9. What had not been checked before the first build

History. The current list is in [CAPABILITIES.md](fork-notes/CAPABILITIES.md).

First matched build checks when resumed by the owner

1. Build the pinned 3a06cda RT, PBR, rndr, shaders, DSOs and hdMoonray together with MOONRAY_USE_METAL=ON. Confirm the worker reads shaders/default.metallib under the same REZ_MOONRAY_ROOT.
2. Compare scalar pixels, vector repeats and XPU beauty, IDs and motion AOVs. Check Metal 4 and forced 3.1, curves, missing library, failed dispatch, cancel and close. Auto must stay CPU.
3. Verify vector walks, all new materials, lights and stage scale. Measure the five Solaris edits through first resolved pixels on both meshes, including removal and reset. Keep asynchronous updates and overlap off by default.
4. Only in a separate matched build of the regular-ray topic, compare all fields and pictures before timing five interleaved runs of ten seconds or more, including a million triangles. Never mix the shader ABIs.

- The installed Houdini 22 build crashes in vector mode on hex-tiled nodes (its `libmoonray_mtlx_map` lacks the vector functions), and its `ProjectCameraNormalMap` and `ProjectPlanarNormalMap` do not match its libraries. Both should go away with a full rebuild.
- hdMoonray does not pass the color space authored on a MaterialX `file` input to the shader. Color images always use the OCIO file rules, so hex-tiled data maps such as roughness get color converted. Undecided.
- This MoonRay has not been built. Unless the Progress table says otherwise, all "still there" and "fixed" statements come from reading code.
- Items marked "compare" or "confirm" have not been compared line by line.
- Whether the installed MoonRay still runs in Houdini 22.0.508.
- Disk space for a full build. About 24 GB is free; this checkout uses about 500 MB.
