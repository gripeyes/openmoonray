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
| Filters | Intensity filter, plain labels and one tab menu entry per filter | N, not opened in a window |
| Render settings | Render On (CPU or GPU) and sampling first. The setting also reaches husk. | S, compiled |
| Render settings | Denoise for the viewport and final renders | S, compiled |
| Geometry | Mesh and subdivision settings are the first tab of Render Geometry Settings | N, not opened in a window |
| Render setup | A tab menu tool places settings, AOVs and render node together | S. An earlier test ran against the old panel, which lacks Render On, and failed there |
| Material | Value and texture amount for each textured input, so presets show on textured materials | N on a scene copy |
| Material | Tab menu tool that connects these controls in an open material | S |
| Layers | Stack from named Painter masks, on `feature/painted-layers` | Name matching N, node building S. Not merged. |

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

## Still missing

- Shadow Falloff and Shadow Gamma of USD lights do nothing.
- There is no light amount for volumes.
- RenderMan is not installed, so its nodes in the texture builder still cause load warnings. They were kept.
- The texture builder does not call `moonray_material_controls.connect` by itself.
- A Painter plugin that exports the masks and names.
- No new panel or tool was opened in a Houdini window, at the owner's request.
- Not installed. The build that passed these tests is staged beside the main install.
