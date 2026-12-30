# Architecture: native Metal and the direct Solaris renderer

State of batch 48. Paths without a prefix are below `moonray/moonray/lib/rendering`. Line numbers move, names do not, so
search for the names.

## 1. Execution modes

| Mode | Who does what | Entry |
| --- | --- | --- |
| scalar | C++, one ray at a time. The reference for identity tests | `pbr/integrator/PathIntegrator.cc` |
| vectorized | ISPC, bundles of rays | `PathIntegratorBundled.ispc`, `BsdfOneSampler.ispc` |
| xpu | as vectorized, but shadow rays run on the GPU. Shading is on the CPU | `rt/gpu/` |
| metal | whole light paths on the GPU | `rndr/native/`, `rt/gpu/metal/native/` |

Metal is the desired mode only. `RenderContext` runs it as XPU with a `NativeRenderer` beside it (`FrameState::mNative`).
So the CPU always has a complete scene and the fall back needs no second preparation. **A frame that fell back is XPU, not
native Metal.** The log says which one it was.

## 2. One native frame

`RenderFrame.cc` calls `RenderDriver::nativeRenderFrame` in `rndr/RenderFrameNative.cc`.

1. `NativeRenderer::begin` (`rndr/native/NativeRenderer.mm`) prepares in this order. The log gives the time of each step.
   1. `NativeScene::update` turns materials, lights, filters, camera and outputs into plain tables. Anything it cannot say
      exactly goes to `refuse(...)`.
   2. `MetalGPUAccelerator::waitUntilReady` and `findNativeObstacle`: ray structures and geometry kinds.
   3. `preparePipelines`: the GPU program for what this scene uses.
   4. `loadTextures`, `prepareGeometry`, `loadLightImages`, buffers.
2. A refusal returns `UNSUPPORTED`, the reasons are logged and the ordinary XPU frame starts.
3. Interactive frames first draw 4, 16 and 64 pixels per tile, then whole passes that double, limited to about 0.2 s and
   later 1 s. Batch frames draw whole passes only.
4. `renderPass` adds samples to a list of pixels. The CPU then adds the sums to the film. This is the only per pixel work
   of the CPU, besides the choice of pixels in adaptive sampling, which uses the film's own code.
5. A GPU error clears the film and starts the frame again in XPU. The native renderer then stays off for that session.

### On the GPU

`rt/gpu/metal/native/Native.metal.h` is included by `MetalGPUPrograms.metal`, so it is part of the one Metal library.

| Kernel | Work |
| --- | --- |
| `nativeClear` | empties the pixels of a pass |
| `nativeBegin` | camera rays: pixel filter, lens, one path per pixel |
| `nativePrepare` | turns the queue that was filled into the next indirect dispatch. Drops it if the CPU asked to stop |
| `nativeStep` | one surface per path: hit, material, lights with MIS, layers, next direction or end |

There are two queues of live paths, at most 2^18 paths at once (`sMaxPaths`), and two command buffers in flight.
`stepPath` holds the integrator. `NativeWalk.h` continues a walk below the skin across dispatches.

| File | Content |
| --- | --- |
| `NativeTypes.h` | every struct that C++ and Metal share: `Material`, `Light`, `LightFilter`, `Layer`, `Frame`, `Path` |
| `NativeMath.h` | random numbers (Owen scrambled Sobol), frames, transforms, pixel filters |
| `NativeSurface.h` | textures, Fresnel, lobes, `buildSurface`, `sampleLobe`, `evalSurface` |
| `NativeLight.h` | `sampleLight`, `lightAlong`, shaping, filters |
| `NativeWalk.h` | random walk skin |

## 3. Shared mathematics

The rule: one definition where C++, ISPC and Metal can read it. Headers do this with three branches, `ISPC`,
`__METAL_VERSION__` and C++. `shading/bsdf/GgxLayer.h` is the shortest example.

