**Unfinished work on this branch, 1 January 2027:** see [UNFINISHED.md](UNFINISHED.md). It is not built, rendered, installed or merged.

# Handover on 31 December 2026

**Installed for daily work.** Everything merged up to batch 53 is installed, with nodes for it and Direct as the default of the MoonRay node. Read the [install report](install-20261231/README.md) first: what was checked, timings and limits. All branches are on the GitHub forks `gripeyes`. The older hdMoonray `feature/houdini-plugin-light-filters` had diverged there, so the local copy is `backup/houdini-plugin-light-filters-20261231`. Visible window sessions passed, and MoonRay Atmosphere is installed. GPU programs are made ahead with `tools/precompile_gpu.sh`, and even fog draws on the GPU. Next: use it, then noise fog on the GPU, then smoke straight from SOPs in the viewport.

## State on 30 December 2026

`batch-53-together` at `fdc5576` is merged into local renderer main as `ff7be28`, with identical source. Start new topics from there. It links and renders in a scratch build. Read the [Batch 53 report](batch-53/README.md) first. The local branches were backed up to the GitHub forks this week, except moonray_gui `h21-platform-alignment` and four `backup/pre-dco` branches.

The renderer switches are compile-time constants, off in the repository. The scratch tools `cycle.sh` and `trial-build.py` build one copy with them off and one with them on. Do not switch a feature on before its queue entry has passed.

Next steps, each needing the owner's decision: settle the Batch 52 crash (the owner chose to install on 31 December with it open), then test the remaining queue in groups. The crash happened while Houdini was quitting. The likely cause is the old test script, not MoonRay, but it is **not reproduced**, and the owner parked it on 30 December. Evidence, a small test and the exact next steps are in the [crash report](batch-52/quit-crash/README.md). The sections below are older and superseded where they disagree.

**To resume.** The [test queue](batch-53/to-test.tsv) has a status column. Volumes, curves, hair, frustum filters and deep images are measured. Maps, lights, cameras, glitter, Toon, checkpoints and most outputs are open and have never been rendered together. Follow the [tools guide](batch-53/tools/README.md) and check that each fixture is not black before accepting a match. Measured features also need Houdini tests before their switches change.

**Branches left out of the merge on purpose.** Everything else in renderer Batch 53 is in `ff7be28`.

| Branch | Commit | Reason |
|---|---|---|
| `feature/metal-glitter53` | `4f9c58e` | Glitter lobe wiring is unfinished |
| `feature/metal-lights53` | `8966803` | DWA selectors and subsurface fallback are staged and untested |
| `feature/metal-box-check53` | `b5dd384` | Old comparison snapshot, superseded by the merge |
| `feature/metal-analytic-motion` | `658123d` | Fails with a GPU command error on the M2 |
| `feature/volume-light-amount` | `3f30e92` | On hold by earlier decision |

## Historical Batch 53 integration freeze

The owner stopped feature work. Continue on renderer branch `batch-53-together` in the Batch 53 `together` worktree. The signed integration head is `af29a06`, based on renderer main `989fc3f`. All six source worktrees and the dependent output branch are retained.

Merged volume `bd792e8`, curves and hair `c1e27ad`, Toon and material work through `de5c7e6`, maps `3ac90c3`, lights and geometry through `897f590`, outputs `c1f6b19` and dependent deep volume `cf2b409`. The branch contains gated candidate code. The Glitter lobe wiring `4f9c58e` and DWA selectors `8966803` are held on their topic branches. Further hair combinations, child-specific light sets, Toon specular/HairToon, secondary and labelled material outputs, deep presence, cross-backend resume and other [open gates](batch-53/checklist.tsv) remain unfinished.

The incremental build at `af29a06` is incomplete. The heavy-gated pass compiled the Metal shader and 111 library translation units plus the executable entry point (`moonray-entry.o`). Five libraries linked with cached dependency libraries. A build-driver flag for Objective-C++ was corrected. No renderer source repair was needed. Linking the 191 MiB PBR library would exceed the repository's 200 MB scratch limit with the worktrees retained. The owner was asked about the batch's 500 MB allowance. Resume with the saved objects in `together-objects` and the manifests in that directory. Link PBR against the new geometry and RT libraries, then relink dependent libraries and the executable against the combined libraries. The three scratch logs are `together-build.log`, `together-closure.log` and `together-link.log`. No images or performance measurements were taken.

