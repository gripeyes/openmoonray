# Batch 38: MoonRay render node, panel check and material test

Tested with Houdini 22.0.508 on an M2 with 16 GB, 28 December 2026.

## Found and fixed

| Fault | Cause | Fix |
| --- | --- | --- |
| Random walk subsurface black, glass wrong | Houdini sends geometry without `doubleSided`. hdMoonray made it single-sided, so rays inside an object never met its back faces | Both sides show by default. `moonray:side_type = 1` still hides them per object. `HDMOONRAY_DOUBLESIDED=0` restores the old behaviour |
| Decode Normals followed the double-sided variable | Copied variable name | It has its own, `HDMOONRAY_DECODE_NORMALS` |
| Glitter magenta | Its default space needs `ref_P` on the geometry | The material builder sets object space on new materials. Old ones are unchanged |
| About 45 dead settings in Render Settings | Houdini sets camera, picture, frame, output and resume itself, or the renderer never reads them | They moved to the tab Not Used in Houdini, which shows only when a scene sets one |
| Light Filters twice on lights | The field in the MoonRay tab was never read | Hidden unless a scene sets it. The one in Base Properties works |
| Six nodes that cannot render | BaseMaterial, ColorCorrectNukeMap, GlitterFlakeMaterial, MacroFlakeMaterial, NoiseMap 1 and NoiseWorleyMap 1 have no public shader | Hidden from the Tab menu by `OPcustomize`. Old scenes still open |
| Transform on the Intensity filter, greyed fields of AOVs that are off | No use there | Hidden |

The single-sided fault affected every glass and random walk render from Houdini before this batch, so pictures
of those materials from earlier batches are not a reference. Tests with `SphereGeometry` in RDLA did not show it.

## MoonRay render node

`DW_MOONRAY::moonray::1` holds the render buttons, output, camera, resolution, device, samples and image planes in
one node. It wraps MoonRay RenderVars, the render settings and a USD Render ROP. Build it with
`scripts/build_moonray_render.py`. Its settings take defaults, menus and help from the render settings panel.
Only changed settings are written, so values from earlier nodes stay.

| Check | Result |
| --- | --- |
| Render to Disk, vectorized and XPU | one EXR with beauty, alpha and ten planes |
| Five light passes added together | equal to beauty within 0.001 on both |
| Vectorized against XPU | mean differs by 0.15 percent, which is noise |
| Settings of an earlier node | stay unless changed on this node |
| Missing camera | the button refuses with a message instead of husk repeating an error |

## Compared with other renderers

| | MoonRay node | Karma | RenderMan | Arnold |
| --- | --- | --- | --- | --- |
| One node with output, camera, quality and buttons | yes | yes | no, uses Render Settings and USD Render | no, uses Render Settings and USD Render |
| Device choice in the node | CPU, GPU + CPU | CPU, XPU | in its settings | in its settings |
| Image planes as checkboxes | yes, five surface planes and five light passes | yes, many more, also per light group | through render vars | through render vars |
| Cryptomatte | no usable data through Hydra | yes | yes | yes |
| Deep images | no | yes | yes | yes |
| Checkpoint and resume | no | yes | yes | not checked |

Karma was read from the installed node. The RenderMan and Arnold columns are general knowledge, not tested here.

## Not done

- **Not installed.** The owner stopped the install during its check and the previous version was put back.
- Solid materials gave the same means before and after the double-sided fix, within 0.001. Only glass changed.
- The XPU pass covered glass, dispersion and random walk skin only.
- The new panels were not photographed. See `../STATE.md` for open bugs and `../UI.md` for the panels.

## Working rules that came out of this batch

- One render at a time, and only with free memory, low load and no other build. Two at once on a nearly full disk
  with 11 GB of swap brought the Mac down. Checking only at the start was not enough: a SpektraSynthetic build began
  during a render and free memory fell to 9 percent. `tools/guarded-render.sh` also stops a running render.
- `HDMOONRAY_THREADS` does nothing in the normal delegate. `HDMOONRAY_LOCAL_RESERVED_CORES` limits the renderer.
- Do not name a scratch file `dbg.py`. Houdini imports a module of that name and crashes at startup.
- `isVisible()` ignores hide rules without a window. Check panels with a picture.
- Test materials on polygon meshes that come through Houdini, not only on RDLA spheres.
