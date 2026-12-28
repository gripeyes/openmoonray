# State, bugs, colour and next work

As of 28 December 2026. Read this first. Commits per topic are in `../MOONRAY_UPGRADE_PLAN.md`, panels in `UI.md`.

## What is where

| Place | Content |
| --- | --- |
| `mac-houdini22` in all 20 submodules | everything merged up to batch 38, clean, local only |
| Main install | batch 37. **Batch 38 is not installed**: the owner stopped the install and the previous version was put back |
| Staged build | batch 38 complete, one hdMoonray file and the Houdini files newer than the main install |

"Merged, not built" in older plan rows is out of date for topics that are part of the installed build.

## Materials

| Material | State |
| --- | --- |
| DwaBase, Emissive, Fabric, Metal, Toon, Velvet, SolidDielectric | render correctly, CPU |
| Adjust, ColorCorrect, Layer, Mix, Switch, TwoSided | render correctly, CPU |
| Hair, HairDiffuse, HairToon, HairColorCorrect, HairLayer | render without errors on balls, CPU. Not tested on curves |
| EON, porous diffuse, measured metals, thin film, clearcoat darkening, LTC sheen, iridescence, anisotropy, microfacet normals | render without errors, CPU |
| Physical layers, one and three | render without errors, CPU. Three looked almost like one in the test, so check that the lower layers contribute |
| Refractive, dispersion, random walk skin | correct after the batch 38 fix, CPU and XPU |
| Skin, normalized diffusion | render without errors, CPU |
| Glitter | works in object space. Flake size is in scene units |
| Volumes | not tested in batch 38 |

The GPU pass over the other materials was stopped. No material was slow on its own: 8 to 10 seconds for one ball.
A claim that 64 x 64 pixels of the layered material take 151 seconds was not reproduced and not measured on the
sculpture.

## Bugs and gaps

| Item | Where to look | Size |
| --- | --- | --- |
| Lights have no amount for volumes | `PathIntegrator::estimateInScatteringSourceTermDirect`, Light in moonray and scene_rdl2 | small, but scene_rdl2 causes a long rebuild |
| Color space authored on a MaterialX `file` input is ignored, so hex-tiled roughness can be color converted | hdMoonray material translation, materialx_shaders | medium |
| Cryptomatte has no usable data through Hydra. Auxiliary-only AOVs can crash | hdMoonray render buffers, RenderVars node | medium |
| No deep images, checkpoint or resume from Houdini | engine has them, hdMoonray has no path | large |
| husk repeats an error forever without an active camera | hdMoonray render pass. The MoonRay node already refuses | small |
| `doubleSided` authored on a USD sphere shape does not arrive | implicit shape conversion | small, no effect now that both sides show |
| Glitter in reference space needs `ref_P`, Houdini writes `rest` | hdMoonray primvars could map it | small |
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
- Open: the MaterialX item above. A full check of one color chart from texture to EXR and viewport, against Karma,
  has not been recorded. Do that before changing any colour code.

## Next work, in this order

1. Close batch 38: one look at the panels, then the install when the owner asks for it.
2. The small bugs above.
3. Colour chart check, then the MaterialX color space.
4. Painter plugin: export named masks with UDIMs, then rebuild the layers in Houdini with `moonray_layers.build`.
5. Cost of layered materials. Profile the sculpture first, then make the walk cheaper at equal noise.
6. Layer interaction, then pigment layers. Papers and decisions are in `papers.tsv`, the ranking in `PROGRAMME.md`.
7. Weathering tool: edge wear, dust and drips as Houdini masks for the same layers.
8. Window lighting with HDRI and portals.
9. Cryptomatte, deep and checkpoint.
10. Path guiding, atmosphere, spectral. Caustics and lens simulation were dropped by the owner.
