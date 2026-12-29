# Batch 50 native Metal shading and outputs

Partial qualification on Apple M2. The sculpture crop still shows grain in the shadows and bright isolated samples. The isolated constant-covariance scene looks visibly sharper in ISPC when the normal input is empty. No visible Houdini or interactive Nuke session was qualified. Do not promote the staged build on this evidence.

## Source and build

Superproject base `60a8979`, MoonRay base `ed78b24`. Local branch `feature/metal-material-parity`, signed merge `de0ebe8`. All paths below are under MoonRay lib/rendering. Incremental rendering and Moonshine material targets compiled. All 14 changed source files matched the staging source. The installed renderer stayed unchanged.

| Commit | Source map and qualification |
|---|---|
| 00521a3 | rndr/native/NativeFilters and rt/gpu/metal/native/NativeLight.h reduce nested groups. NativeScene and Native.metal.h implement three clear-radius curves. Native runs |
| afbdb78 | MetalGPUAccelerator, NativeRenderer and Native.metal.h carry typed overrides. Nested float and RGB native runs. Vec2f and Vec3f compiled only |
| 50d9d5c | NativeScene::addLayers and diffuseOutput implement primary D, RD and TD albedo and color. Native CLI and Direct husk runs |
| 061f386 | addPhysicalLayers adapts each normal and tangent separately. Native tilted, bound and invalid-normal cases |
| 8ee4999 | NativeScene map compiler and NativeSurface evaluator extend the bounded program. Selected arithmetic, color, clamp, texture and MaterialX runtime fixtures |
| 419d834 | NativeScene and NativeSurface resolve conductor, dielectric and coat film tables. NativeRenderer loads raw moments. shading/bsdf/DirectionalRoughness.h shares covariance, distribution, masking and sampling. Native runs |
| 8632099 | NativeMath.h evaluates the second Sobol dimension in five steps. All 32 basis vectors agree numerically. This preserves the sequence |
| cc0b676 | NativeWalk.h handles null events and real fiber collisions. NativeScene uses WalkInterior normalization. Native color, density and fiber runs |

Two compiler failures were corrected before staging. Metal required constant address space for the map epsilon and reserved the identifier half. Independent review caught the folded thickness scalar and the raw-moment cache alias. The RGB (0,1,1) binding at 300 nm now matches 200 nm exactly. Both orders of the shared moment-map misuse explicitly failed native provenance, as did unsupported OpMap and mixed-metal variance. No fallback counted as native.

## Measured in a running renderer

Veiled Face at 640 × 640, four threads, fixed sampling. Compared with the verified 100 spp CPU reference and the original ten texture inputs in the same working directory. Total renderer time includes preparation. The estimated ratio uses squared relative green error and assumes inverse sample-count variance. It is not a matched-image timing guarantee.

| Run | spp | Total seconds | Error | Estimated speed at equal quality |
|---|---:|---:|---:|---:|
| Batch 49 vectorized | 16 | 32.62 | 10.76% | 1.00× |
| Batch 49 Metal | 49 | 20.47 | 11.30% | 1.45× |
| Batch 50 before walk extension | 49 | 20.79 | 11.30% | 1.42× |
| Batch 50 before walk extension | 64 | 26.77 | 10.03% | 1.40× |
| Merged code, cold | 64 | 29.07 | 10.03% | 1.29× |
| Merged code, warm | 64 | 27.54 | 10.03% | 1.36× |

Warm wall time 27.81 s, peak 1160 MiB. Cold program preparation 1562 ms, warm 7 ms. No demonstrated convergence improvement. A requested historical 64 spp stem lacked provenance and was excluded. The before/after walk images at 64 spp differed by at most 7.16e-7.

Controlled tests below used vectorized CPU unless indicated. Mean shifts can hide spatial errors. Small sample counts leave large residual noise, especially on glossy spheres. These are execution and regression checks. Full MIS, PDF normalization, energy and reciprocity across arbitrary stacks remain unqualified.