| Mathematics | C++ | ISPC | Metal | Where |
| --- | --- | --- | --- | --- |
| EON diffuse | shared | shared | shared | `shading/bsdf/Eon.h` |
| Porous diffuse | shared | shared | shared | `VmfDiffuse.h` |
| LTC sheen | shared | shared | shared | `LtcSheen.h` |
| Energy of rough layers | shared | shared | shared | `GgxLayer.h` |
| Accurate layers, grains, flakes, threads | shared | calls C++ per lane | shared | `LayeredTransport.h`, `LayeredEnergy.h`, `Microflake.h` |
| Shaping of area lights | shared | shared | shared | `pbr/light/AreaShaping.hh` |
| Measured metal and film | shared | table from C++ | table from C++, 512 angles | `FilmOptics.h`, `NativeScene::addMetal` |
| Energy tables for GGX, glass, velvet, skin albedo | owner | owner | copied at start from C++ | `copyTo` in `ReflectionAlbedo.h`, `TransmissionAlbedo.h`, `VelvetAlbedo.h`; `WalkAlbedo.h` |
| GGX, Beckmann, anisotropic and glass lobes | own | own | **own copy** | `cook_torrance/`, `NativeSurface.h` |
| Clearcoat over a base | own | own | **own copy** | `under/`, `NativeSurface.h` |
| Light sampling, spots, light filters, random walk | own | own | **own copy** | `pbr/light/`, `pbr/lightfilter/`, `NativeLight.h`, `NativeWalk.h` |
| Polished pigment | shared | shared | missing | `PigmentCoat.h` |
| Reflections inside the clearcoat | shared | shared | missing | `CoatEscape.h` |
| Directional normal filtering | shared | shared | missing | `DirectionalRoughness.h` |
| Microfacet normals | shared | shared | missing | `NormalFacets.h` |

"Own copy" is tested against the CPU by pictures only, so a change on one side has to be repeated on the other. The last
four rows are the cheapest to port: add a Metal branch to the header and call it.

## 4. Programs made for a scene

- NativeScene::features() selects the Metal function constants in NativeTypes.h. The renderer uses the scene's material, map, light and output requirements and separates the four motion signatures.
- preparePipelines first tries the exact saved program. During an edit, an existing compatible superset or saved general program can draw while the exact specialization is built in the background. takeMade swaps it at a pass boundary.
- Without a compatible program the first frame waits for compilation. This can recur for a new feature set in the same build. The default unbound preview shader needed 72.337 seconds of program preparation in a Direct test, versus 86 ms on a later archive hit.
- Archives in the user MoonRay cache use native-<kernel>-<bits>.metalarchive. A changed Metal library can invalidate them. Preserve them across ordinary edits.

## 5. When a frame falls back

The code is the list: every call of `refuse` in `rndr/native/NativeScene.cc`, the returned texts in
`rndr/native/NativeFilters.cc`, and `findNativeObstacle` in `rt/gpu/metal/MetalGPUAccelerator.mm`. One reason is enough
for the whole frame. [CAPABILITIES.md](CAPABILITIES.md) sorts them by topic. Never remove a `refuse` before the
comparison with the CPU passes.

**Instance overrides.** From batch 49, `getInstanceRows` copies the reference shadow offset and four float
picking IDs beside the transform. A mask distinguishes a real zero from a missing ID. The innermost supplied
shadow offset raises the shadow ray minimum only. Ordinary picking attributes use the outermost override,
following `geom/prim/Util.cc`. Each closest attribute layer reads its own level. Hydra combines the levels.
Other instance attributes still refuse the frame. The tested USD PointInstancer requests IDs even in beauty.

**Slot programs.** In `NativeScene::mapSlot`, constants fold into the multiplier, nonnegative indices sample
one image and indices below -1 encode an offset into a shared instruction table. `addMapInstruction` emits
children before parents, with at most 128 operations and 64 levels. The host reuses 16 registers at last use.
If allocation fails it tries deeper branches first, preserving original argument order. `evaluateMap` uses the incoming st
footprint, RGB average for scalar masks and the CPU threshold order. Both branches can be sampled even at
an endpoint. Excessive register pressure, excessive depth and unknown nodes refuse the frame. The function constant
removes this interpreter from specialized shaders for ordinary scenes. No per-graph shader compilation.

## 6. Direct Solaris renderer