The earlier failed analytic box is still the first picture comparison when the owner authorizes testing. Compare scalar, vectorized, closed mesh and clear controls on unmodified `989fc3f` at (48,36), six samples. Check the CPU boundary change `233733d` separately. The [queue](batch-53/to-test.tsv) records gated comparisons. The labelled secondary fixture needs distinct equivalent expression strings before testing because CPU material AOVs deduplicate by expression and LPE ID.

## Historical Batch 53 restart

Next open item is homogeneous box absorption. Renderer main is 989fc3f. The scratch build still contains the **failed, unmerged** b5dd384 snapshot of 478a020 plus bit 0 in NativeScene::extraFeatures(). Do not promote it. At pixel (48,36) of volume-box-absorption, pixel_samples 6, vectorized returned white and genuine Metal returned (0.742,0.483,0.255). Compare scalar, vectorized and the mesh control to isolate CPU box boundary handling before changing transport. Verify combinations before merging. Resume from the original topics, keeping the snapshot for reproduction.

Six isolated worktrees in batch-53 share base 6d7973e. volumes53 ends at eb15afd with VDB host prep only. curves53 has da0b08b and 49df3b8. glitter53 has standalone Toon patch 28b19ed between unconnected glitter foundations. Fixtures are in curve-fixtures53 and glitter-fixtures53. maps53, lights53 and outputs53 are ready to start. Reserve extra word bits 0–4 for media and VDB filters (1 already live), 5–9 curves, 10–15 glitter and Toon, 16–20 maps, 21–25 lights, 26–29 outputs. Recheck slots after restart.

Use [results](batch-53/results.tsv) with the [baseline checklist](batch-53/checklist.tsv). No numbered group finished. Compare each completed group against Batch 52 warm Veiled Face 29.72 s at 64 spp, maximum 31.206 s. Keep feature/volume-light-amount on hold.

# Handover after batch 52

The staged renderer is MoonRay 4625c52, pinned by eb98b00. Moonshine stays at ec0b72f. Batch 46 remains installed. **Hold promotion.** The [report and source map](batch-52/README.md), [54 paired comparisons](batch-52/results.tsv), [visible trials](batch-52/visible.tsv) and [capability matrix](CAPABILITIES.md) supersede earlier results. Changes started at superproject 255974a and renderer 2453710. All 16 renderer topics have separate local merges.

The warm Veiled Face estimate recovered to 1.42× over the cached CPU baseline. Studio rectangle and disk variance improved. Reuse the current graph programs, Fabric lobe, interface normals, instanced autobump, spherical light sampling, label parser and output specialization. See the matrix for matching-model restrictions, filtering and mesh limits. Keep the glitter, coated transmission, volume, hair, deep and other specialist gates.

Direct CPU and XPU now leave the host scheduling pool free for scene edits. Preserve the partial-launch cancellation path. The visible Qt signal 11 is analysed in the [crash report](batch-52/quit-crash/README.md) and still open. If it recurs, keep the full crash log. Keep Arras available. A requested mode, an XPU-completed edit or a noisy redraw cannot establish native parity. Validate the remaining filter handles, multiple UI viewports, long-session retention and visible product delivery on the isolated sculpture copy.

## Historical batch 51 handover

[Batch 51 runtime results, source map and outstanding conditions](batch-51/README.md) supersede earlier limits. MoonRay is pinned at 2453710 and Moonshine at ec0b72f. The staged build matches the merged source. Keep the installation on batch 46. Native execution was verified per fixture across incremental builds. The last cold and warm Veiled Face timings at 802250b were 28.25 and 26.74 seconds, with matching pixels. Rough transmission outliers remain.

The 239 paired native results span incremental candidates. Veiled Face at 2453710 matched across two native runs, 32.02 s cold and 29.84 s warm. Estimated speed at equal quality was 1.26× over CPU warm, slower than the previous 1.36×. Scratch reached 199.3 MB of 200 MB.

The bounded context and LayerFlux paths are in place. Extend the existing evaluators and retain explicit fallback for unsupported inputs. High residuals in split light sets, filtering of fine normals, layer energy bias and moving-instance outliers need targeted checks. Native deep and interactive production qualification are open.

## Historical batch 50 handover

