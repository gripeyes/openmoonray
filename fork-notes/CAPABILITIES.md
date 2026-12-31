# What exists, and how far it is proven

State after [batch 52](batch-52/README.md). **Installed since 31 December is everything up to batch 53**, see the [install report](install-20261231/README.md). Production qualification remains partial. One Direct Metal session crashed in Qt while Houdini was quitting. The cause is [likely the test script, not confirmed](batch-52/quit-crash/README.md). Later visible Direct and Arras sessions exited normally but retained blocked image checks. See [all visible attempts](batch-52/visible.tsv).

## Words used here

| Word | Means |
| --- | --- |
| **Source** | the code exists, nothing more |
| **Compiled** | it is in the staged build |
| **Numeric** | a separate program compared numbers |
| **Runtime** | a running renderer drew it and the picture or numbers were checked |
| **Window** | a person or test saw it work in a visible Houdini window |
| **Missing** | no code |

Each level contains the ones before it, except that Runtime does not need Numeric. "Native" is native Metal only.
**A scene that falls back to GPU + CPU gives the right picture but does not count as native.**

## 1. Renderer and integration

| | Level | Notes |
| --- | --- | --- |
| Arras, CPU and GPU + CPU, live edits, crash recovery | Window | Batch 52 short CPU, XPU and Metal sessions with worker shutdown. Crash recovery on earlier build only |
| Direct renderer, CPU and GPU + CPU | Window | Hosted workers tested on copied sculpture, short sessions only |
| Native Metal, moonray command, Direct and Arras | Window | CLI completion and visible Direct and Arras progressive passes checked separately |
| Geometry prepared without blocking Houdini, Direct | Runtime | longest call while dragging 6 ms |
| Two viewports, mode and renderer switch, pause, resize, open and close | Runtime | switches only from Direct |
| Undo and redo, filter handles, panels | Partial | Diagnostic veil undo and redo confirmed in both delegates. Filter creation and edits by LOP, no handle or panel qualification |
| Sessions of hours | Missing test | longest is 90 seconds with 700 edits, batch 47 |
| Max-class Macs | Missing test | |
| Cancel the preparation of one large mesh | Missing | |

## 2. Materials

The CPU column is the vectorized renderer.

| DwaBase feature | CPU | Native Metal | What refuses it |
| --- | --- | --- | --- |
| Lambert, EON, porous and legacy rough diffuse | Runtime | Runtime | Legacy rough diffuse reports the CPU intensity as PDF despite cosine sampling |
| GGX, Beckmann, second specular, metal | Runtime | Runtime | |
| Anisotropic metal and gloss | Runtime | Runtime | map on the direction |
| Measured, RGB optical and constant artist conductor films | Runtime | Runtime, including thickness maps | Varying artist optical colors, unresolved atlas intervals |
| Base dielectric and clearcoat films | Runtime | Runtime including thickness maps | Mapped IOR, coat on glass |
| Clearcoat with bending and absorption | Runtime | Runtime | on glass |
| Clearcoat darkening, roughening, internal reflections | Runtime | Runtime including return furnace | Coat on glass |
| Fuzz, absorbing fuzz, LTC sheen | Runtime | Runtime | |
| Fuzz made of flakes or threads | Runtime | Runtime including mapped structure | |
| Brushed glass | Runtime | Runtime with mapped brushing and shared or independent widths, noisy grazing transmission | Thin and equal-index cards tested. Mixed-index ISPC lanes and high caustic variance remain open |
| Glass, thin glass, own roughness and index | Runtime | Runtime including primary Abbe dispersion | nested priority, spectral noise |
| Translucency | Runtime | Runtime | live switching not tested |
| Physical layers, accurate, up to three | Numeric and Runtime | Runtime, including dense and mapped LayerFlux paths, measured conductors and filmed substrates | Varying incident or substrate index at filmed interfaces and unsupported substrate lobes |
| Physical interface films | Runtime | Runtime on three slots, direct and buried, mapped thickness | Varying IOR |
| Physical layers, fast | Runtime | Runtime | Inherits CPU brightness bias, see LAYERS.md |
| Independent accurate layer normals | Runtime | Runtime for constants and supported map slots | Unsupported map graphs and bases |
| Polished pigment | Numeric and Runtime | Runtime including furnace and switch | Smooth interface only |
| Glitter | Runtime | Missing | `show_glitter` |
| Microfacet normals | Numeric and Runtime | Runtime on glossy bases, beneath clearcoat and surviving physical layers | Four new comparisons including a furnace |
| Toksvig normal filtering | Runtime | Runtime | |
| Directional normal filtering | Numeric and Runtime | Runtime on metal, mixed dielectric, glass and underlying bases below coat, fuzz or physical layers | Individual interfaces use authored roughness |
| Iridescence | Runtime | Runtime | DWA hue, RGB and HSV ramp, mapped thickness and base or coat targets |
| Skin: physical random walk, forward scattering, exit index | Runtime | Runtime | |
| DwaBase walk interior and fibers | Runtime | Runtime with collision P, entry UVs, shading normals, fibers and authored RGB | Mixed instance overrides untested |
| Skin diffusion and legacy walk | Runtime | Runtime | Up to 64 primary attempts, bounded crossings. Indirect paths continue from entry. |
| Subsurface trace sets | Runtime | Runtime on DwaBase walk and diffusion | Skin-specific tests pending |
| Crease attenuation | Numeric and runtime | Runtime on sphere and smooth mesh, including mapped strength | Quantized triangle normals |
| Presence, opacity, own normals for coat and fuzz | Runtime | Runtime | |
| Light sets per lobe | Runtime | Runtime | Bounded to eight, noisy split-light tests |

