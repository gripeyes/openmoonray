# State, bugs, colour and next work

Updated for the Batch 39 code handoff, 28 December 2026. Read this first. Commits per topic are in `../MOONRAY_UPGRADE_PLAN.md`, panels in `UI.md`.

## What is where

| Place | Content |
| --- | --- |
| `mac-houdini22` in all 20 submodules | batch 38 and the Batch 39 camera, reference-position and MaterialX changes merged, clean, local only |
| Main install | batch 37. **Batch 38 is not installed**: the owner stopped the install and the previous version was put back |
| Staged build | batch 38 complete, one hdMoonray file and the Houdini files newer than the main install |
| Batch 39 | [Code and SDK checks](batch-39/README.md). Needs a matched build. Implicit shape and volume light topics are held. |

"Merged, not built" in older plan rows is out of date for topics that are part of the installed build.

## Materials

| Material | State |
| --- | --- |
| DwaBase, Emissive, Fabric, Metal, Toon, Velvet, SolidDielectric | render correctly, CPU |
| Adjust, ColorCorrect, Layer, Mix, Switch, TwoSided | render correctly, CPU |
| Hair, HairDiffuse, HairToon, HairColorCorrect, HairLayer | render without errors on balls, CPU. Not tested on curves |
| EON, porous diffuse, measured metals, thin film, clearcoat darkening, LTC sheen, iridescence, anisotropy, microfacet normals | render without errors, CPU |
| Physical layers, one and three | render without errors, CPU. The three-layer fixture requests Layer Walk but falls back to fast transport with the default base specular. It also changes outer roughness. A controlled lower-layer comparison is still pending. See [layers](LAYERS.md). |
| Refractive, dispersion, random walk skin | correct after the batch 38 fix, CPU and XPU |
| Skin, normalized diffusion | render without errors, CPU |
| Glitter | works in object space. Flake size is in scene units. The new `rest` to `ref_P` fallback is merged and syntax-checked, with a render still pending. |
| Volumes | not tested in batch 38 |

The GPU pass over the other materials was stopped. No material was slow on its own: 8 to 10 seconds for one ball.
A claim that 64 x 64 pixels of the layered material take 151 seconds was not reproduced and not measured on the
sculpture.

## Bugs and gaps

| Item | Where to look | Size |
| --- | --- | --- |
| Lights have no amount for volumes | Held source topic scales a light's contribution to volume scattering. See the [Batch 39 report](batch-39/README.md). | scene_rdl2 rebuild, generated panel and render checks pending |
| Color space authored on MaterialX `file` could be masked by another Hydra context | hdMoonray now matches the shader and file. SDK metadata edits and dirty notices passed. | matched build, two-format chart and hex roughness render pending |
| Cryptomatte has no usable data through Hydra. Auxiliary-only AOVs can crash | hdMoonray render buffers, RenderVars node | medium |
| No deep images, checkpoint or resume from Houdini | engine has them, hdMoonray has no path | large |
| husk repeats an error forever without an active camera | hdMoonray terminal error path merged. The MoonRay node already refuses. | verify real husk exit after a matched build |
| `doubleSided` authored on USD sphere, cube, cone, cylinder and capsule does not arrive | Houdini SDK's native USD scene index omits it before conversion. Held topic preserves opinions supplied by a client. | source bridge needed, both sides still show by default |
| MoonRay cannot read PNG | textures must be tx, exr or tif. The layer tool says so | known limit |
| Shadow Falloff and Gamma of USD lights do nothing | ignored on purpose | none |
| Unused RenderMan material with 24 nodes causes load warnings in the sculpture scene | scene, not code. Keep RenderMan nodes | none |
| The texture builder does not call `moonray_material_controls.connect` itself | other repository, needs the owner's OK | small |
| Batch 38 panels have not been looked at in a window | hide rules were read as data only | needs one look |

## Colour management

- MoonRay uses the OCIO config that Houdini uses. The setup script finds it and `$OCIO` wins. A config swap in a
  running session refreshes the Hydra colors.
- Image maps have a source color space menu filled from the active config (`python3.13libs/moonray_ocio.py`).
  Auto follows the file rules. Data such as roughness, normal, height and masks must be Raw.
- Linear tx files are read as linear for each tile, Raw stays untouched, also without a usable config.
- Render output is scene linear. View transforms belong to Houdini, not to the renderer.
- The [Batch 39 trace](batch-39/colour.md) follows `.tx` and `.exr` through ImageMap and MaterialX. The SDK check covers authored metadata and invalidation. An EXR and viewport chart with Karma is still pending.

## Next work, in this order

1. When the owner authorizes a build, qualify the staged panels and Batch 39 fixes, including camera errors, reference-space glitter, and the MaterialX colour chart. Bring the held volume topic into that build only on approval.
2. Resolve native USD delivery of implicit-shape `doubleSided`. Keep Side Type as the working override.
3. Qualify scalar, vector and XPU consistency, old-scene compatibility and output routing before promoting a new install.
4. Painter plugin: export named masks with UDIMs, then rebuild the layers in Houdini with `moonray_layers.build`.
5. Cost of layered materials. Profile the sculpture first, then make the walk cheaper at equal noise.
6. Layer interaction, then pigment layers. Papers and decisions are in `papers.tsv`, the ranking in `PROGRAMME.md`.
7. Weathering tool: edge wear, dust and drips as Houdini masks for the same layers.
8. Window lighting with HDRI and portals.
9. Cryptomatte, deep and checkpoint.
10. Path guiding, atmosphere, spectral. Caustics and lens simulation were dropped by the owner.
