# Batch 37: controls that work, once each

Goal: every light, filter, material and render control does something, is shown once and is easy to find.
Labels: **S** source only, **N** numerically tested, **R** measured in a running renderer.

## What changed

| Area | Change | State |
| --- | --- | --- |
| Light | Intensity Near Distance: closer points get no brighter, as RenderMan's Intensity Near Dist | R |
| Light | USD Diffuse and Specular Multiplier work, also in subsurface. Volumes ignore them. | R |
| Light | USD Shadow Color works, also behind partly transparent objects. Volumes ignore it. | R |
| Light | Clear radius falloff now also reaches surface samples in the scalar path, as in the vector path | S |
| Light | USD shadow enable and distance work. MoonRay's own shadow distance wins. | N |
| Light | A shadow distance below the ray offset no longer removes the light in the vector path | S |
| Light panel | Settings that repeat a USD control are hidden unless a scene already sets them | N, not opened in a window |
| Filters | Intensity filter, plain labels and one tab menu entry per filter | N in Houdini nodes |
| Render settings | Render On (CPU or GPU) and sampling first. The setting also reaches husk. | R in husk, scalar, vectorized and XPU |
| Render settings | Denoise for the viewport and final renders | R in husk |
| Geometry | Mesh and subdivision settings are the first tab of Render Geometry Settings | N, not opened in a window |
| Render setup | A tab menu tool places AOVs, image, settings and render node together | R, through the render node |
| Material | Value and texture amount for each textured input, so presets show on textured materials | R on a scene copy |
| Material | Tab menu tool that connects these controls in an open material | S |
| Layers | Stack from named Painter masks, tab menu tool MoonRay Painted Layers | R on a two UDIM test card |

## USD and MoonRay light controls

One control stays visible for each effect. The other still loads from old scenes.

| Effect | Shown control | Reason |
| --- | --- | --- |
| Color, exposure, intensity, normalize, size, angle | USD | Same maths and works in other renderers |
| Diffuse and specular amount, shadow color | USD | New in MoonRay |
| Shadow on and distance | USD | Same effect |
| Cone, focus, IES | USD | Mapped to the MoonRay light |
| Native SpotLight | MoonRay | Lens and focal plane have no USD equivalent |
| Texture adjustment, visibility per ray type, clear radius | MoonRay | No USD equivalent |

## Render checks

`tests/light_paths.py` renders a wall, a subsurface ball and one rect light at 96 x 96 with 8 x 8 samples.
Scalar, vectorized and XPU means agree to 0.00001 in every case.

| Case | Mean red | Expected |
| --- | --- | --- |
| Default, previous install and this build | 0.0381, 0.0381 | equal, image comparison passes |
| Diffuse 0 / specular 0 | 0.00197 / 0.03613 | sum is the default |
| Diffuse 0.5, specular 2 | 0.0220 | 0.0220 |
| White shadow color / shadows off | 0.03839 / 0.03839 | equal |
| The same with a half transparent ball | 0.03849 / 0.03849 | equal |
| Near distance unset / 0 / 2 | 0.0381 / 0.0381 / 0.02228 | unset and 0 equal the default |
| Beauty / sum of light AOVs with a shadow color | 0.03827 / 0.03827 | equal |

## Compared with other renderers

| Control | RenderMan | Arnold | Redshift | Karma | This fork |
| --- | --- | --- | --- | --- | --- |
| Near distance clamp | yes | not checked | not checked | not checked | yes |
| Diffuse and specular amount per light | yes | yes | yes | yes | yes |
| Volume amount per light | yes | yes | yes | not checked | no |
| Shadow color | yes | yes | not checked | not checked | yes |
| Filters with viewport handles | yes | not checked | not checked | partly | yes |
| Render device in the settings | yes | yes | yes | yes | yes |

The table mixes public documentation with general knowledge of these products. Only the near distance and
the MoonRay shadow controls were checked against a documentation page in this batch.

## Painter layers

Painter has no documented export of a layer mask with UDIMs. Paint each mask in a User channel and export
it as `<set>_Layer01_<name>_Mask.<udim>`. Color, Roughness and Metalness per layer are optional.
`moonray_layers.build(material, folder)` stacks them with DwaLayerMaterial and updates files on a second run.

## Test in Houdini, 28 December 2026

Installed as the main build after these checks, with a backup of the previous one.

| Check | Result |
| --- | --- |
| Failed first: husk aborted at exit after writing its image | 8 of 11 runs. Houdini then reported a failed render. The session state was destroyed before the worker cleanup. Fixed, 7 of 7 runs clean, and the render node succeeds |
| Failed first: render setup tool wrote no AOVs | It had no render product, so alpha was 0. Fixed, beauty, alpha, N and depth arrive |
| Failed first: painted layers accepted PNG | MoonRay has no PNG reader. The tool now says so |
| Seven filters, ten menu tools | no errors, linked to the light |
| Render On scalar, vectorized, XPU from Render Settings | same image within 0.02, 99.99 percent of rays on the GPU in XPU |
| Live edits in a window, XPU | light, color, metal, material and displacement visible after 0.45 to 0.71 s |
| Killed worker in a window, vectorized | new worker after 0.4 s, old picture stays, edits work again |
| 47 presets on the sculpture scene copy | all reach the material. Three were rendered and look different |
| Painted layers, vectorized and XPU | same image within 0.02, a second run adds no nodes |

The load warnings of the sculpture scene come from one unused RenderMan material with 24 nodes.

## Still missing

- Shadow Falloff and Shadow Gamma of USD lights do nothing.
- There is no light amount for volumes.
- RenderMan is not installed, so its nodes in the texture builder still cause load warnings. They were kept.
- The texture builder does not call `moonray_material_controls.connect` by itself.
- husk without a usable camera repeats an error forever instead of ending.
- A Painter plugin that exports the masks and names.
- The panels were checked as nodes. Nobody has looked at their layout in a window yet.