In `moonray/hydra/hdMoonray`. The menu name is Moonray (Direct), the id `HdMoonrayRendererDebugPlugin`.

| Part | Work |
| --- | --- |
| `lib/hydramoonray/` | common to Arras and Direct: prims, materials, lights, render variables, products |
| `plugin/hd_moonray/ArrasRenderer.cc` | the default. MoonRay runs in helper processes, so a crash does not reach Houdini |
| `plugin/hd_moonray_debug/RndrRenderer.cc` | Hydra's side of the direct renderer, one per viewport. Denoises on a task |
| `plugin/hd_moonray_debug/DirectEngine.cc` | owns MoonRay: one driver, one film, one thread, a `Session` per viewport |

**The two scenes.** Hydra edits a scene of its own, in proxy mode, without geometry or live materials. `endUpdate` writes
what changed into bytes and gives them to `DirectEngine::submit`. The engine's thread reads them into the scene that
renders. So Houdini never waits for MoonRay's preparation.

**Coalescing.** One update waits at most. While it waits, edits gather in Hydra's scene and `canSubmit` says no.

**States.** `IDLE`, `WANTED`, `PREPARING`, `RENDERING`, `COMPLETE`, `FAILED`, guarded by `mMutex`. The film has `mFilmMutex`,
always locked before `mMutex`. `withPicture` tries that lock and never waits, so Houdini keeps the last picture instead.

**Who goes first.** The viewport edited last. Others wait and keep their picture. A new edit lets the running frame show
its first picture first (at most 500 ms, then 50 ms to copy it), otherwise fast dragging would show nothing.

**Stopping.** `stopFrame` cancels the render threads. The native renderer polls every 0.2 ms and sets a flag that
`nativePrepare` reads, which ends the GPU work in 2 to 5 ms. The preparation of one large mesh cannot be cancelled.

**Failure.** If an update cannot be read, the session asks for the whole scene the next time (`needsWholeScene`). An
exception in preparation ends in `FAILED` with a message, not in a crash. A real crash takes Houdini down.

## 7. Who owns what, and for how long

| Resource | Owner | Ends |
| --- | --- | --- |
| Engine, driver, film, render threads | `gEngine` | with the last viewport, joined in `DirectEngine::close` |
| Scene and `RenderContext` | `Session`, touched only by the engine thread | `erase` |
| `NativeRenderer` and its buffers | `RenderContext::mNative` | with the context, or when another mode is chosen |
| Ray structures of a mesh | shared pointer `MetalGPUTriangleStructure`, found again by `findShape` | when no scene uses the shape |
| Prepared mesh data | `BakedMesh`, kept while the serial of `GeometryManager` and the structure stay the same | next edit of that mesh |
| Image tiles | `mTiles`, by file | when no material uses the file, or its date changed. Checked every frame |
| Programs being made | the background thread and the renderer, through `Making` | thread ends by itself, nobody waits for it |
| Metal objects | `Held<...>`, the files are compiled without ARC | its destructor |

Mesh points are in render space, so moving an object changes them. The structure is adjusted instead of rebuilt while
sampled points keep their distance to the first point within 5 percent (`canMoveTo`). Shifting always passes, turning or
deforming a lot does not and rebuilds it. Edited structures are not compacted.

## 8. Names of settings

`HDMOONRAY_EXEC_MODE`, `HDMOONRAY_THREADS`, `HDMOONRAY_LOCAL_RESERVED_CORES`, `HDMOONRAY_MAX_FPS`, `HDMOONRAY_INFO` (log),
`HDMOONRAY_RDLA_OUTPUT` (write the scene). `MOONRAY_METAL4`, `MOONRAY_METAL_OVERLAP` and `MOONRAY_METAL_UPDATE` steer the ray structures
and the XPU queue. The last two were measured in batch 47 and stay off.

## Batch 50 changes

The scene compiler lowers supported Moonshine and MaterialX operations to a bounded list of instructions. Map inputs keep their own constants and bindings. An averaged scalar input differs from a replacement vector such as a layer normal. UV-only programs use the hit footprint. Programs depending on changing interior P need a distinct evaluation context.

