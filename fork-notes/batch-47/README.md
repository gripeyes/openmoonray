# Batch 47: speed, a direct Solaris renderer and what each mode is worth

29 December 2026, on an M2 with 16 GB, Houdini 22.0.508. Built and staged, **not installed**.
"Renderer" means measured in a running renderer without a Houdini window. "Numeric" means a separate test program.
"Source" means code only. **Nothing here was tried in a real Houdini window yet.** No Max-class Mac was available.

## In short

- **Direct renderer** (menu "Moonray (Direct)"): it showed a black picture before. Now it passes the same tests as
  Arras, finishes a picture 13 percent sooner and needs about half the memory. Arras stays the default.
- **Smoother dragging in Arras**: it was limited to 12 pictures per second. Now 24, up to 60 on request.
  The finished picture takes 8 to 13 percent longer for it.
- **Old and new layered materials** render two to 2.5 times faster on the CPU, same picture.
- **Dense subdivided meshes** start 40 percent sooner and follow an edit 40 percent sooner, same picture.
- **Two viewports** no longer restart each other for ever. The installed version has this fault with Arras too.
- **GPU + CPU** saves about 14 percent time and 25 percent CPU on the sculpture. Metal overlap and scene updates stay off.
- **All on the GPU** is 2.3 to 2.7 times faster than four CPU cores on the real sculpture mesh, in a separate test.

## 1. What was there already

| Capability | State before | Now |
| --- | --- | --- |
| Metal rays with CPU shading (XPU) | installed, chosen with Render On | same |
| Metal overlap, scene update | merged, off | measured, stay off |
| GPU compaction, shared queues, memory budget, fallback for unsupported geometry | merged, on | same, not touched |
| Arras backend | installed, default | same, fault with two viewports fixed |
| Direct backend | in the menu as "Moonray (Debug)", black picture | works, opt-in |
| All-GPU path | separate test on balls | separate test on the real mesh |
| Accurate layers, ISPC against C++ | equal speed in batch 46 | no second ISPC version was made |

## 2. What is new

| Topic | Branch | Default | Check |
| --- | --- | --- | --- |
| Renderer inside Houdini without helper processes | hdMoonray `feature/direct-solaris-renderer`, moonray `feature/embedded-render-driver` | opt-in | Renderer |
| 24 pictures per second instead of 12 in Arras | hdMoonray `perf/viewport-picture-rate` | on | Renderer |
| Invalid sampling mode is an error, not the end of the program | moonray `fix/sampling-mode-exit` | on | Source |
| Denoising and the full settings panel for it | hdMoonray `feature/direct-denoise` | off | Renderer |
| One camera per scene instead of one per process | hdMoonray `feature/direct-solaris-renderer` | on | Renderer |
| Faster reflectance of layered materials | moonshine `perf/layer-reflectance` | on | Numeric and renderer |
| Cheaper sampling and light timers | moonray `perf/sampling-overhead` | on | Renderer, scalar pictures bit identical |
| Faster preparation of subdivided meshes | moonray `perf/subdivision-prep` | on | Renderer, pictures bit identical |

### How the direct renderer works

One thread owns MoonRay: it prepares, starts, stops and deletes. Each viewport is a session with its own scene. The
sessions share one film, the last edited one goes first and the others keep their last picture until it is their turn.
Houdini changes the scene only while nothing renders. Closing the last viewport ends the engine and its threads.
[Stress test](live/stress.cc), [sculpture test](live/heavy.cc).

## 3. Measured

### Veiled Face, 480 x 480, 168,000 faces

Pictures per second while dragging, with 10 edits per second. "Pause" is the longest time the host had to wait.

