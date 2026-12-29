# Batch 48: MoonRay with whole light paths on the GPU

29 December 2026, on an M2 with 16 GB, Houdini 22.0.508. Built and staged, **not installed**.
"Renderer" means measured in a running renderer without a Houdini window. "Numeric" means a separate test program.

**Not done:** the visible Houdini window was not tested, because the owner was working on the Mac. No Max-class Mac was
available. The hats picture tests cannot run here, their files are missing.

## In short

- New mode **GPU (Metal)** in Render On. Camera rays, hits, materials, textures, lights, light filters, skin, bounces and
  image layers stay on the GPU. The CPU prepares the scene and writes the film. Auto is still the CPU.
- It draws only what it can draw correctly. Anything else sends the whole frame to GPU + CPU, and the log says why.
- **Veiled Face, same quality: about 2.2 times faster than the CPU.** Same sample count: 4 times faster, with more noise.
- The CPU is nearly free while it renders: 0.3 cores instead of 4.
- Editing the sculpture does not block Houdini: 6 ms at most per call while dragging. Opening the view
  held it 50 to 480 ms, in four runs.
- Cryptomatte, light path layers and deep images work from Houdini through the direct renderer.

## 1. Measured on the sculpture

### One picture, 640 x 640, 16 samples, 4 threads, moonray command

| | CPU vectorized | GPU + CPU | GPU (Metal) |
| --- | --- | --- | --- |
| Total time | 30.7 s | 29.9 s | 7.6 s |
| Noise against a 196 sample GPU picture | 10.6 % | 10.6 % | 14.4 % |
| Speed at equal noise | 1 | 1.03 | 2.2 |
| Average color against that picture | -0.12 % | -0.14 % | +0.01 % |
| Peak memory | 0.68 GB | 0.97 GB | 1.21 GB |

GPU sampling patterns are less even than the CPU's, hence more noise for the same samples. An interim note said 3.3 times.
That compared GPU render time alone with total CPU time, before glass, skin and layers were added.
Scalar takes 7.1 s for 4 samples, so about as long as vectorized.

### Editing, 480 x 480, 10 edits per second

Pictures per second. The test only counts a picture whose average color changed, so small material edits count too low.

| | Direct CPU | Direct GPU + CPU | Direct GPU | Arras CPU | Arras GPU + CPU | Arras GPU |
| --- | --- | --- | --- | --- | --- | --- |
| First picture | 327 ms | 411 ms | 787 ms | 743 ms | 918 ms | 1188 ms |
| Light | 57 | 52 | 19 | 26 | 26 | 19 |
| Camera | 59 | 52 | 18 | 25 | 25 | 19 |
| Material | 77 | 81 | 10 | 24 | 24 | 6 |
| Moving the veil | 9.8 | 8.5 | 9.5 | 8.2 | 6.5 | 5 |
| Memory with helpers | 739 MB | 1009 MB | 1252 MB | 1101 MB | 1498 MB | 1845 MB |

The CPU shows more, rougher pictures per edit. The GPU shows one or two. **For dragging, the CPU modes are still
smoother. For a finished picture, use the GPU.** Drags in batch 47 moved the hidden face and are not comparable.

### What made it faster

| Change | Before | After |
| --- | --- | --- |
| Features a scene does not use are left out of the GPU program | 9.6 s | 6.6 s |
| Images are read in strips | 3.1 GB | 1.2 GB |
| Moved meshes are adjusted, not rebuilt | 53 ms | 13 ms |
| Meshes that did not change keep their data | 42 ms | 27 ms |
| An outdated picture is dropped | 30 ms | 2 to 5 ms |
| GPU programs are saved, and made in the background when a material needs more | 16 s | 0.5 s |

The first start after an update still makes the programs once: 8 to 19 s without a picture. Houdini stays usable.

## 2. Same picture as the CPU

Average color, GPU against CPU vectorized, balls under one or more lights. Renderer.