Specular film tables come from FilmOptics. With mapped thickness, the CPU integrates endpoints and adaptively inserts knots in 5 nm intervals. Quarter, midpoint and three-quarter probes control refinement. The Metal lookup interpolates thickness and angle. The cache key includes the optical medium and working-space transform. The renderer rejects unresolved intervals. NormalVarianceMap reads raw slope moments into two Float32 textures and reconstructs covariance after filtering. DirectionalRoughness supplies the common principal axes, widths, distribution, masking and sampling.

Instance overrides append to the mesh attribute buffer. A one-based row offset distinguishes absent rows. Each field reserves twice its float width for presence and data. A parent wins over a child for ordinary outputs. Shadow epsilon keeps the innermost override. Filter groups are a preorder stream with direct child counts and bounded per-hit reduction. Primary diffuse guides use a separate sample stream, conditional lobe PDFs and the evaluated surface.

Random walks keep the entry intersection's UV and derivatives. Only programs independent of collision position are evaluated once at entry. WalkInterior supplies the fiber extinction scale and Microflake supplies projected area and directional samples. The path samples a majorant flight, applies the spectral density-to-PDF ratio and tests the local collision probability. Null events leave direction unchanged. Real collisions multiply by single-scattering albedo computed with interior color. The fiber transform is stored per assignment.

## Batch 51 changes