| Material family | CPU | Native Metal | Limits |
| --- | --- | --- | --- |
| USD Preview Surface | Runtime | Runtime, independent black, clamp, repeat and mirror. Constant normals refused |
| Metal, Refractive, Emissive, Solid Dielectric | Runtime | Runtime for covered DWA controls |
| Skin and Velvet v2 | Runtime | Runtime for moisture, artist-distance walk, fibers and velvet coverage |
| Fabric and Toon | Runtime | Fabric runtime with directional warp and weft. Toon missing | Fabric in blends and adjustment or correction wrappers refused |
| Switch, TwoSided | Runtime | Runtime for fixed switch, sided hits, fractional cutouts, walks and matching diffusion profiles |
| Layer and Mix | Runtime | Runtime, 11 bounded parameter programs | Requires matching indices, normals, tangents and uniform models; child specific shading and light links refused |
| Adjust and ColorCorrect | Runtime | Runtime on mesh adjustment fields and mapped or nested correction, HDR emission | Fractional ColorCorrect runtime tested. Nested adjustments, SSS, layered and filmed inputs |
| Hair family | Runtime on balls, not on curves | Missing |
| MaterialX graphs | Runtime for nodes in `moonray/materialx_shaders/ShaderStatus.md` | Runtime for selected float, RGB and vector math, compositing, checker, split, ramp, range/remap, float conditionals, nine conversions and texture coordinates. Other nodes remain gated |

## 3. Textures

| | CPU | Native Metal | Limits |
| --- | --- | --- | --- |
| ImageMap, ImageNormalMap, UDIM, mip levels, color spaces | Runtime | Runtime including signed normals, tile orientation and global texture blur |
| ImageMap grade, oriented normals and explicit image coordinates | Runtime | Runtime for selected programs, mip differences remain |
| ConstantColorMap, ConstantScalarMap, MultiChannelToFloatMap, nested BlendMap | Runtime | Runtime including mapped thresholds |
| Bounded OpMap arithmetic, ClampMap and color corrections | Runtime | Runtime including remaining OpMap selectors, 128 instructions, 64 levels and 16 live values |
| Classic 3D Perlin, RGB RampMap, checker, typed attributes | Runtime | Runtime, ten ramp points. Authored integer, ID, surface attributes, velocity and acceleration, normal derivatives and both ImageMap surface UV modes tested |
| Triplanar, hex, general layer maps | Runtime | Runtime for projected one, three and six face textures and hex tiling | Plain texture files only; general layer maps missing |
| Displacement | Runtime | Runtime, it is done by the CPU in preparation |
| Autobump | Runtime | Runtime for instances of Normal, Vector, Combine and Switch displacement; static non-instance runtime previously tested | Prototype space evaluation and transformed normals; native footprint approximation |

## 4. Geometry

| | CPU | Native Metal |
| --- | --- | --- |
| Meshes, subdivision, primvars, single sided, visibility flags, light linking | Runtime | Runtime. Shadow sets not compared |
| Instances | Runtime | Runtime for reference offsets, picking and nested float and RGB output overrides. Vec2f and Vec3f compiled. Unconsumed custom keys remain gated |
| Analytic spheres, boxes and points | Runtime | Runtime including presence shadows and motion vectors on moving points and instanced spheres and boxes. Explicit point frames remain gated |
| Curves, hair | Runtime | Missing |
| Even fog in a box or closed mesh | Runtime | Runtime with beauty, alpha, depth and ids. Refused: maps or noise, a volume that lights other objects, more than one bounce, other render outputs |
| VDB volumes | Runtime | Runtime without depth or ids, so husk only. The viewport always asks for them and falls back |
| Motion blur | Runtime | Runtime for perspective zoom, stereo, orthographic, filter types 3–5, disk, polygon and image lenses, meshes and instances. Stationary and deforming mesh primvar RGB tested, including a biased shutter, varying integer and ID keys excluded. Rigid motion on rect, dome, distant and associated filters tested |

## 5. Lights and filters

