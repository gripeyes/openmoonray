# State, bugs, colour and next work

Updated 29 December 2026 after the batch 44 install. Read this first. Commits per topic are in `../MOONRAY_UPGRADE_PLAN.md`, panels in `UI.md`.

## What is where

| Place | Content |
| --- | --- |
| `mac-houdini22` in all 20 submodules | everything merged up to batch 44, clean. GitHub has it up to batch 43 |
| Main install | batches 38 to 43, installed 29 December 2026. [Checks and faults](batch-44/README.md) |
| Not merged | Volume Amount on `feature/volume-light-amount` in moonray and scene_rdl2. Its test render timed out |
| Not in git | weathering prototype in the batch 35 scratch folder |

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
| Glitter | works in object space. Flake size is in scene units. The `rest` to `ref_P` fallback and explicit precedence passed in a scratch delegate render, including a shader using the original `rest`. Live testing is pending. |
| Volumes | not tested in batch 38 |

The GPU pass over the other materials was stopped. No material was slow on its own: 8 to 10 seconds for one ball.
Batch 35's special 64 × 64 fixture reached 100% in about 151 seconds and timed out before its EXR. Batch 40 is the first verified walk on the sculpture, with a different material fixture, resolution and sample count. Its exit-sector optimization is 6.5% faster in an isolated solver benchmark. The frame timings overlap stock variation.

## Bugs and gaps

| Item | Where to look | Size |
| --- | --- | --- |
| Lights have no amount for volumes | Held source topic scales a light's contribution to volume scattering. See the [Batch 39 report](batch-39/README.md). | scene_rdl2 rebuild, generated panel and render checks pending |
| Color space authored on MaterialX `file` could be masked by another Hydra context | hdMoonray now matches the shader and file. SDK metadata edits and dirty notices passed. | matched build, two-format chart and hex roughness render pending |
| Cryptomatte has no usable data through Hydra. Auxiliary-only AOVs can crash | hdMoonray render buffers, RenderVars node | medium |
| No deep images, checkpoint or resume from Houdini | engine has them, hdMoonray has no path | large |
| husk repeats an error forever without an active camera | fix installed. The MoonRay node already refuses. | check a real husk exit |
| XPU takes most of a 16 GB Mac during render preparation, 73 to 9 percent free with three balls | same in the previous install. Metal pipelines and acceleration structures | unknown, important |
| Back faces show in every scene since batch 38 | Side Type in Render Geometry Settings hides them for one object | none |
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
- The [Batch 39 trace](batch-39/colour.md) follows `.tx` and `.exr` through ImageMap and MaterialX. The Batch 40 scratch EXR tests matched the independent OCIO reference at nine samples in all three requested modes and in the vector hex variant. The one-sample film controls showed a small absolute shift. Live viewport and Karma comparison are pending.

## Next work, in this order

1. The owner works on the sculpture with the new install. Fix what that shows, starting with the panels.
2. Find why XPU needs so much memory, then check GPU against CPU.
3. Put the weathering prototype into git.
4. Painter plugin: export named masks with UDIMs, then rebuild the layers in Houdini with `moonray_layers.build`.
5. Cost of layered materials. Profile the sculpture first, then make the walk cheaper at equal noise.
6. Layer interaction, then pigment layers. Papers and decisions are in `papers.tsv`, the ranking in `PROGRAMME.md`.
7. Weathering tool: edge wear, dust and drips as Houdini masks for the same layers.
8. Window lighting with HDRI and portals.
9. Cryptomatte, deep and checkpoint.
10. Path guiding, atmosphere, spectral. Caustics and lens simulation were dropped by the owner.