| | Difference |
| --- | --- |
| Diffuse, EON, porous, gloss, fuzz, translucent, clearcoat | +0.05 to +0.21 % |
| Metal, measured metal and film | +0.29, +0.31 % |
| Glass, skin | +0.10 %, -0.15 to +0.04 % |
| Physical layers, one to three | +0.07 to +0.20 % |
| Rect, sphere, cylinder, spot, spread, shaping | -0.04 to +0.33 % |
| Dome with a picture, 400 samples | -0.03 % |
| Opacity | +0.45 % |
| Combined light filters, five modes | +0.13 to +0.38 % |
| Visibility flags, one sided, light linking | +0.05 % |
| Instances without values of their own, one and two levels | +0.09 to +0.57 %, with brushed metal in it |
| Light filters | +0.12 to +0.21 % |
| Light path layers | +0.10 to +0.18 % |
| Cryptomatte coverage per object | within 0.02 %, same ids |
| Strongly brushed metal under two lights | +0.4 to +0.7 % |

For brushed metal the GPU is right: both lights together equal the sum of each alone within 0.2 percent. The CPU loses 0.9
to 1.5 percent there. That is an old CPU fault, its cause was not found and it was left alone.

Scalar pictures of physical layers, porous and measured metal are identical to the installed version. Vectorized differs
from itself by as much from run to run, so it cannot be proven that way.

## 3. What goes to GPU + CPU instead

- **Materials**: glitter, fast (not accurate) physical layers, polished pigment, microfacet normals, iridescence, brushed
  glass, film on anything but measured metal, dispersion, clearcoat on glass, clearcoat darkening, roughening and internal
  reflections, fuzz structure, diffusion skin, legacy random walk, light sets per lobe, nested priority. Materials other
  than DwaBase and USD Preview Surface.
- **Lights**: IES, mesh and portal lights, cookie and VDB filters.
- **Geometry**: hair and curves, points, volumes, motion blur, autobump, instances with values of their own. That is
  every instance from Solaris, because each gets a shadow offset by default.
- **Pictures**: deep, material layers, heat map, checkpoint and resume, several machines, sharp pixel filters.
- **Textures**: maps other than ImageMap, ImageNormalMap and the USD texture. So MaterialX graphs go to GPU + CPU.

One such object is enough to send the whole frame there. This list is the main thing left to do.

## 4. Faults fixed on the way

| Fault | Where |
| --- | --- |
| A deleted material stayed in the picture until the view was reopened. Every mode. The installed version has the same code | hdMoonray |
| Denoise switched on after the picture was finished did nothing in Arras. The installed version has the same code | hdMoonray |
| Prepared pictures were thrown away while dragging | hdMoonray |
| Cryptomatte wrote no usable data from Houdini. Three layers now, with ids and names | hdMoonray, RenderVars node |
| The render node had no way to Cryptomatte. It now takes the direct renderer when Cryptomatte is asked for | render node |
| Physical random walk skin started bounces where the light entered, not where it left | moonray, CPU and GPU |

Diffusion and legacy random walk still start bounces at the entry point on the CPU.

New faults of this batch, found by its own tests and fixed: a crash with adaptive sampling, id layers with one value, and
no picture in Arras while the programs were made.

## 5. Tests

| Test | Result |
| --- | --- |
| Direct GPU: edits, geometry, pause, resize, two views, eight open and close cycles, denoise, layers, mode and renderer switch | pass |
| Arras GPU: same without layers and switches | pass |
| New: UDIM, texture, displacement, material color, assignment, deletion and return | pass, direct CPU, GPU, GPU + CPU and Arras CPU |
| New: moved and turned objects against a fresh view | pass, direct GPU, GPU + CPU and Arras GPU |
| New: switching material features on while rendering, with and without saved programs | pass |
| 7 hdMoonray unit tests | pass |
| Physical layers test program | all checks pass, then the test program itself crashes on exit in TBB |
| RenderVars node, 40 layers | pass |
| Render node to disk, GPU mode and Cryptomatte, in Houdini's Python | pass |

The tests, scenes and how to run them are in [TESTING.md](../TESTING.md).

## 6. Still open

- One look in a real Houdini window: edits, undo, handles of light filters, two viewports, closing.
- Long sessions of hours. Eight open and close cycles showed no growth.
- One unexplained GPU denoise timeout from batch 47 did not come back, and was not explained.
- Aux-only layers can still crash. The direct renderer denoises without guides.
- A crash in the direct renderer takes Houdini down. Arras does not.
- Deep and Cryptomatte need the direct renderer. Deep is drawn by the CPU modes.
- Metal overlap and scene update stay off, as measured in batch 47.
