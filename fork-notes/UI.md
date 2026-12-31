# MoonRay in Houdini: every panel and its rules

Sources are in `moonray/moonray_dcc_plugins`. Generated files must match their script.

| What the artist sees | Built by | Result |
| --- | --- | --- |
| **MoonRay** render node | `scripts/build_moonray_render.py` | `otls/Lop::DW_MOONRAY::moonray::1.hda` |
| MoonRay RenderVars | `scripts/build_moonray_rendervars.py` | HDA |
| MoonRay Light Filter, one menu entry per filter | `scripts/build_moonray_lightfilter.py`, `moonray_light_filter_state.py` | HDA with viewport handles |
| MoonRay Atmosphere | `scripts/build_moonray_atmosphere.py` | HDA with viewport handles from `scripts/moonray_atmosphere_state.py` |
| MoonRay Weathering | `scripts/build_moonray_weathering.py` | SOP. Writes `weather_runoff`, `weather_pool`, `weather_deposit`, `weather_wear` and `weather_growth`, optional relief. Age, Growth and a Textures folder that saves the masks as images |
| MoonRay tabs on Render Settings, lights, Render Geometry Settings, cameras | `scripts/update_hdas.py`, `solaris_panel_layout.py` | `soho/parameters/HdMoonrayRendererPlugin_*.ds` |
| Material nodes | `update_hdas.py`, `solaris_panel_layout.py` | `otls/Vop::DW_MOONRAY::*.hda` |
| Layers and fibers on materials | Physical Layers on DwaBase: Accurate Layers, and Particles with Particle Roughness per layer. Fibers and Fiber Direction with random walk on DwaBase, Skin, Toon and SolidDielectric | same files |
| Tab menu tools | `python3.13libs/moonray_tools.py`, `toolbar/MoonRayTools.shelf` | |
| Material builder, presets and texture controls, painted layers | `moonray_material_builder.py`, `moonray_material_controls.py`, `moonray_layers.py` | |
| Nodes hidden from the menu | `houdini/OPcustomize` | |

## MoonRay render node

Render to Disk, MPlay, Background and Controls are at the top, then the frame range.

| Group | Settings |
| --- | --- |
| Common Settings | output picture, camera, resolution, Render On, denoise, uniform or adaptive sampling, Limit Time (stops each frame after so many seconds and saves it) |
| Quality | light, surface and subsurface samples, light sampling, texture blur, fireflies |
| Bounces | all, diffuse, glossy, mirror and glass, volume, hair, presence, subsurface, thresholds |
| Camera and Scene | motion blur, depth of field, displacement, subsurface, shadows, subdivision limit |
| Volumes | quality, samples, overlap |
| Image Planes | alpha, depth, normal, position, albedo, five light passes, more render vars, pixel filter |
| Advanced | USD paths, texture cache, scene scale, snapshots of the unfinished picture, skip existing frames, wait |

Renderer: Direct (default) or Arras (Separate Process). Render On: Auto (CPU), GPU (Metal), GPU + CPU (XPU), CPU (Vectorized), CPU (Scalar). GPU (Metal) falls back to
GPU + CPU for scenes it cannot draw. With Cryptomatte in Extra Render Vars the node uses the direct renderer. Auto leaves the choice to the viewport
display option. Pixel filters: Box, Cubic and Quadratic B-Spline, Triangle, Gaussian, Blackman-Harris.

How it avoids conflicts with USD and Hydra:

- It is a wrapper, not a second translation. It makes a standard RenderSettings prim, one RenderProduct and
  standard RenderVars. hdMoonray reads them like those of Houdini's own nodes.
- Camera, resolution, motion blur and depth of field use the USD attributes, not MoonRay copies.
- A setting is written only when it differs from its default. Values from earlier nodes stay. To force a default
  over an earlier value, use Render Settings and choose Set or Create.
- The settings read their defaults and menus from the Render Settings panel, so the two cannot drift apart. Build
  the panel first, then this node.

The first MoonRay settings node was removed because it wrote every setting on each cook and tracked render nodes
through callbacks. Do not go back to that.

## Atmosphere

MoonRay Atmosphere is one LOP that fills a box with even fog. It writes a cube, a material and a BaseVolume shader. The camera may be inside.

