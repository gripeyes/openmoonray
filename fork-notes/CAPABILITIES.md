# What exists, and how far it is proven

State after [batch 50](batch-50/README.md). **Installed is batch 46.** Batches 47–50 are locally merged and staged. Production qualification remains partial.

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
| Arras, CPU and GPU + CPU, live edits, crash recovery | Window | build of 28 December. Later batches Runtime only |
| Direct renderer, CPU and GPU + CPU | Runtime | batches 47, 48 |
| Native Metal, moonray command, Direct and Arras | Runtime | batch 48 |
| Geometry prepared without blocking Houdini, Direct | Runtime | longest call while dragging 6 ms |
| Two viewports, mode and renderer switch, pause, resize, open and close | Runtime | switches only from Direct |
| Undo and redo, filter handles, panels in batch 47 and 48 builds | Compiled | never seen in a window |
| Sessions of hours | Missing test | longest is 90 seconds with 700 edits, batch 47 |
| Max-class Macs | Missing test | |
| Cancel the preparation of one large mesh | Missing | |

## 2. Materials

The CPU column is the vectorized renderer.

| DwaBase feature | CPU | Native Metal | What refuses it |
| --- | --- | --- | --- |
| Lambert, EON, porous diffuse | Runtime | Runtime | diffuse roughness without EON or porous |
| GGX, Beckmann, second specular, metal | Runtime | Runtime | |
| Anisotropic metal and gloss | Runtime | Runtime | map on the direction, brushed glass |
| Measured, RGB optical and constant artist conductor films | Runtime | Runtime, including thickness maps | Varying artist optical colors, unresolved atlas intervals |
| Base dielectric and clearcoat films | Runtime | Runtime including thickness maps | Layer film, mapped IOR, coat on glass |
| Clearcoat with bending and absorption | Runtime | Runtime | on glass |
| Clearcoat darkening, roughening, internal reflections | Runtime | Missing | three `requireOff` in `addMaterial` |
| Fuzz, absorbing fuzz, LTC sheen | Runtime | Runtime | |
| Fuzz made of flakes or threads | Runtime | Missing | `fuzz_structure` |
| Glass, thin glass, own roughness and index | Runtime | Runtime | dispersion, nested priority |
| Translucency | Runtime | Runtime | live switching not tested |
| Physical layers, accurate, up to three, with grains, flakes, threads | Numeric and Runtime | Runtime | dense or varying particles, base other than plain pigment or metal |
| Physical layers, fast | Runtime | Missing | too bright by about 15 percent on the CPU, see `LAYERS.md` |
| Independent accurate layer normals | Runtime | Runtime for constants and supported map slots | Unsupported map graphs and bases |
| Polished pigment | Numeric and Runtime | Missing | `polished_pigment` |
| Glitter | Runtime | Missing | `show_glitter` |
| Microfacet normals | Numeric and Runtime | Missing | `microfacet_normals` |
| Toksvig normal filtering | Runtime | Runtime | |
| Directional normal filtering | Numeric and Runtime | Runtime for standalone full metal, covariance or slope moments | Mixed bases, coat, fuzz and layers. Without a normal map ISPC ignores covariance, scalar and Metal apply it |
| Iridescence | Runtime | Missing | `iridescence` |
| Skin: physical random walk, forward scattering, exit index | Runtime | Runtime | |
| DwaBase walk interior and fibers | Runtime | Runtime with constants and supported UV maps, shared SGGX sampling | Spatial maps evaluated at collision P need a volume evaluation context |
| Skin: diffusion, legacy walk, trace sets, crease attenuation | Runtime | Missing | bounces start at the entry point on the CPU |
| Presence, opacity, own normals for coat and fuzz | Runtime | Runtime | |
| Light sets per lobe | Runtime | Missing | |

| Other materials | CPU | Native Metal |
| --- | --- | --- |
| USD Preview Surface | Runtime | Runtime, constant normals and mirrored textures refused |
| Metal, Fabric, Velvet, Skin, Refractive, Toon, Emissive, Solid Dielectric | Runtime | Missing |
| Layer, Mix, Switch, TwoSided, Adjust, ColorCorrect | Runtime | Missing |
| Hair family | Runtime on balls, not on curves | Missing |
| MaterialX graphs | Runtime for nodes in `moonray/materialx_shaders/ShaderStatus.md` | Runtime for selected float and RGB math programs. Other nodes remain gated |

