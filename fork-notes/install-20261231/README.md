# Installed for daily work, 31 December 2026

The owner asked for a usable install, not a full Metal port. `/Applications/MoonRay/installs/openmoonray` now holds everything merged up to batch 53. The switches of the untested batch 53 Metal features stay off. Batch 46 is kept as `openmoonray-before-live-20261231-173614`.

## What was added

| Change | Where |
|---|---|
| A closed mesh with only a volume shader renders as a volume. It had the error material and looked solid | hdMoonray `84daf47` |
| GPU (Metal) in the viewport display options | hdMoonray `6c2a8d3` |
| MoonRay node: Renderer menu, Direct by default, Arras optional. MoonRay Volume Box in the Tab menu. Render Setup uses Direct | moonray_dcc_plugins `13a793a` |
| `tools/native/build.sh` regenerates `.in` files and stages the Python tools, the shelf and all Moonshine plugins. It skipped them before | super-repo |

## What was checked

| Check | Result |
|---|---|
| Parameters of 130 material, map, filter and volume nodes against the shader classes | complete. Left out are ramp arrays (written by the ramp controls), transforms and light set links |
| 21 scenes made from the Houdini nodes, Direct CPU and Direct GPU (maps on the CPU only): all materials, displacement, seven light filters, six light types, volume box, VDB smoke, hair | finish, finite, GPU and CPU means agree within about 1 percent. Hair, smoke, the volume box and the material sheet fall back to GPU + CPU |
| Install check with the normal preferences, Veiled Face through Arras | vectorized, xpu and metal give the same mean |
| Live edits without a window, installed Direct, CPU and GPU: pause, resize, denoise, layers, geometry, look, two views, mode and renderer switch | ALL PASS, six groups |
| MoonRay node, Render to Disk, normal preferences with OCIO | Direct CPU, Direct GPU with Cryptomatte, Arras. Normal, light pass and three Cryptomatte layers are in the file |

Veiled Face, husk, 144 samples, total time, one run each:

| | CPU | GPU + CPU | GPU (Metal) |
|---|---|---|---|
| Direct | 14.8 s | 15.2 s | **5.5 s** |
| Arras | 13.7 s | 14.4 s | 5.4 s |

These are equal samples, not equal noise. The GPU has more noise per sample, see [CAPABILITIES](../CAPABILITIES.md) section 7.

## Limits

- Visible windows were tested later the same day, see below. The [batch 52 crash at quit](../batch-52/quit-crash/README.md) did not return in those sessions, but its cause is still not confirmed.
- Solved below: the first GPU (Metal) render of a new mix of shader features compiles its GPU programs. For the material sheet the viewport stayed empty for over a minute, and a first render to disk took 69 s instead of 14 s. The result is saved in `~/Library/Caches/MoonRay`, so later sessions start at once. The CPU does not have this wait.
- A crash in Direct ends Houdini in the viewport. Renders to disk run in their own process.
- The viewport reads volumes only from `.vdb` files. Smoke straight from SOPs fails there (`op:` path, read in `volume.cc`). Save it and load it with a Volume LOP. Render to Disk saves it by itself.
- Maps that need a projector, a reference position or another node were only loaded, not judged.
- Deep images, long sessions and Portal and Mesh lights were not repeated here.

## Later on 31 December: Atmosphere, time limit and visible windows

Only two node files changed in the install, from moonray_dcc_plugins `1425f5d`: the new MoonRay Atmosphere, and the MoonRay node with Limit Time and Save Snapshots. The renderer is the same, so the older backup stays valid.

| Visible Houdini Indie, Direct | Result |
|---|---|
| Artist session, normal preferences, Render On Auto: looks, layers, fog, handles, seven filters, texture builder, Render to Disk, quit | all pass |
| The same, GPU (Metal), first time | six picture checks failed while the GPU programs compiled |
| The same, GPU (Metal), second time | all pass but the first fog picture, which was captured too early. The test now waits longer and was not repeated on the GPU |
| Veiled Face, staged build, CPU and GPU, 28 live edit checks each | all pass. The runner's own log check could not confirm the engine on CPU, nor a full native frame on GPU |

No crash logs in any of them. Fog falls back to GPU + CPU in GPU (Metal).

Fog in a hall, 480x270, 25 samples, 4 threads, one run each:

| No fog | Even fog | Even fog, 1 light sample instead of 4 | Fog with noise |
|---|---|---|---|
| 6.5 s | 22 s | 13 s | 51 s |

`tools/make_scenes.py` makes the scenes in hython, `tools/accept.sh MODE direct SCENE...` renders them, `tools/render_node.py` presses the render node, `tools/speed.sh` times Veiled Face. They expect the scratch folder `final`.

## Evening of 31 December: GPU start and fog on the GPU

| Change | Where |
|---|---|
| A viewport draws with GPU + CPU while its GPU programs are made in the background, and moves to the GPU at the first change after that. husk still waits | moonray, hdMoonray |
| A saved program that can do more than the scene needs is used at once | moonray |
| The ray tracing programs are saved too | moonray |
| `fork-notes/tools/precompile_gpu.sh` makes four everyday sets ahead of time | super-repo |
| Even fog on the GPU, with depth and ids as the viewport needs them | moonray |
| Houdini sends still objects with two equal motion samples. They no longer count as moving, which had kept fog off the GPU | hdMoonray |
| Max Volume Depth in the viewport display options starts at 1, as in the renderer. It was 5 | hdMoonray |
| The reason for a fallback names the exact cause | moonray |
| Handles for the fog node | moonray_dcc_plugins |

**After an install or a macOS update** run `fork-notes/tools/precompile_gpu.sh`. It took 4.5 minutes: 39 s for metals, glass, coats, fabrics, maps and light filters, 60 s for those with fog, 35 s with skin, 135 s for physical layers with flakes. One set with everything was not done after 6 minutes, so do not merge them. Values such as roughness, color or a texture never need a new program. A new kind of feature may: the viewport then keeps drawing on GPU + CPU.

| Measured, 4 threads, one run each | |
|---|---|
| Material sheet, app unknown to Metal, programs made ahead | first picture 4.2 s after the start, finished 5.0 s, 384x96 |
| Even fog, 480x270, 25 samples, husk in total | GPU 7.5 s, CPU 24.6 s. Render alone on the GPU 4.1 s |
| Average of that picture, GPU and CPU | 0.031949 and 0.031955 |
| Depth and ids of that picture against the CPU | largest depth difference 0.00002. Ids differ in 0.08 percent of the pixels |
| Material sheet in a Houdini window, switching to Direct | first picture after 4.5 s, 5.4 s with an empty Metal cache, 7.1 s in the full session on the installed version |

The full artist session on GPU (Metal) passes on the installed version: looks, layers, fog, handles, seven filters, texture builder, Render to Disk and quit, no crash logs. Only the noise fog fell back to GPU + CPU.

Open points:

- Two earlier staged sessions failed. In one Houdini drew no new frames, probably because another window covered it. The other ran right after the programs were made, and the material sheet was empty for more than ten seconds. The cause was not found, and it did not return in the three later starts that were timed.
- Until a first picture arrives Houdini may show an old picture from graphics memory.
- The handles' arithmetic is checked, and they are drawn in the viewport. Dragging with a real mouse was not tested, simulated mouse events did not reach them.
- The previous install is `openmoonray-before-live-20261231-202019`.