| Fixture | Result |
|---|---|
| OpMap, color corrections, MaterialX, textured graph | 16 spp. Maximum absolute RGB mean shift 0.03%. OpMap passed the constant reference check. Color and MaterialX exceeded 1e-5 absolute pixel tolerance, maxima 0.0001221 and 0.0000611 on bright pixels |
| Layer normals, nested combine, curved falloffs | 16 spp. Maximum mean shifts 0.23%, 0.19% and 0.11%. Layer channel noise up to 42.63% |
| Conductor and dielectric films | 16 spp. Mean shifts up to 0.24% and 0.36%. Conductor noise up to 74.76%. Fixtures defaulted to linear Rec.709 when OCIO was unset. Separate Houdini ACES 2.0 config, ACEScg, 25 spp dielectric and coat check within 0.25% without warnings |
| Film disabled versus zero | Native exact. Vectorized maximum absolute difference 0.006615, RMS 0.0002003 |
| Directional filtering | Zero dial exact on Metal. Moment texture mean shift up to 0.34%. At 256 spp constant covariance without a normal map differed by 4.12% in red from ISPC, within 0.02% of scalar. With flat normal the 64 spp ISPC comparison was within 0.02%. ISPC checks mNormalMap while scalar checks the validity of the input key |
| Walk interiors and fibers | 25 spp. Maximum shifts 0.03% and 0.07%. Existing skin2 within 0.02%. White furnace means 0.722050 Metal and 0.720387 CPU including background and finite-depth losses. No non-finite pixels |
| Material and instance outputs | Maximum absolute channel mean differences 0.000035 nested attributes, 0.000135 translucent, 0.000156 coat, 0.000066 textured graph. All finite |
| Direct husk and Nuke 18 beta terminal | Four native completions, OIDN 2.5.1 beauty, albedo and both guide signatures plus unfiltered control. Alpha exact. Cryptomatte coverage totals differed by at most 0.4 pixels per tested ID. Nuke selected /b0 with left/right maxima 1 and 0. DeepRead and flatten passed on the CPU deep output |

## Numerically tested

[Atlas probe](film_atlas.py) takes FilmData.inc and NativeTypes.h paths. A uniform 5 nm spacing missed resonances by up to 0.124716 and midpoint-only refinement also failed. With quarter probes the tested held-out maxima were 0.003254 for measured metal, 0.000910 for copper-like RGB and 0.000718 for the two dielectric cases. Extreme low-loss RGB produced unresolved intervals and a sampled error of 0.035803 in another interval. Unresolved intervals reject the whole atlas. This is a sampled bound only. Parallel integration reduced scene-reading time for the metal scene from 9989 to 2736 ms with identical pixels. Cold atlas building still affects edits.

## Remaining gates

- **Layers.** Legacy layers, optical depths above eight, varying scattering or thickness with active particles, non-plain substrates and films on layers require the CPU LayerFlux exit and transmission model alongside the accurate walk. Textured masks and supported slot bindings do not remove these restrictions.
- **Transport.** Structured fuzz, polished pigment, glitter and microfacet normals need their respective scattering lobes and matching sampling. Coat darkening, roughening, internal returns and coat on glass need interface state. Dispersion, nested priorities, iridescence and brushed transmission still lack matching path or lobe state. Varying artist conductor colors under film need additional optical dimensions. Film IOR is uniform in the current schema. Directional variance is limited to standalone full metal.
- **SSS.** Collision-position fields require P and derivative evaluation at each event. Legacy walks need the CPU coefficient tables. Diffusion needs nonlocal exit sampling. Trace sets and crease attenuation are gated.
- **Materials.** Dedicated Skin, Fabric, Velvet, Metal, Refractive, Solid Dielectric, Hair, Emissive and Toon shaders are outside the current material compiler. Layer, Mix, Switch, TwoSided, Adjust and ColorCorrect material composition still needs closure and parameter graph evaluation. Color correction maps alone do not provide this.
- **Maps.** Noise, ramps, triplanar and hex mapping, primvar shading, alternate coordinates and coordinate derivatives, mapped blend thresholds, remaining OpMap and MaterialX nodes, turned or mirrored normals, embedded ImageMap saturation, contrast and temperature, USD border and mirror modes remain unsupported. Programs stop at 16 instructions or eight levels. Existing UDIM and OCIO paths were retained. Scalar and ISPC floors differ near singular arithmetic. Non-finite MaterialX inputs remain unqualified.
- **Geometry.** Unconsumed custom instance keys, autobump, curves, hair, points, analytic spheres and boxes, camera, light and geometry motion, volume boundaries and heterogeneous VDB integration require additional hit or time-dependent transport state. No general instance shader attributes.
- **Lighting.** IES, mesh lights, distant emission images, distant and spot shaping, inward sphere and cylinder lights, terminating lights, cookie, VDB and path-selected filters, moving filters, environment-following barn doors and groups beyond eight levels remain gated. Per-lobe light sets require consistent direct sampling and emitter-hit MIS. Large rigs still enumerate lights.
- **Outputs.** Secondary, labeled or LPE-bound material expressions, visibility, unoccluded paths, motion vectors, wires, derivatives, heat maps, display filters, advanced Cryptomatte payloads, refraction, reflection and multi-presence, native deep, checkpoint and resume need additional event records or persistent film state. LPE limits remain 32 outputs and 4096 states. Sharp filters, sample maps, global texture blur, fast preview, real-time, multi-machine and path visualization modes remain gated.
- **Production.** No new visible Solaris, long-session retention, Arras switching, interactive Nuke or general production qualification. Keep the installation unchanged.

Weekly usage 35% to 36% at the qualification check. Sol medium handled maps, films and variance. Astra high independently reviewed integration. Scratch was about 134 MiB. Free space started at 13 GiB, reached 9.6 GiB during observed checks and returned to 11 GiB.