## 3. Textures

| | CPU | Native Metal |
| --- | --- | --- |
| ImageMap, ImageNormalMap, UDIM, mip levels, color spaces | Runtime | Runtime |
| Saturation, contrast and temperature of an ImageMap, turned normal maps, other coordinates than st | Runtime | Missing |
| ConstantColorMap, ConstantScalarMap, nested BlendMap | Runtime | Runtime with constant thresholds and image masks, within program limits |
| Bounded OpMap arithmetic, ClampMap and color corrections | Runtime | Runtime on selected graphs, 16 instructions and eight levels |
| Noise, ramp, triplanar, hex, layer and primvar maps | Runtime, not all compared | Missing |
| Displacement | Runtime | Runtime, it is done by the CPU in preparation |
| Autobump | Runtime | Missing |

## 4. Geometry

| | CPU | Native Metal |
| --- | --- | --- |
| Meshes, subdivision, primvars, single sided, visibility flags, light linking | Runtime | Runtime. Shadow sets not compared |
| Instances | Runtime | Runtime for reference offsets, picking and nested float and RGB output overrides. Vec2f and Vec3f compiled. Unconsumed custom keys remain gated |
| Curves, hair, points, spheres | Runtime | Missing |
| Volumes | not tested by this fork since batch 38 | Missing |
| Motion blur | Runtime upstream, not tested by this fork | Missing |

## 5. Lights and filters

| | CPU | Native Metal |
| --- | --- | --- |
| Rect, disk, sphere, cylinder, distant, dome, spot, pictures on rect and dome, spread, shaping, shadow distance | Runtime | Runtime |
| Curved clear-radius falloff | Runtime | Runtime for exponential up, exponential down and smooth |
| Pictures or shaping on distant, inward sphere and cylinder, ray terminators | Runtime | Missing |
| IES | Runtime | Missing |
| Mesh and portal lights | Runtime | Missing |
| Decay, intensity, rod, barn doors, color ramp, combine in five modes | Runtime | Runtime |
| Combine inside combine | Runtime | Runtime, eight group levels maximum |
| Cookie, VDB, filters for some paths only | Runtime | Missing |
| Volume Amount | Source, held on a branch | Missing |

## 6. Pictures

| | CPU | Native Metal |
| --- | --- | --- |
| Beauty, alpha, depth, normals, position, albedo, light path layers, light groups | Runtime | Runtime |
| Cryptomatte with names, from husk and the MoonRay node | Runtime, Direct only | Runtime, Direct only |
| Deep | Runtime, Direct only | Missing, drawn by GPU + CPU |
| Primary D, RD and TD albedo and color | Runtime | Runtime for average or sum |
| Other material and visibility layers, unoccluded paths, material labels, motion, wires, heat map | Runtime | Missing |
| Adaptive sampling | Runtime | Runtime |
| Denoising in Direct | Runtime with tagged D.albedo and N, OIDN 2.5.1 | Native Metal husk runtime with beauty, albedo and both guides. Visible IPR unqualified |
| Denoising in Arras | Runtime | same |
| Auxiliary-only uniform products | Runtime, vectorized Direct husk, 20 each. No odd samples, zero output | Unqualified |
| Checkpoint and resume from Houdini | Missing | Missing |
| Nuke 18 beta terminal | DeepRead and flatten passed on CPU deep | Named Cryptomatte selection passed on native flat |

## 7. Performance on the M2, Veiled Face

**Historical batch 48 estimates below.** Use the [batch 50 total-time comparison](batch-50/README.md) for current decisions. Warm native Metal at 64 spp took 27.54 s with 10.03% error. The estimated equal-quality ratio was 1.36× over vectorized CPU.

640 x 640, 16 samples, 4 threads, moonray command, Runtime.

| | CPU | GPU + CPU | Native Metal |
| --- | --- | --- | --- |
| Total time | 30.7 s | 29.9 s | 7.3 to 7.6 s |
| Noise | 10.6 % | 10.6 % | 14.4 % |
| Speed at equal noise | 1 | 1.03 | **2.2** |
| Peak memory | 0.68 GB | 0.97 GB | 1.16 to 1.21 GB |

Live numbers are in the [batch 48 report](batch-48/README.md), Arras and finished frame numbers in
[batch 47](batch-47/README.md). Older tables in `METAL.md` describe earlier stages and are history.
