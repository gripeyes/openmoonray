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

- No visible Houdini window was tested: the Mac was in use. The [batch 52 crash at quit](../batch-52/quit-crash/README.md) is still open.
- A crash in Direct ends Houdini in the viewport. Renders to disk run in their own process.
- The viewport reads volumes only from `.vdb` files. Smoke straight from SOPs fails there (`op:` path, read in `volume.cc`). Save it and load it with a Volume LOP. Render to Disk saves it by itself.
- Maps that need a projector, a reference position or another node were only loaded, not judged.
- Deep images, long sessions and Portal and Mesh lights were not repeated here.

`tools/make_scenes.py` makes the scenes in hython, `tools/accept.sh MODE direct SCENE...` renders them, `tools/render_node.py` presses the render node, `tools/speed.sh` times Veiled Face. They expect the scratch folder `final`.