| Control | Meaning |
| --- | --- |
| Visibility | distance in scene units after which 5 percent of the view is left. Attenuation is 3 / Visibility |
| Color, Scatter Direction | scattering color, and forward or backward scattering |
| Glow | brightness that thick fog reaches by itself, scaled with the density |
| Fit to Scene | puts the box around all geometry and the cameras |
| Noise | off by default. A NoiseMap on the attenuation color, baked at an eighth of the noise size, at most about 4 million voxels |

Handles, with the node selected and the Handles tool (Enter) on: the transform handle moves the box, a dot on each side resizes it with the other side fixed, a dot on a line sets Visibility, and with Noise on a dot on a ring sets Noise Size. Scrolling on a dot changes Visibility. They hide for transform orders other than Scale Rot Trans.

The cube is marked as a plain polygon mesh. Without that husk subdivides it into hundreds of thousands of triangles, which is slow on the CPU and too much for the GPU. MoonRay Volume Box does not do that yet.

GPU (Metal) draws even fog. Noise and Glow use GPU + CPU.

Without a map BaseVolume is homogeneous, so nothing is baked and rays are not marched. Noise costs about twice as much. Light Samples in the Volumes tab of the MoonRay node is the main speed control. NoiseMap's `color` switch makes three separate noises, so gray noise between two values keeps it off and uses `color_A` and `color_B`.

## Volume box

MoonRay Volume Box in the Tab menu makes a cube and a material with only a volume shader. Any closed mesh works the same way: a material with a volume output and no surface.

## Light filters

Rod, Barn Door, Cookie, Color Ramp, Decay, Intensity and VDB. Handles in the viewport change the size, edge,
distance and falloff where the filter has them. Cookie has a projector. A filter is attached through Light Filters in Base
Properties of the light. The field of the same name in the MoonRay tab was never read and is hidden.

## Single and double sided

Both sides of geometry render by default. To hide back faces, set Side Type in Render Geometry Settings.

Batch 39's Houdini SDK probe showed that native USD sphere, cube, cone, cylinder and capsule omit `doubleSided` before the mesh conversion. Side Type remains the explicit control for those shapes. No duplicate sidedness control was added.

## Reference space and volume light controls

The reference-position fallback uses existing Houdini `rest` data when a mesh has no explicit `ref_P`. It leaves both the existing glitter space menu and the original `rest` attribute available. The next matched build needs a reference-space glitter check on deforming geometry.

The unmerged volume-light change prepares one **Volume Amount** control in MoonRay light Properties, a unitless multiplier with default 1. Its panel must come from `update_hdas.py` using metadata from the matching build. Check the visible range and help when generating that panel. Batch 39 made no changes to generated panels.

## Hidden settings

They show again when a scene already sets one. Nothing was deleted.

| Setting | Why hidden | Use instead |
| --- | --- | --- |
| Camera, layer, image size, resolution divider, frame range | Houdini sends its own | camera and resolution of the render settings |
| Motion blur switch and steps | hdMoonray skips them | USD Disable Motion Blur, camera and geometry time samples |
| Output file, EXR header, primary AOV, temporary folder | Houdini writes the files | output picture, RenderVars |
| Region, aperture and sub viewport windows | not read, or in conflict with the Houdini image size | Data Window NDC |
| Machine number and count, task distribution | set by the Arras session | none |
| Checkpoint, resume, two stage output | no path from Houdini | roadmap |
| Deep image settings | no path from Houdini | roadmap |
| Debug pixel, validate geometry | not read | none |

Checkpoint, resume and deep images are worth having. They need work in hdMoonray, not a visible field.

## Nodes hidden from the menu

BaseMaterial, GlitterFlakeMaterial, MacroFlakeMaterial and ColorCorrectNukeMap came as panels in the public DreamWorks
release, without their shader code. NoiseMap 1 and NoiseWorleyMap 1 were replaced by versions 2 and 3. None of them
is part of this fork's own work. DwaBase has our glitter and flakes, and ColorCorrectMap and the other color correct maps work.

## Rules for new controls

- One visible control per effect. The USD control stays when both do the same.
- Hide, do not delete. A hidden setting comes back when a scene sets it.
- Plain labels, units in the label, metres.
- A new setting must reach the renderer. Render it, do not only read the USD.
- Look at the panel in a real window. hython does not evaluate hide rules.

## Batch 49 window evidence

An isolated Houdini 22 window selected Moonray (Direct) on a sculpture copy. Gain and tint changed visibly.
Occluded captures and missing execution-mode evidence invalidate the remaining visual assertions.
[Batch 49](batch-49/README.md) separates these results from headless Hydra and Nuke terminal checks.