The [implementation map](batch-51/README.md#implementation-map) supersedes the earlier limits. The host lowers bounded postorder instructions. A surface context supplies position, shading and geometric normals, ST, view direction, tangents, primitive and instance data. Spatial walk programs use the proposed collision position. The compiler rejects programs needing incompatible contexts. Native traversal selects static, primitive-motion, instance-motion or combined kernels and carries the same shutter time across intersections. Analytic hit records reuse the acceleration structure and the final world-space hit conversion.

Light links are evaluated at lobe selection, direct evaluation and emitter-hit MIS. For intensity filters an emitter hit removes the just-sampled segment from the bounce counts. Primary material albedo uses an independent random stream and the selected lobe PDF.

NativeWalk.h samples the legacy RGB fit with joint Dwivedi direction and distance proposals and keeps the first accepted trial. NativeDiffusion.h combines five projection directions with area correction and a forward cap. Weighted reservoirs select a single continuation to bound wavefront storage. Legacy indirect paths start at entry.

Rigid emitter motion transforms both MIS proposals into shutter-open space and rotates the sampled direction back. Moving rods and projectors use decomposed endpoints stored in the curve buffer. A separate light-motion flag enables shutter sampling even with stationary meshes and camera. Visibility shares the LPE transition table and stores numerator and denominator separately. Unoccluded LPEs extend the emitter query beyond the first blocker without extending the beauty segment.

Batch 51 reuses the register program for typed MaterialX operations. Vec3 bindings replace the authored value while Vec2 bindings multiply it. Preserve vector and RGB clamp differences. Camera rays interpolate endpoint projections and use the CPU pixel filter CDF, polygon vertices or image probabilities. Orthographic directions retain the CPU transform convention.

Native dispersion conditions the light and BSDF proposals on the same primary channel after the broadband guides. The channel probability is compensated in the transmission tint. NativeFilters shares projector transforms and distance blur between cookie versions. Original cookies evaluate the same bounded material program with projected ST, zero derivatives and absent primvars. Version two reuses the color-processed CPU distribution at texel centers with clamped bilinear filtering. The compiler shares each v2 payload across its light assignments.

LayerFlux uses the substrate table at both the original and refracted cosine. Active film and measured responses select the CPU fast path at the hit. Underlying directional variance is installed after the visible layer interfaces. Cook-Torrance compensation sits outside the layer scale in scalar, ISPC and Metal.

For a film on a physical layer, NativeScene compiles one response for air and one per possible preceding medium. NativeSurface retains original indices through mask compaction and selects the buried response for each coverage column. NativeLayerFlux uses RGB front reflection in both the direct quadrature and the adding calculation.

The ColorCorrect chain is linked in outer-to-inner order. The per-hit evaluator resolves mapped controls once and preserves HDR emission. Adjust uses the shared attribute offsets after AOV packing. Its presence evaluation runs for shadow tests as well as camera hits. Treat the two wrapper feature bits separately when specializing a pipeline.

MetalGPUPoints uses static swept bounds and passes shutter time through the intersection payload in both execution modes. Native motion outputs use the point key delta and instance motion. Closest shadow traversal resets analytic hit data per cutout segment and retains linking.

When a spatial walk program also needs entry attributes, NativeRenderer extends the per-path Walk stride by sizeof(WalkEntry). NativeWalk reconstructs primvar lookup from the mesh, triangle weights and instance override rows. Only the position changes at null or real collisions.

When autobump is enabled Mesh exposes read-only pre-displacement vertices. NativeScene packs them once per indexed mesh into the geometry attribute buffer. The specialized shader evaluates displacement at three smooth-surface locations using the graph program and fades slopes with the footprint. Scalars, vector frames, signed magnitude selection and sparse displacement switches share graph register scheduling.

Mesh shutter sampling separates geometry keys, corner normals and continuous primitive attributes. NativeScene inspects requested attribute sample counts independently of vertex motion. NativeRenderer caches whether a shutter sample is needed and avoids copying a two-key attribute block as a single key. Static meshes retain their acceleration structures. NativeSurface shares the typed attribute lookup with ImageMap surface and closest-surface point footprints. Moving traversal uses closest-hit shadow queries to avoid false occlusions observed with any-hit.

Rough brushed transmission follows the outside ratio on both faces of a thin sheet. Exact index matching bypasses the degenerate refraction half-vector. The ISPC lobe type is uniform, so mixed incident media still need separate lane handling. Full unbound DWA transmission and metal omit diffuse even when caustics are suppressed.

## Batch 52

NativeScene lowers compatible DwaLayerMaterial and DwaMixMaterial children into the existing map program. The program blends parameters before constructing lobes. Unsupported changes of shading model, normals, IOR and per-child links refuse the graph. The selected transport model still determines legacy versus accurate evaluation. Warp and weft on standalone Fabric use dedicated directional proposals. See the [normalization note](batch-52/README.md).

Map instructions now support up to six inputs, including the gamma operand for MaterialX range. Typed conversions reuse the pass instruction with scalar broadcast and Vec2 lane masking. MultiChannelToFloatMap compares squared distances to seven color axes. Triplanar transforms and per-face texture keys are stored in the curves buffer. Instanced autobump evaluates displacement on the prototype before transforming the resulting normal.

The rectangle and disk helpers share the forward and reverse solid-angle decision. Small mesh lights choose a triangle by area and sample its spherical image when eligible. Reverse evaluation includes the selection probability. The reverse search is linear, so mapped, deforming and large emitters stay gated.

Primary output labels use the CPU parser's schema entry and an assignment bitset in the light-list buffer. The output specialization bit includes Cryptomatte even with no other layers. MOONRAY_NATIVE_PROFILE records successful command-buffer durations on stderr for each completed pass. GPU seconds do not include all scene prep, readback or host time. The SIMD width and threadgroup limit describe the pipeline and cannot measure actual occupancy.

The pipeline key is 64 bits on the host. Its low 32 bits are Metal function constants. Bits 32 and 33 identify the intersection signature, including instance and primitive motion. The archive name contains the kernel and constants. Depth and picking need output processing but skip material sampling. Film-owned beauty and alpha use the pixel sum, with depth retained for closest filtering.

On Apple oneTBB, RenderFramePasses.cc checks whether the renderer owns TBB global control. A host that owns scheduling needs TBB workers free to deliver Hydra edits and cancellation. The hosted bundled pass uses the existing render thread and up to N − 1 joinable pthreads with 8 MiB stacks. Logical lane assignment, texturing setup and queue drains are unchanged. A shared gate holds every new worker until all have started. Partial launch releases and joins the parked workers and returns ERROR_OR_CANCEL. Resubmitting a partial launch to a constrained task arena risks deadlock at the all-lanes barrier. Standalone and Arras retain their task group. The native Metal command path is separate.