| | CPU | Native Metal | Limits |
| --- | --- | --- | --- |
| Rect, disk, sphere, cylinder, distant, dome, spot, pictures on rect and dome, spread, shaping, shadow distance | Runtime | Runtime; close rectangle and disk solid angle sampling and reverse MIS tested | Static and moving studio tests |
| Curved clear-radius falloff | Runtime | Runtime for exponential up, exponential down and smooth |
| Inward spheres and cylinders | Runtime | Runtime from inside and outside |
| Textured distant caps and animated rods and barn doors | Runtime | Runtime, large glossy residuals |
| Distant area shaping | No such attribute on DistantLight | Same. Angular extent and textured spherical caps are separate |
| Ray terminators | Scalar and vectorized differ | Runtime following scalar transmission-only semantics |
| IES | Runtime | Runtime on rect, disk, spot and sphere with geometric light sampling |
| Mesh and portal lights | Runtime | Mesh runtime with spherical triangle sampling and reverse PDF | Up to 128 fixed untextured triangles with rigid emitter motion. Portal missing |
| Decay, intensity, rod, barn doors, color ramp, combine in five modes | Runtime | Runtime |
| Combine inside combine | Runtime | Runtime, 36 left and 13 right nested groups tested. Limits of 128 groups deep and 16 live partial results |
| Path selection for intensity filters | Runtime | Runtime for all six indirect modes |
| Cookie, VDB | Runtime | Runtime for original map projection, v2 image, spherical, blur and combined cookies. VDB missing |
| Volume Amount | Source, held on a branch | Missing |

## 6. Pictures

| | CPU | Native Metal |
| --- | --- | --- |
| Beauty, alpha, depth, normals, position, albedo, light path layers, light groups | Runtime | Runtime |
| Cryptomatte with names, from husk and the MoonRay node | Runtime, Direct only | Runtime, Direct only |
| Deep | Runtime, Direct only | Missing, drawn by GPU + CPU |
| dSdx, dSdy, dTdx, dTdy and wireframe | Runtime | Runtime on perspective and orthographic quads including skew UVs |
| Motion vectors, dPds and dPdt | Runtime | Runtime for camera and mesh tests, outer instance motion |
| Primary D, RD and TD albedo and color | Runtime | Runtime for average or sum |
| Primary G, RG, TG, M, RM and TM albedo, color, normal, roughness and matte | Runtime | Runtime on glass and metal. Zero channels inconclusive |
| Primary emission, D normal and matte, SS radius, normal, color and matte | Runtime | Runtime including both diffusion profiles and walks |
| Unoccluded light paths | Runtime | Runtime on rect, total and diffuse |
| Primary visibility ratios | Runtime | Runtime for default and labeled paths. Partial coverage for mixed lobes |
| Primary material and geometry labels | Runtime | Runtime including combined selectors, missing labels and partitions |
| Secondary material, material LPE and lobe labels, heat map | Runtime | Missing |
| Adaptive sampling | Runtime | Runtime |
| Denoising in Direct | Runtime with tagged D.albedo and N, OIDN 2.5.1 | Native Metal husk runtime with beauty, albedo and both guides. Visible IPR unqualified |
| Denoising in Arras | Runtime | same |
| Auxiliary-only uniform products | Runtime, vectorized Direct husk, 20 each. No odd samples, zero output | Unqualified |
| Checkpoint and resume from Houdini | Missing | Missing |
| Nuke 18 beta terminal | DeepRead and flatten passed on CPU deep | Named Cryptomatte selection passed on native flat |

## Batch 53 candidates, switched off

Merged in `ff7be28` and unavailable in normal builds. Runtime evidence comes from `moonray` with the switches on, not Houdini.

| Feature | State |
| --- | --- |
| Overlapping scattering volumes | Refused, up to 0.74 percent darker red for an unknown reason. Box, mesh and VDB volumes are switched on since 31 December |
| Glowing volumes that light other objects | Missing, falls back |
| Curves, hair v3, hair maps and wrappers | Runtime. Multiple scattering lacks a useful fixture |
| VDB frustum light filters | Runtime |
| Deep images | Runtime against scalar CPU. IDs, presence and Nuke open |
| Maps, lights, cameras, glitter, Toon, checkpoints | Compiled only |

## 7. Performance on the M2, Veiled Face

See [Batch 52 measurements](batch-52/times.tsv). The state-output specialization at 6a905fd took 31.79 s first and 29.72 s warm, 64 spp. Its residual was 9.48%. Estimated equal-quality speed was 1.42× warm over the saved 16 spp vectorized run. The first run paid 1.95 s for programs. These are elapsed-time estimates on the saved benchmark crop, separate from visible HIP performance.

The following Batch 48 measurements are historical.

640 x 640, 16 samples, 4 threads, moonray command, Runtime.

| | CPU | GPU + CPU | Native Metal |
| --- | --- | --- | --- |
| Total time | 30.7 s | 29.9 s | 7.3 to 7.6 s |
| Noise | 10.6 % | 10.6 % | 14.4 % |
| Speed at equal noise | 1 | 1.03 | **2.2** |
| Peak memory | 0.68 GB | 0.97 GB | 1.16 to 1.21 GB |

Live numbers are in the [batch 48 report](batch-48/README.md), Arras and finished frame numbers in
[batch 47](batch-47/README.md). Older tables in `METAL.md` describe earlier stages and are history.
