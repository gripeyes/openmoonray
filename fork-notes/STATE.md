# State, bugs, colour and next work

Updated 29 December 2026 after batch 49. Installed since 31 December is batch 53, see the [install report](install-20261231/README.md). Read this first. Commits per topic are in `../MOONRAY_UPGRADE_PLAN.md`, panels in `UI.md`.

## What is where

| Place | Content |
| --- | --- |
| `mac-houdini22` in all 20 submodules | everything merged up to batch 49, clean. GitHub has it up to batch 43 |
| Main install | everything up to batch 53, installed 31 December 2026. [Checks and limits](install-20261231/README.md) |
| Not merged | Volume Amount on `feature/volume-light-amount` in moonray and scene_rdl2. Its test render timed out |

"Merged, not built" in older plan rows is out of date for topics that are part of the installed build.

## Materials

| Material | State |
| --- | --- |
| DwaBase, Emissive, Fabric, Metal, Toon, Velvet, SolidDielectric | render correctly, CPU |
| Adjust, ColorCorrect, Layer, Mix, Switch, TwoSided | render correctly, CPU |
| Hair, HairDiffuse, HairToon, HairColorCorrect, HairLayer | render without errors on balls, CPU. Not tested on curves |
| EON, porous diffuse, measured metals, thin film, clearcoat darkening, LTC sheen, iridescence, anisotropy, microfacet normals | render without errors, CPU |
| Physical layers, one to three | Accurate mode matches an independent path tracer, CPU and XPU. Needs a plain pigment or full metal base, otherwise the fast mode is used. Fast mode is about 15 percent too bright for an absorbing lacquer. See [layers](LAYERS.md). |
| Refractive, dispersion, random walk skin | correct after the batch 38 fix, CPU and XPU |
| Skin, normalized diffusion | render without errors, CPU |
| Glitter | works in object space, CPU and XPU. Flake size is in scene units, so new material builders start with 5 mm. The renderer crash with dense flakes is fixed in batch 45. |
| Volumes | not tested in batch 38 |

On XPU the 12 materials of the batch 45 test scene match the CPU. The others are not compared yet. No material was slow on its own: 8 to 10 seconds for one ball.
Batch 35's special 64 × 64 fixture reached 100% in about 151 seconds and timed out before its EXR. Batch 40 is the first verified walk on the sculpture, with a different material fixture, resolution and sample count. Its exit-sector optimization is 6.5% faster in an isolated solver benchmark. The frame timings overlap stock variation.

## Renderers in Solaris

- **Moonray** runs in helper processes (Arras). Default. A crash does not reach Houdini.
- **Moonray (Direct)** runs inside Houdini since batch 47. Faster start, half the memory. Geometry
  is prepared in the background since batch 48. Its id is still `HdMoonrayRendererDebugPlugin`. Code in `hdMoonray/plugin/hd_moonray_debug`.

## Bugs and gaps

| Item | Where to look | Size |
| --- | --- | --- |
| Batches 47–49 are staged. Main install stays at 46 | [47](batch-47/README.md), [48](batch-48/README.md) | needs the owner's OK |
| GPU (Metal) sends many scenes to GPU + CPU: custom instance attributes, hair, volumes, glitter, MaterialX, fast layers | [table](CAPABILITIES.md) | large |
| Strongly brushed metal is 0.9 to 1.5 percent too dark on the CPU under two lights | found in batch 48, cause unknown | small |
| Direct window trial had obscured captures and no native completion marker | [list of steps](TESTING.md) | small |
| Direct needs tagged guide outputs. Automatic guide creation remains open | `RndrRenderer::denoise` | small |
| Lights have no amount for volumes | Held source topic scales a light's contribution to volume scattering. See the [Batch 39 report](batch-39/README.md). | scene_rdl2 rebuild, generated panel and render checks pending |
| Color space authored on MaterialX `file` could be masked by another Hydra context | hdMoonray now matches the shader and file. SDK metadata edits and dirty notices passed. | matched build, two-format chart and hex roughness render pending |
| Direct uniform alpha/beauty aux now clear absent odd data. 40 clean husk exits. Adaptive output and Arras still need separate checks | hdMoonray render buffers | medium |
| No checkpoint or resume from Houdini. Deep works since batch 48, with the direct renderer | hdMoonray has no path | medium |
| husk repeats an error forever without an active camera | fix installed. The MoonRay node already refuses. | check a real husk exit |
| Iridescence rules name a moisture setting that DwaBase does not have | upstream, only matters with specular off | none |
| Back faces show in every scene since batch 38 | Side Type in Render Geometry Settings hides them for one object | none |
| MoonRay cannot read PNG | textures must be tx, exr or tif. The layer tool says so | known limit |
| Shadow Falloff and Gamma of USD lights do nothing | ignored on purpose | none |
| Unused RenderMan material with 24 nodes causes load warnings in the sculpture scene | scene, not code. Keep RenderMan nodes | none |
| The texture builder does not call `moonray_material_controls.connect` itself | other repository, needs the owner's OK | small |
| Light filter, DwaBase and image plane panels were checked as data, not in a window | batch 45 audit found no broken rules besides iridescence | needs one look |

## Colour management

- MoonRay uses the OCIO config that Houdini uses. The setup script finds it and `$OCIO` wins. A config swap in a
  running session refreshes the Hydra colors.
- Image maps have a source color space menu filled from the active config (`python3.13libs/moonray_ocio.py`).
  Auto follows the file rules. Data such as roughness, normal, height and masks must be Raw.
- Linear tx files are read as linear for each tile, Raw stays untouched, also without a usable config.
- Render output is scene linear. View transforms belong to Houdini, not to the renderer.
- The [Batch 39 trace](batch-39/colour.md) follows `.tx` and `.exr` through ImageMap and MaterialX. The Batch 40 scratch EXR tests matched the independent OCIO reference at nine samples in all three requested modes and in the vector hex variant. The one-sample film controls showed a small absolute shift. Live viewport and Karma comparison are pending.

## Next work

For the renderer, native Metal and the direct Solaris renderer follow [HANDOVER.md](HANDOVER.md) 7. For the artwork:

1. The owner works on the sculpture with the new install. Fix what that shows, starting with the panels.
2. Broader GPU against CPU pass over layered materials and textures.
3. Try MoonRay Weathering on the sculpture and tune Feature Size and the mask strengths.
4. Painter plugin: export named masks with UDIMs, then rebuild the layers in Houdini with `moonray_layers.build`.
5. Rare bright samples in dusty lacquer with accurate layers.
6. Pigment layers. Papers and decisions are in `papers.tsv`, the ranking in `PROGRAMME.md`.
7. Dust direction for weathering, if the masks prove useful.
8. Checkpoint.
9. Atmosphere, spectral. The old path guiding was tested in batch 46 and is not worth reviving. Caustics and lens simulation were dropped by the owner.