[Batch 50 results and remaining gates](batch-50/README.md) supersede earlier status. The MoonRay merge is `de0ebe8`. The staged build is an incremental candidate. Keep the installation unchanged. Primary diffuse albedo and color outputs, Direct guided husk, nested combine filters, typed output overrides, independent layer normals, selected arithmetic and color maps, films, directional metal variance and UV-controlled fiber walks now have native runs. See the [matrix](CAPABILITIES.md) for exact boundaries.

**Implementation priorities.** Add a graph evaluation context for position and derivatives before extending walk interiors to 3D fields. Preserve the CPU switch to LayerFlux for high optical depth. Implement its six returned flux values and underlying transmission before permitting dense media and legacy layers. Keep the existing accurate layer walk separate. Compare the CPU scalar and ISPC normal variance guards before changing the unbound-normal behavior. Carry light sets through direct evaluation and path-hit MIS together. Recheck the individual [remaining gates](batch-50/README.md#remaining-gates) against the current code.

## Batch 49 baseline


[Batch 49 evidence, failures and remaining work](batch-49/README.md) supersedes overlapping batch 48 notes.
The candidate stays staged. Do not switch the main installation. Native PointInstancer picking, bounded blend
programs, OIDN 2.5.1, tagged Direct guides and the missing odd-buffer fix are now present. Nuke terminal read
checks passed for one native flat file and one CPU deep file. A visible Direct window opened and closed
cleanly but some captures were obscured and its execution mode was unproven.

**Next qualification.** In a free Mac session, isolate the window capture, confirm the renderer mode from
the live delegate, and exercise the unverified controls in TESTING §6. Resolve the vectorized gloss difference.
Then extend the graph table for coordinate derivatives and remaining map nodes. Keep material transport,
motion, volumes and general production outputs gated until the CPU comparisons pass.

## Batch 48 baseline and outstanding research

For the next developer, Codex or a person. 29 December 2026. **Read in this order:** `../AGENTS.md`, this page,
[CAPABILITIES.md](CAPABILITIES.md) (what exists and how far it is proven), [ARCHITECTURE.md](ARCHITECTURE.md) (how it
works), [TESTING.md](TESTING.md). [STATE.md](STATE.md) has the bugs, [UI.md](UI.md) the panels, `papers.tsv` the papers
that were read and decided. Do not repeat research that is written down there.

## 1. Where things are

- **Code:** branch `mac-houdini22` in the super-repository and all 20 submodules. All finished work is merged and committed
  locally. GitHub has batch 43. Nothing after it was pushed, and nothing may be.
- **Staged:** `~/coding/moonray-build/install` is built from exactly this source, batches 47 and 48 included.
- **Installed:** `/Applications/MoonRay/installs/openmoonray` was batch 46 until 31 December. Switching needs the owner's yes.
- **Window evidence:** see the partial batch 49 Direct run above.

### Batch 48 branches, all named `feature/metal-native`

| Repository | Merge | Content |
| --- | --- | --- |
| moonray | `749016b` | the native renderer |
| moonshine | `29d541b` | film optics moved to moonray, so that the GPU side can use them |
| hdMoonray | `0c576e6` | background preparation, Cryptomatte, deep, light paths, deleted materials, Arras denoise |
| moonray_dcc_plugins | `ed06445` | GPU mode and Cryptomatte in the MoonRay node |

### Branches that are not merged, on purpose

| Branch | Commits | Why |
| --- | --- | --- |
| moonray and scene_rdl2 `feature/volume-light-amount` | `3f30e92`, `833eb30` | the owner's hold. Test render timed out. Needs a long rebuild |
| moonshine `perf/layer-walk-boundary-cost`, `-exit-column` | `4a021b6`, `112334d` | slower than what was merged. The solver was replaced in batch 46. History only |
| arras4_core, hdMoonray, mcrt_computation `test/local-viewport-*-trace`, hdMoonray `test/solarislive-first-image-marker` | `bcb8229`, `600b184`, `4873ee9`, `ae7d831` | logging for one measurement |
| moonray_dcc_plugins `dropped/python313-startup-hook` | `3590227` | not needed |

## 2. What must stay

- Every material, preset, panel and old scene the artist has. New looks are off by default. Hide controls, never delete.
  Keep the RenderMan nodes in the material builder. `moonray_layers.build`, weathering and the texture builder keep working.
- Arras stays the default and the safe way. CPU modes stay the reference. Scalar pictures of old scenes stay bit identical.
- The fall back stays until the GPU gives the same picture. Say "GPU + CPU" when it is that. Never simplify a material.
- Sampling, densities, MIS, meters, linear EXR, OCIO and the routing of layers.
- Not wanted: HDRI portals as a project, a Substance Painter exporter, a separate final render program, the old path guiding,
  licensing work, public pushes.

## 3. Goals: what is missing on the GPU

Prefixes: R = `moonray/moonray/lib/rendering`, S = `moonray/moonshine`. The GPU side is always `NativeScene.cc` (accept it),
`NativeTypes.h` (carry it) and the named shader file (draw it).

### 3.1 Materials

| Goal | Existing CPU code to reuse | What to do on the GPU | Size |
| --- | --- | --- | --- |
| Microfacet normals | `R/shading/bsdf/NormalFacets.h`, `BsdfNormalFacets.h` | Metal branch in the header, wrap specular lobes in `NativeSurface.h` | small |
| Directional normal filtering | `DirectionalRoughness.h`, `BsdfBuilder.cc` | Metal branch, variance map as a slot, two widths per lobe exist already for anisotropy | small |
| Clearcoat internal reflections, darkening, roughening | `CoatEscape.h`, `under/BsdfUnderClearcoat.cc`, `S/lib/material/dwabase/DwaBase.cc` `coatedRoughness` | Metal branch, apply in `struct Coat` | medium |
| Polished pigment | `PigmentCoat.h`, `npr/BsdfFlatDiffuse.h` | Metal branch, one more lobe | small |
| Films on dielectrics, coat and layers | `FilmOptics.h`, table made like `NativeScene::addMetal`. CPU use: `S/dso/material/DwaBase/DwaBaseMaterial.cc`, `LayerFlux.h` | a table per film as for metal, read in `lobeFresnel` and in the layers | medium |
| Bump per layer | `S/dso/material/DwaBase/PhysicalLayers.h`, `LayerExit.h` | `packInterface` already takes a normal. Pass `layer_N_normal` | small |
| Layers over EON, porous, skin, coat, fuzz | not accurate on the CPU either: it uses the fast mode | first decide the CPU reference, `LAYERS.md` | large |
| Fast physical layers | `LayerFlux.h`, `LayeredTransport.cc` | port as it is, or move scenes to accurate. Ask the owner: the pictures differ by about 15 percent | medium |
| Dense or varying particles in layers | `LayeredTransport.h` is shared already | raise the limit `most * thickness > 8` in `addPhysicalLayers` and measure time and chain length | small |
| Fuzz of flakes or threads | `Microflake.h` is shared already, `fabric/BsdfFabric.h` | new lobe that calls it | small |
| Varying skin inside, fibers | `R/shading/WalkInterior.h`, `pbr/integrator/WalkMedium.h`, `PathIntegratorSubsurface.cc:1242` | density and color per flight, null collisions, direction from `Microflake.h`, in `NativeWalk.h`. Maps inside need 3.2 | large |
| Diffusion and legacy skin | `R/shading/bssrdf/`, `PathIntegratorSubsurface.cc` | low value: they start bounces at the entry point. Offer artists the walk instead | large |
| Glitter | `S/lib/material/glitter/Glitter.cc`, `BsdfStochasticFlakes.h` | flakes per hit in reference space, then lobes | large |
| Iridescence, dispersion, brushed glass, nested priority, light sets per lobe | `BsdfIridescence.h`, `cook_torrance/`, `PathIntegratorUtil.cc` | one lobe or one path field each | small to medium each |
| Fabric, Velvet, Toon, Metal, Refractive, Skin, Solid Dielectric | `S/dso/material/*`, most build on `S/lib/material/dwabase` | the shared attribute names make `addMaterial` reusable. Start with DwaMetal, DwaRefractive, DwaSkin | medium |
| Layer, Mix, Switch, TwoSided, Adjust | `S/lib/material/dwabase/Blending.cc` | blend parameters as the CPU does, before lobes are built. Masks need 3.2 | medium |
| Autobump | `R/geom/prim/Mesh.cc` `computeAutobumpNormal`, `R/geom/IntersectionInit.cc:166` | store the fine normal in the prepared corners, `NativeScene::bake` | medium |

### 3.2 Procedural textures and MaterialX

Batch 49 implements the first constant, image and BlendMap programs. Continue in the same table.

- Recommended: a small program per slot. `NativeScene::addTexture` walks the map graph and writes instructions (image, constant,
  coordinate, primvar, math, mix, ramp, noise) into a table. `evaluate` in `NativeSurface.h` runs them. No new GPU program per
  graph, so edits stay quick. A deep or unknown graph keeps the fall back.
- Alternative with more speed and longer waits: generate Metal code per graph. Decide after measuring the first one.
- Order: constant and color correction maps, LayerMap, BlendMap, RampMap, the math nodes, primvars, transform and triplanar
  coordinates, NoiseMap and NoiseWorleyMap, then the rest. Texture footprints need derivatives through the coordinate nodes.
- Code: `S/dso/map/*`, `moonray/materialx_shaders/dso/map/*` and `lib/map/ispc`. `ShaderStatus.md` lists which MaterialX nodes the
  CPU has at all. The noise there is already written in ISPC and is close to Metal.
- Also missing: image saturation, contrast, temperature, turned normal maps, `texture_coordinates` other than st.

### 3.3 Geometry

| Goal | Existing code | What to do | Size |
| --- | --- | --- | --- |
| **Instances from Solaris, historical obstacle** | `R/geom/InstanceProceduralLeaf.cc` adds `shadow_ray_epsilon` to each. `MetalGPUAccelerator::findNativeObstacle` refuses any value | accept the standard ones: read the epsilon per instance. Then constant primvars per instance beside `InstanceTransform` | **small, do first** |
| Curves and hair | GPU intersection exists for XPU: `MetalGPUPrimitiveGroup.mm`, `MetalGPUPrograms.metal`. Lobes: `R/shading/bsdf/hair/` | hit attributes for curves, then the hair lobes. Round cubic curves are not on the GPU in XPU either | large |
| Points, spheres | same | hit attributes | small |
| Volumes | `R/pbr/integrator/PathIntegratorVolume.cc`, `Volume*Sampler.h`, `R/geom/prim/VdbVolume.cc` | grids as 3D textures, majorant grid, tracking in its own wave like the walk | very large |
| Motion blur | intersection functions with motion exist in `MetalGPUPrograms.metal` | time per path in `nativeBegin`, corners at two times, `NATIVE_STEP` has the `moving` switch prepared | medium |

### 3.4 Lights and filters

IES (`R/pbr/light/IesProfile.h`, `IesSampling.hh`), pictures and shaping on distant lights, inward lights, curved falloff:
small each, in `NativeLight.h`. Mesh lights (`MeshLight.cc`) need a triangle table and its sampling. Portal lights
(`PortalLight.cc`) after that. Cookie filters (`CookieLightFilter*.cc`) need 3.2, VDB filters need volumes. Many lights:
`R/pbr/light/LightTree.hh` is written for C++ and ISPC, native Metal samples every light of the list.

### 3.5 Pictures

| Goal | Where | Notes |
| --- | --- | --- |
| Material layers and labels | `addLayers` part of `NativeScene.cc`, `addToLayers` in `Native.metal.h` | labels are a number per material and lobe |
| Visibility, unoccluded paths, motion vectors, wires | same | shadow rays know the first two |
| Deep | `R/rndr/RenderOutputDriver*`, `R/pbr/core/DeepBuffer*` | bounded samples per pixel, merged by the CPU at the end of a pass |
| Cryptomatte and deep through Arras | `moonray_arras/mcrt_messages`, `hdMoonray/plugin/hd_moonray/ArrasRenderer.cc` | today one float per pixel. Direct works, so this is only comfort |
| Nuke | `TESTING.md` 7 | never opened there |

## 4. Goals: faults and lifecycle

| Fault | What is known | Next |
| --- | --- | --- |
| A product with only helper layers can crash | batch 02 fixed the unsafe read in scene_rdl2, tested only outside the renderer. Fixtures `alpha_aux`, `beauty_aux` in `/Applications/MoonRay/runtime-fixtures/moonray_rendervars` | run both 20 times with the staged build first. It may be gone |
| One GPU denoise timeout in five, batch 47 | did not come back, cause unknown | OIDN 2.5 fixes a crash with several Metal devices. Upgrade, then repeat |
| Direct denoises without albedo and normal | `RndrRenderer::denoise` passes no guides | render both layers when denoising is on, as Arras does |
| Preparing one large mesh cannot be stopped | `RenderContext::startFrame`, `GeometryManager` | cancel points between meshes, then inside subdivision |
| Opening the direct view can hold Houdini 50 to 480 ms | four runs on the sculpture, cause not looked at | time the calls in `DirectEngine::open` and the first Hydra sync |
| Direct: a crash ends Houdini | by design | Arras is the safe way. A GPU helper process would be a new project |
| Strongly brushed metal 0.9 to 1.5 percent dark on the CPU with two lights | scenes `brB brE brK`. The GPU sum of both lights agrees within 0.2 percent | look at the light samples of the anisotropic lobe, then decide: it changes old pictures |
| Old crash logs of 28 and 29 December | thought to come from half finished builds, not proven | watch for new ones |

## 5. Goals: speed

Profile first. Known numbers are in `CAPABILITIES.md` 7 and `batch-48/README.md`.

1. **Noise.** 14.4 against 10.6 percent at the same samples. Equal noise per sample would nearly double the speed at equal
   quality. The CPU's sequences spread better over neighbor pixels. Compare `Random` in `NativeMath.h` with
   `R/pbr/sampler`. This is worth more than any faster shader.
2. **Dragging.** 19 pictures a second against 57 on the CPU, because a first pass of 4 pixels per tile costs as much as
   preparation. Skip what an edit did not change in `NativeRenderer::begin`: a light edit still uploads every table.
3. **First picture**, 0.8 against 0.3 s: programs from the archive, ray structures.
4. **Sorting** paths by material before `nativeStep`, only if a profile shows idle lanes. Smaller `Path` and `Material`.
5. **Max-class Macs**: `sMaxPaths` and the pass times are tuned on an M2. More paths and more commands in flight may help.
6. Do not turn on Metal overlap or update again without a new reason. Both were measured in batch 47.

## 6. OIDN

- In the batch 48 build: 2.3.3, from `building/profiles/vfx2026.cmake`, called in `moonray/mcrt_denoise/lib/denoiser/OIDNDenoiserImpl.cc`.
- **Staged in batch 49 at 2.5.1.** It keeps the interface. 2.5.0 fixes a crash after several Metal devices were made and destroyed,
  which is what viewports do, and wrong pictures on M5 Pro and Max. [Releases](https://github.com/RenderKit/oidn/releases)
- **OIDN 3 cannot be used on a Mac yet.** At the end of December 2026 there is an alpha for Intel GPUs with XMX only, by press
  reports. Apple GPUs are announced for later. Read the official notes again before any work.
  [Report](https://www.cgchannel.com/2026/01/open-image-denoise-3-will-support-temporal-denoising/)
- Prepare for it without waiting: motion vectors, stable albedo, normal and depth from native Metal, and a denoiser
  interface that can keep the last frame. `oidnNewMetalDevice` takes our own command queue, which would save two copies.

## 7. Recommended order

1. Use isolated preferences and the staged candidate for the window list in `TESTING.md` 6. Keep the main installation unchanged.
2. Instances (3.3), the denoiser version and guides, the helper layer crash. Small, and every scene gains.
3. Microfacet normals, directional filtering, polished pigment, layer bump, internal coat reflections: the headers wait.
4. Noise per sample (5.1).
5. Maps and MaterialX (3.2), then layered DWA materials, films and Autobump.
6. Varying skin, glitter, curves and hair.
7. Motion blur, mesh lights, deep.
8. Volumes.

**Each topic:** branch `feature/...` from `mac-houdini22`, code on the GPU side, a scene in `tools/native/scenes.py`, the `refuse` removed
last, comparison with the CPU, one live run, commit with sign-off, local merge, pin, plan row, capability row.

## 8. Rules that changed

- The owner lowered the disk floor to **2 GB** on 29 December for the native Metal run. `AGENTS.md` still says 10. About
  6.5 GB are free now. Ask which one holds if a job would go below 10.
- "I don't think that testing every single thing step by step is the right approach": code a whole topic, test it once.
- Builds in `~/coding/moonray-build` were allowed for that run only. A new run needs its own yes.
- Never several renders at once: it nearly crashed the owner's Mac twice.