| | Direct, vectorized | Direct, GPU + CPU | Direct, scalar | Arras, vectorized | Arras, GPU + CPU |
| --- | --- | --- | --- | --- | --- |
| First picture | 383 ms | 493 ms | 236 ms | 857 ms | 1030 ms |
| Light, camera, material | 52, 53, 53 | 43, 41, 40 | 55, 57, 56 | 18, 16, 12 | 16, 17, 12 |
| The same with Max FPS 60 | | | | 52, 52, 59 | 44, 42, 59 |
| Light edit to new picture, middle | 50 ms | 55 ms | 45 ms | 87 ms, 59 at Max FPS 60 | 100 ms, 53 at Max FPS 60 |
| Moving geometry | 7 | 2 | 7 | 7 | 4 |
| **Pause while moving geometry** | **184 ms** | **216 ms** | **152 ms** | **5 ms** | **2 ms** |
| Memory, all processes | 571 MB | 841 MB | 513 MB | 1305 MB | 1580 MB |

Most of the difference while dragging was the limit of 12 pictures in Arras, not the architecture.

### Time to the same finished picture, 960 x 960, one sample per pixel, vectorized

| | Seconds, middle of 3 | CPU seconds |
| --- | --- | --- |
| Direct | 7.1 | 32 |
| Arras, 12 pictures per second | 8.1 | 40 |
| Arras, 24 | 9.2 | 45 |
| Arras, 60 | 9.3 | 50 |

One clean round. In the first round Arras 12 ran next to another test by mistake and does not count.

### Long session on the sculpture, 90 seconds, about 700 edits of light, camera, material and position

| | Memory after 15 s | after 90 s |
| --- | --- | --- |
| Direct, vectorized | 562 MB | 567 MB |
| Direct, GPU + CPU | about 810 MB | 815 MB |
| Arras, vectorized | 1299 MB | 1317 MB |
| Arras, GPU + CPU | 1549 MB | 1364 MB |

No leak in 90 seconds. Switching six times between both renderers in one process: 307 to 321 MB, same picture.
Longer sessions were not measured.

### Dense version of the sculpture

| | Before | After |
| --- | --- | --- |
| First picture, direct | 7.6 s | 4.5 s |
| Pause per geometry edit, direct | 1.7 s | 1.0 s |
| The same in Arras | not measured | 2 ms, worst 83 ms |

Most of the time went into tables that are rebuilt for every edit. They now use flat memory, and OpenSubdiv works next
to our own analysis. What is left is spread out, much of it inside OpenSubdiv.

### Layered materials, CPU cycles in billions

| Scene | Installed scalar / vectorized | New |
| --- | --- | --- |
| Accurate layers | 100 / 103 | 48 / 51 |
| Old layered materials | 27.8 / 27.6 | 10.9 / 12.7 |
| Fibers | 20.4 | 18.4 |

The reflectance of a layer took 128 random draws per shading point, 9.1 microseconds. It is now a short fixed sum, 0.25
microseconds, and more exact: largest error 0.0000014 instead of 0.057.

### Metal on the sculpture, 320 x 320, three runs each, seconds

| | Time | CPU seconds |
| --- | --- | --- |
| CPU vectorized | 11.6, 10.7, 13.4 | 40.5, 40.8, 49.6 |
| GPU + CPU | 9.4, 10.9, 10.3 | 28.6, 32.2, 33.2 |
| GPU + CPU with overlap | 9.4, 10.6, 10.4 | 31.0, 34.8, 36.5 |

`MOONRAY_METAL_OVERLAP` gives nothing. `MOONRAY_METAL_UPDATE` is correct and gives a few more pictures per second while
geometry moves (3.0 against 1.7), but had one gap of 1.4 s and needs 1851 against 1179 MB on the dense sculpture. The
pause of the host is CPU preparation, not the GPU. Update was measured with the direct renderer, overlap with the standalone one.

### All on the GPU, real sculpture mesh, 256 x 256, 8 samples, median of 5, milliseconds

| Material | Triangles | 4 CPU cores with Embree | GPU, one kernel | GPU, queues | Gain |
| --- | --- | --- | --- | --- | --- |
| EON | 335,000 | 213.5 | 92.0 | 78.5 | 2.7 |
| GGX and EON | 335,000 | 228.5 | 105.4 | 88.0 | 2.6 |
| Coat and base | 335,000 | 206.1 | 100.3 | 88.8 | 2.3 |
| EON | 1,342,000 | 232.1 | 95.6 | 90.3 | 2.6 |
| GGX and EON | 1,342,000 | 237.3 | 108.3 | 99.5 | 2.4 |
| Coat and base | 1,342,000 | 232.3 | 108.7 | 100.0 | 2.3 |

