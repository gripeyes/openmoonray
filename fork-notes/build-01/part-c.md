# Build 01 — C. Houdini panels

Houdini FX 22.0.508, isolated preferences and the staged Build 01 definitions. Visual review of every tab, the renderer-specific viewport handles and a full control-to-image trace remain open.

| Check | Result |
|---|---|
| MoonRay HDA panel inventory | 3,386 entries across 135 VOP types and the MoonRay LOP. Zero template read errors or duplicate leaf parameter names within a definition. |
| Solaris panel inventory | 1,322 entries across Light, Render Settings, Render Product, Render Var and MoonRay RenderVars. Zero duplicate leaf parameter names within a node type. |
| Material builder | Surface and displacement output sockets created. Clearcoat roughness enabled and disabled on coat edit and reset. |
| Fuzz | Four controls now follow the selected structure. All 42 state combinations across seven staged materials passed. Disabled controls retained previously authored values. Defaults and menu tokens passed. |
| RenderVars | Beauty produced `/Render/Vars/beauty`. Reset removed it from the USD stage. |
| Camera, light and geometry | Shutter bias, normalization and adaptive subdivision error authored into USD, then removed and reset through their respective Solaris controls. |
| Render Settings | The panel loaded successfully. The B fixtures independently tested rendering effects for a subset of settings. |

The fuzz schema topic is `f9db531`, the seven Houdini definitions are `efca128`, and the superproject pin is `5ce88cf`. Both changes are built and staged. This is a panel-only change. The Part B render evidence remains recorded separately.

## Panels in Houdini FX

Captured from the isolated Houdini parameter editor after staging the fuzz control changes.

- Materials — [skin](panels/skin.jpg), [layers](panels/layers.jpg), [metal and thread fuzz](panels/metal.jpg)
- Lighting — [area light](panels/light.jpg), [light filter](panels/light-filter.jpg)
- Solaris — [camera](panels/camera.jpg), [geometry](panels/geometry.jpg), [render settings](panels/render-settings.jpg), [RenderVars](panels/render-vars.jpg)