The tree is 26 or 103 MB and takes 86 to 356 ms to build, Embree needs 26 to 107 ms. Mean colors agree within 0.0012
percent. On the finer mesh that is up to 4.3 standard errors, so there is a real but tiny difference: 6 of 655,360
first hits differ on the normal mesh, 38 on the fine one. [Test](resident-mesh). It has flat
triangles, one rectangle light, six bounces and three simple materials. No textures, no smooth normals, no MoonRay
scene. The CPU side uses single rays and four threads.

## 4. Is the direct renderer ready for production?

**Not as the default. Good as an opt-in for lighting and look work.**

| Check, without a Houdini window | CPU vectorized | GPU + CPU |
| --- | --- | --- |
| Light, material, camera, geometry edits, delete and undo | pass | pass |
| Pause, 30 fast pauses, restart, reload textures | pass | pass |
| Resizing, two viewports, opening and closing up to 12 times | pass | pass |
| Denoising on, off, while dragging, with two viewports | pass | passed 4 of 5 times, see below |
| Depth, normal, primId, instanceId, elementId layers | pass | not run |
| Switching to Arras and back | pass | not run |
| Final render with husk | pass, same picture as installed | not run |

Three reasons for keeping Arras as the default:

1. Houdini waits while geometry is prepared: 0.2 s on the sculpture, 1 s on the dense version. The preparation cannot be
   interrupted without damaging the scene.
2. A crash in MoonRay takes Houdini down. With Arras only the helper process ends.
3. It has not been used in a real Houdini window yet.

Arras cuts depth to about 160 steps on the test scene, the direct renderer keeps over 9,000. Use the direct one if
depth is used for compositing in the viewport.

## 5. Limits, regressions and mistakes

- Denoising on the GPU: one run did not finish within 9 seconds after the switch from a large to a small viewport. Four
  more runs passed. The cause was not found, the Mac was in use at the time.
- The direct renderer denoises without albedo and normal guides.
- Reading Houdini's panels: the commit message of `feature/direct-denoise` says the adaptive settings of the old direct
  panel were disabled when they were needed. That is wrong. The number is the place in the menu, so the rule was right.
  A change based on this was made, failed its test and was dropped.
- Tried and dropped: a different random shift in the ISPC sampler and inline exp in the layer walk. No gain.
- Queue sizes make no measurable difference.
- Embree takes 35 percent of the CPU time and is built for 4 lanes only. An 8 lane build may help and needs a new
  dependency build.
- Cryptomatte through Hydra has no usable data, deep images cannot be written from Houdini. Both as before.
- The hdMoonray picture tests ("hats") cannot run here, usdrecord does not find the renderer.
- Not done: real Houdini window, light filter handles by hand, texture and UDIM edits in the direct renderer, LPEs,
  sessions of an hour, Max-class Macs, textures or smooth normals in the all-GPU test.
- Texture, UDIM and displacement edits use the same code as in Arras but were not tested separately.

## 6. Which mode is worth it on an M2

| Mode | Use it |
| --- | --- |
| CPU vectorized | Default. Steady, nothing to think about |
| GPU + CPU | Yes for heavy scenes: a little faster and a quarter less CPU, so Houdini has more room. Needs about 250 MB more |
| CPU scalar | As fast as vectorized now, because the CPU has narrow lanes. Good for checking |
| Direct | Yes for light, camera and material work. Not for editing dense geometry |
| Arras | Default, the safe one |
| Metal overlap, scene update | No. Leave off |
| All on the GPU | Not usable yet. The most promising way to a large gain |

Next for the all-GPU path, in this order: smooth normals and textures, MoonRay's own lights and scene, then a switch per
scene that falls back to the CPU for anything it cannot do.

## Tests in this folder

[live](live): lifecycle and speed without a window. [resident-mesh](resident-mesh): the all-GPU test.
