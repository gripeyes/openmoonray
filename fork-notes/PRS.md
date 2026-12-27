# Local topic review

These are planning notes. Nothing has been submitted. The final section supersedes earlier topic states. All active topics are merged, not built. Bases are local commits. A base on the integration line requires its inherited prerequisites to be separated before an upstream submission. Evidence describes this checkout or the named isolated test. No result here implies a rebuilt renderer.

## openmoonray

### Integrate Houdini 22 OCIO color management

`feature/houdini-ocio` · c7ef886 · base 4d9c3df (main) · merged, not built

Integrate Houdini 22 OCIO color management. Review `moonray-context.cmake.in`, `setupHoudini.sh.in`. Source review covered the change and its integration history. Verify the resulting profile or node in the separate test install.

### Add a Houdini 22 build profile for macOS

`feature/houdini22-profile` · 1e53746 · base 4d9c3df (main) · merged, not built · **split before PR**

Add a Houdini 22 build profile for macOS. Leave the build docs as released and correct the ndr check. Review `ci-exec.bash`, `ci-export-cmake-paths.bash`, `ci-fix-conan-artifacts.bash` and the related files. All 67 build contract tests passed in this checkout.

### Fix MaterialX shader generation in merged builds

`fix/materialx-build-order` · 75b5338 · base 4d9c3df (main) · merged, not built

Fix MaterialX shader generation in merged builds. Review `CMakeLists.txt`. Source review covered the change and its integration history. Verify the resulting profile or node in the separate test install.

## arras/arras4_core

### Snapshot failure callbacks before calling code that can unregister itself

`fix/client-delivery-errors` · de66863 · base 07f095c (integration snapshot) · merged, not built · **split before PR**

Snapshot failure callbacks before calling code that can unregister itself. Review `Client.cc`, `Client.h`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Publish session mode before launching Arras client workers

`fix/client-session-mode` · 75afedc · base 7e2a7ce (fix/client-teardown-order) · merged, not built

Publish session mode before launching Arras client workers. Review `Client.cc`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Join client threads before deleting their endpoints

`fix/client-teardown-order` · 7e2a7ce · base 0efefc9 (main) · merged, not built

Join client threads before deleting their endpoints. Ignore termination of an abandoned local session. Review `Client.cc`, `Client.h`, `sdk.cc`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Bound coordinator disconnect reporting and notify the renderer before telemetry

`fix/disconnect-timeout` · 9e364e8 · base 07f095c (fix/client-delivery-errors at 07f095c) · merged, not built · **split before PR**

Bound coordinator disconnect reporting and notify the renderer before telemetry. Review `Client.cc`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Propagate local listener errors and release callbacks on failed session creation

`fix/failed-local-start` · d642e1a · base 7e2a7ce (fix/client-teardown-order) · merged, not built

Propagate local listener errors and release callbacks on failed session creation. Review `LocalSession.cc`, `LocalSession.h`, `LocalSessions.cc`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Prevent Athena UDP logging from blocking Arras

`fix/nonblocking-udp-logging` · 1906011 · base 0efefc9 (main) · merged, not built

Prevent Athena UDP logging from blocking Arras. Review `UdpSyslog_boost.cc`, `UdpSyslog_boost.h`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

## moonray/hydra/hdMoonray

### Map UsdLux focus and softness to opt-in MoonRay area emission

`feature/area-emission-shaping` · ba22d4d · base 3235168 (fix/usdlux-light-normalization) · merged, not built

Map UsdLux focus and softness to opt-in MoonRay area emission. Review `light.cc`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Read and reset UsdLux focus tint on supported area lights

`feature/area-focus-tint` · 9a6ad46 · base ba22d4d (feature/area-emission-shaping) · merged, not built

Read and reset UsdLux focus tint on supported area lights. Review `light.cc`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Fill the client's buffers when it asks for AOVs

`feature/client-aov-buffers` · a7c3e06 · base 5a8238b (fix/houdini22-viewport-settings) · merged, not built

Fill the client's buffers when it asks for AOVs. Review `renderPass.cc`, `renderPass.h`, `UsdRenderers.json`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Support light filters authored as Houdini plugin light filters

`feature/houdini-plugin-light-filters` · 44b331d · base 8daf0bd (main) · merged, not built

Support light filters authored as Houdini plugin light filters. Review `MoonrayLightFilter.cc`, `shader_utils.cc`, `shader_utils.h`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Honour authored MaterialX file colour spaces in Hydra

`feature/mtlx-authored-color-space` · 9628ffd · base ca11f5b (feature/ocio-color-management) · historical tip, superseded by merged batch 2B

Honour authored MaterialX file colour spaces in Hydra. Review `shader_utils.cc`. Only the branch ancestry and file delta were inspected in this batch.

### Add Houdini 22 OCIO color management

`feature/ocio-color-management` · ca11f5b · base 65c2bd1 (integration snapshot) · merged, not built · **split before PR**

Add Houdini 22 OCIO color management. Review `CMakeLists.txt`, `CMakeLists.txt`, `ColorManagement.cc` and the related files. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Accept interpolation names for ramp attributes

`feature/ramp-interpolation-names` · 2a2852b · base 8daf0bd (main) · merged, not built

Accept interpolation names for ramp attributes. Review `ValueConverter.cc`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Take the scene scale from the stage's metersPerUnit

`feature/stage-units-scene-scale` · 6aad0b0 · base 8daf0bd (main) · merged, not built

Take the scene scale from the stage's metersPerUnit. Review `HatsTest.cmake`, `generate_rdla.py`, `CMakeLists.txt` and the related files. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Add unit tests for the Hydra delegate

`feature/unit-tests` · 79acfd0 · base d8e3e85 (integration snapshot) · merged, not built · **split before PR**

Add unit tests for the Hydra delegate. Review `CMakeLists.txt`, `CMakeLists.txt`, `TestCompatibility.cc` and the related files. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Allocate AOV buffers with the requested channel count

`fix/aov-buffer-allocation` · 0b46af2 · base 8daf0bd (main) · merged, not built

Allocate AOV buffers with the requested channel count. Review `ArrasRenderer.cc`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Make renderer status safe to read from another thread

`fix/arras-session-lifecycle` · cb8295b · base 8daf0bd (main) · merged, not built · **split before PR**

Make renderer status safe to read from another thread. Reconnect and shut down without racing the message thread. Review `Renderer.h`, `renderDelegate.cc`, `renderPass.cc` and the related files. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Exercise the generalized assignment refresh API in the rig replacement test

`fix/assignment-test-api` · a874631 · base 79acfd0 (feature/unit-tests and fix/material-volume-live-updates) · merged, not built

Exercise the generalized assignment refresh API in the rig replacement test. Review `TestPrimvarSampling.cc`. The renamed calls compiled against the current assignment API.

### Read P and N as position and normal in AttributeMap

`fix/attribute-map-position-normal` · cfbd075 · base 8daf0bd (main) · merged, not built

Read P and N as position and normal in AttributeMap. Review `shader_utils.cc`, `shader_utils.h`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Expect the camera lens of the scene scale tests in real mm

`fix/camera-live-updates` · add7e20 · base 5a2b5f3 (integration snapshot) · merged, not built · **split before PR**

Expect the camera lens of the scene scale tests in real mm. Review `scene_scale_meter.canonical.rdla`, `scene_scale_override.canonical.rdla`. Source review covered the change and its integration history. Verify the resulting profile or node in the separate test install.

### Avoid dereferencing empty Hydra arrays when clearing attributes

`fix/empty-attribute-arrays` · 7fd8808 · base 8daf0bd (main) · merged, not built

Avoid dereferencing empty Hydra arrays when clearing attributes. Review `ValueConverter.cc`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Restore attribute fallback when an override descriptor loses its value

`fix/empty-override-values` · 0670e91 · base 8d51157 (fix/removed-setting-overrides) · merged, not built

Restore attribute fallback when an override descriptor loses its value. Review `primvars.cc`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Keep authored subdivision settings

`fix/geometry-setting-overrides` · b8eeff3 · base f3c1fb0 (integration snapshot) · merged, not built · **split before PR**

Keep authored subdivision settings. Accept one-element arrays for scalar geometry settings. Review `mesh.cc`, `primvars.cc`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Keep the Houdini 22 viewport interactive

`fix/houdini22-viewport-settings` · 5a8238b · base 8daf0bd (main) · merged, not built

Keep the Houdini 22 viewport interactive. Review `RenderSettings.cc`, `renderPass.cc`, `renderPass.h` and the related files. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Report terminal renderer failure to husk through integer render stats

`fix/husk-failure-status` · d37bbbb · base cb8295b (fix/arras-session-lifecycle) · merged, not built

Report terminal renderer failure to husk through integer render stats. Allow pending renderer reconnects to complete before failing husk. Review `renderDelegate.cc`. The completion and failure predicate passed all four Boolean combinations. The process exit code needs the new delegate.

### Handle 64-bit integer values for Int attributes

`fix/int64-values` · b148081 · base 8daf0bd (main) · merged, not built

Handle 64-bit integer values for Int attributes. Accept 64-bit integer values for Float attributes. Review `ValueConverter.cc`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Reject invalid Hydra buffer dimensions before unsigned channel multiplication

`fix/invalid-buffer-size` · d9bbebf · base 0b46af2 (fix/aov-buffer-allocation) · merged, not built

Reject invalid Hydra buffer dimensions before unsigned channel multiplication. Review `renderBuffer.cc`. The size guard rejected overflow and accepted normal sizes for one through four channels.

### Update light filters and MoonRay light settings in IPR

`fix/light-filter-live-updates` · 27e941f · base 44b331d (feature/houdini-plugin-light-filters) · merged, not built

Update light filters and MoonRay light settings in IPR. Review `MoonrayLightFilter.cc`, `CMakeLists.txt`, `MoonrayLightAttributesAdapter.cc` and the related files. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Refresh light linking when the linked lights change

`fix/light-link-refresh` · bab7145 · base 67f89aa (fix/viewport-restart-after-convergence) · merged, not built

Refresh light linking when the linked lights change. Review `MoonrayScene.cc`, `MoonrayScene.h`, `geometryBase.cc` and the related files. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Accept signed Hydra integer widths and use the RDL Long setter for unit values

`fix/long-long-values` · bc363d6 · base b148081 (fix/int64-values) · merged, not built

Accept signed Hydra integer widths and use the RDL Long setter for unit values. Review `ValueConverter.cc`. The RDL proxy preserved five signed 64-bit inputs and restored the declared default.

### Update geometry when its shaders or volume fields are replaced

`fix/material-volume-live-updates` · 1c1bd54 · base bab7145 (fix/light-link-refresh) · merged, not built

Update geometry when its shaders or volume fields are replaced. Review `MoonrayObject.h`, `MoonrayScene.cc`, `MoonrayScene.h` and the related files. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Expand nested light transforms and per-level overrides in prototype order

`fix/nested-light-instances` · 73f8b42 · base 359df6b (fix/stale-instances) · merged, not built

Expand nested light transforms and per-level overrides in prototype order. Retire detached light copies and skip missing transform elements. Review `instancer.cc`, `instancer.h`, `light.cc`. A matrix probe checked twelve combinations of three levels at each of two scales.

### Refresh the Hydra colour processors on an active OCIO config swap

`fix/ocio-live-config` · 1b37632 · base ca11f5b (feature/ocio-color-management) · merged, not built

Refresh the Hydra colour processors on an active OCIO config swap. Review `ColorManagement.cc`, `ColorManagement.h`, `renderDelegate.cc` and the related files. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Fix the size of orthographic cameras

`fix/orthographic-camera-width` · de9b7d1 · base 8daf0bd (main) · merged, not built

Fix the size of orthographic cameras. Review `camera.cc`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Resolve Hydra AOV bindings by path when the client omits the pointer

`fix/path-aov-binding` · 31100f6 · base 8daf0bd (main) · merged, not built

Resolve Hydra AOV bindings by path when the client omits the pointer. Handle unresolved AOVs and cameras in render pass diagnostics. Review `renderPass.cc`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Don't subdivide polygon meshes by the viewport refine level

`fix/polygon-mesh-resolution` · 772ca38 · base 8daf0bd (main) · merged, not built

Don't subdivide polygon meshes by the viewport refine level. Review `mesh.cc`, `mesh.h`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Give every ramp point an interpolation

`fix/ramp-point-count` · d7a1878 · base f3c1fb0 (integration snapshot) · merged, not built · **split before PR**

Give every ramp point an interpolation. Review `ValueConverter.cc`, `TestCompatibility.cc`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Rebind changed Hydra AOV settings and clear inactive output parameters

`fix/rebind-aov` · 7cb7f12 · base 8daf0bd (main) · merged, not built

Rebind changed Hydra AOV settings and clear inactive output parameters. Keep interactive RenderOutput ownership separate for each Hydra buffer. Review `MoonrayScene.cc`, `renderBuffer.cc`, `renderBuffer.h` and the related files. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Stop reporting progress after a frame decode is rejected

`fix/rejected-frame` · ecd30f5 · base cb8295b (fix/arras-session-lifecycle) · merged, not built

Stop reporting progress after a frame decode is rejected. Review `ArrasRenderer.cc`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Hide stale procedural geometry when the class is cleared

`fix/removed-procedural-class` · 1fb33aa · base 8daf0bd (main) · merged, not built

Hide stale procedural geometry when the class is cleared. Restore all geometry state when a procedural class returns. Review `procedural.cc`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Restart the render for settings that affect the whole scene

`fix/removed-setting-overrides` · 8d51157 · base b8eeff3 (fix/geometry-setting-overrides) · merged, not built

Restart the render for settings that affect the whole scene. Revert settings and overrides when they are removed. Review `RenderSettings.cc`, `RenderSettings.h`, `primvars.cc` and the related files. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Fix the position and lifetime of instanced lights

`fix/stale-instances` · 359df6b · base 8daf0bd (main) · merged, not built

Fix the position and lifetime of instanced lights. Review `instancer.cc`, `instancer.h`, `light.cc` and the related files. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Use the authored path when an asset path is not resolved

`fix/unresolved-asset-paths` · c1956ce · base 8daf0bd (main) · merged, not built

Use the authored path when an asset path is not resolved. Review `ValueConverter.cc`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Size a SpotLight from the RectLight it replaces

`fix/usdlux-light-normalization` · 3235168 · base 8daf0bd (main) · merged, not built

Size a SpotLight from the RectLight it replaces. Match UsdLux when a light is normalized. Review `light.cc`, `light.h`, `tokens.h`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Keep the elapsed render time running between messages

`fix/viewport-elapsed-time` · 71bdee6 · base cb8295b (fix/arras-session-lifecycle) · merged, not built

Keep the elapsed render time running between messages. Review `ArrasRenderer.cc`, `ArrasRenderer.h`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Render again when the scene changes after convergence

`fix/viewport-restart-after-convergence` · 67f89aa · base 5a8238b (fix/houdini22-viewport-settings) · merged, not built

Render again when the scene changes after convergence. Review `renderPass.cc`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

## moonray/hydra/moonray_sdr_plugins

### Give all connectable shaders an output and fix bool defaults

`fix/shader-outputs-and-bool-defaults` · 3cda014 · base a8dcdb5 (main) · merged, not built

Give all connectable shaders an output and fix bool defaults. Review `parserPlugin.cpp`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Skip Python loading for C++ shader plugins

`fix/skip-python-shader-modules` · 9fc104f · base a8dcdb5 (main) · merged, not built

Skip Python loading for C++ shader plugins. Review `moduleDeps.cpp`, `moduleDeps.cpp`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Drop the ndr module dependency for USD 26.05

`fix/usd26-module-deps` · 492cb66 · base a8dcdb5 (main) · merged, not built

Drop the ndr module dependency for USD 26.05. Match the corrected USD version for the ndr removal. Review `CMakeLists.txt`, `discoveryPlugin.cpp`, `discoveryPlugin.h` and the related files. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

## moonray/materialx_shaders

### Accept source colour space on MaterialX image, tiled and hex textures

`feature/mtlx-authored-color-space` · 7c05aed · base 1d1b565 (feature/ocio-textures) · historical tip, superseded by merged batch 2B

Accept source colour space on MaterialX image, tiled and hex textures. Review `hextiledimage.cc`, `image.cc`, `tiledimage.cc`. Only the branch ancestry and file delta were inspected in this batch.

### Apply OCIO policy to MaterialX textures

`feature/ocio-textures` · 1d1b565 · base 886945a (main) · merged, not built

Apply OCIO policy to MaterialX textures. Review `hextiledimage.cc`, `ND_hextilednormalmap_vector3.cc`, `image.cc` and the related files. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Use loader-relative install paths on macOS

`fix/macos-install-rpath` · 7665d65 · base 886945a (main) · merged, not built

Use loader-relative install paths on macOS. Review `CMakeLists.txt`. Source review covered the change and its integration history. Verify the resulting profile or node in the separate test install.

### Fix the default bitangent of MaterialX normal maps

`fix/materialx-normal-maps` · 1cb1fb7 · base 886945a (main) · merged, not built

Fix the default bitangent of MaterialX normal maps. Don't gamma correct MaterialX data textures. Review `ND_normalmap_float.cc`, `ND_normalmap_float.ispc`, `ND_normalmap_vector2.cc` and the related files. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Give the paired mix variants their own types

`fix/materialx-shader-defaults` · 2fa6d5c · base 886945a (main) · merged, not built · **split before PR**

Give the paired mix variants their own types. Match MaterialX defaults in shaders and proxy classes. Review `compositing.cc`, `compositing.ispc`, `ND_inside_color3.json` and the related files. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Fix hex-tiled texture filtering

`fix/tiled-texture-lookups` · 2e0e243 · base 886945a (main) · merged, not built

Fix hex-tiled texture filtering. Fix tiledimage defaults, orientation and offset. Review `hextiledimage.cc`, `hextiledimage.ispc`, `ND_hextilednormalmap_vector3.cc` and the related files. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

## moonray/moonray

### Remove obsolete AppleClang alignof warning suppression

`cleanup/alignof-flag` · a8c5494 · base 68c3dee (main) · merged, not built

Remove obsolete AppleClang alignof warning suppression. Review `MoonrayCompileOptions.cmake`. Source review covered the change and its integration history. Verify the resulting profile or node in the separate test install.

### Add opt-in circular cone softness and cosine focus to rectangular and disk lights

`feature/area-emission-shaping` · b53f31e · base 68c3dee (main) · merged, not built

Add opt-in circular cone softness and cosine focus to rectangular and disk lights. Review `attributes.cc`, `attributes.cc`, `AreaShaping.hh` and the related files. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Match area light intersection PDFs to legacy spread sampling

`feature/area-emission-shaping-sampling` · d022cdd · base b53f31e (feature/area-emission-shaping) · merged, not built · **split before PR**

Match area light intersection PDFs to legacy spread sampling. Sample untextured circular cones using existing spread bounds. Review `AreaShaping.hh`, `DiskLight.cc`, `DiskLight.h` and the related files. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Apply UsdLux off-axis focus tint inside the opt-in area cone

`feature/area-focus-tint` · 6e9eb4d · base d022cdd (feature/area-emission-shaping-sampling) · merged, not built

Apply UsdLux off-axis focus tint inside the opt-in area cone. Review `attributes.cc`, `attributes.cc`, `AreaShaping.hh` and the related files. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Add OCIO texture color management

`feature/ocio-textures` · f0eba54 · base 68c3dee (main) · merged, not built

Add OCIO texture color management. Export the OpenColorIO dependency of rendering_shading. Review `MoonrayConfig.cmake.in`, `ImageMap.cc`, `ImageMap.json` and the related files. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Add triangle, gaussian and Blackman-Harris pixel filters

`feature/pixel-filters` · 2c8a33f · base 68c3dee (main) · merged, not built

Add triangle, gaussian and Blackman-Harris pixel filters. Review `PixelFilter.h`, `RenderContext.cc`, `RenderStatistics.cc` and the related files. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Fix ARM half conversion in RenderOutputWriter

`fix/arm-half-conversion` · d4cf52f · base 68c3dee (main) · merged, not built

Fix ARM half conversion in RenderOutputWriter. Review `RenderOutputWriter.cc`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Keep explicit data textures out of legacy gamma when OCIO is unavailable

`fix/ocio-data-bypass` · f9dd4a3 · base f0eba54 (feature/ocio-textures) · merged, not built

Keep explicit data textures out of legacy gamma when OCIO is unavailable. Review `TextureColorManagement.cc`, `TestTextureColorManagement.cc`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Show random walk subsurface in vector mode

`fix/overlapping-random-walk-sss` · 05b8c9b · base 68c3dee (main) · merged, not built

Show random walk subsurface in vector mode. Leave overlapping subsurface geometry at its outer surface. Review `PathIntegratorSubsurface.cc`, `Bssrdf.h`, `Dipole.cc` and the related files. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

## moonray/moonray_dcc_plugins

### Use Houdini's own Render Settings for MoonRay

`cleanup/custom-render-settings-node` · 009286f · base 7365a19 (feature/houdini-render-settings-node) · merged, not built

Use Houdini's own Render Settings for MoonRay. Review `Lop::DW_MOONRAY::moonrayrendersettings::1.hda`, `moonray_render_settings.py`, `dev_validate_moonray_render_settings_lop.py` and the related files. The integrated Python sources were syntax checked. Host behavior requires a Houdini session with the matching definitions.

### Install Houdini startup hook for Python 3.13

`dropped/python313-startup-hook` · 3590227 · base 1f90953 (main) · dropped

Install Houdini startup hook for Python 3.13. Review `CMakeLists.txt`. Only the branch ancestry and file delta were inspected in this batch.

### Expose opt-in area shaping on the Houdini light panels

`feature/area-emission-panel` · 41137b1 · base cd2e463 (fix/usdlux-normalize-panel-default) · merged, not built

Expose opt-in area shaping on the Houdini light panels. Review `moonray_nodes.json`, `HdMoonrayRendererPlugin_Light.ds`, `moonray_DiskLight.ds` and the related files. Source review covered the change and its integration history. Verify the resulting profile or node in the separate test install.

### Generate focus tint controls for the two area light types

`feature/area-focus-tint-panel` · 28c2acc · base b131dcc (feature/solaris-spread-handle) · merged, not built

Generate focus tint controls for the two area light types. Review `HdMoonrayRendererPlugin_Light.ds`, `moonray_DiskLight.ds`, `moonray_RectLight.ds`. Source review covered the change and its integration history. Verify the resulting profile or node in the separate test install.

### Add clearcoat darkening to the Dwa material nodes

`feature/dwa-clearcoat-darkening-nodes` · 731d966 · base e202d97 (feature/dwa-secondary-specular-nodes) · merged, not built

Add clearcoat darkening to the Dwa material nodes. Review `moonray_nodes.json`, `Vop::DW_MOONRAY::DwaBaseMaterial::1.hda`, `Vop::DW_MOONRAY::DwaMetalMaterial::1.hda` and the related files. Source review covered the change and its integration history. Verify the resulting profile or node in the separate test install.

### Expose opt-in near-normal IOR coat roughening on five generated DWA nodes

`feature/dwa-coat-refraction-width-nodes` · 720387f · base 731d966 (feature/dwa-clearcoat-darkening-nodes) · merged, not built

Expose opt-in near-normal IOR coat roughening on five generated DWA nodes. Review `moonray_nodes.json`, `Vop::DW_MOONRAY::DwaBaseMaterial::1.hda`, `Vop::DW_MOONRAY::DwaMetalMaterial::1.hda` and the related files. Source review covered the change and its integration history. Verify the resulting profile or node in the separate test install.

### Add the new specular settings to the Dwa material nodes

`feature/dwa-secondary-specular-nodes` · e202d97 · base b412295 (feature/houdini-native-vops) · merged, not built

Add the new specular settings to the Dwa material nodes. Review `moonray_nodes.json`, `Vop::DW_MOONRAY::DwaBaseMaterial::1.hda`, `Vop::DW_MOONRAY::DwaMetalMaterial::1.hda` and the related files. Source review covered the change and its integration history. Verify the resulting profile or node in the separate test install.

### Add MoonRay camera controls

`feature/houdini-camera-controls` · 90bd607 · base a88b103 (integration snapshot) · merged, not built · **split before PR**

Add MoonRay camera controls. Review `HdMoonrayRendererPlugin_Camera.ds`. Source review covered the change and its integration history. Verify the resulting profile or node in the separate test install.

### Add a MoonRay Light Filter LOP with viewport handles

`feature/houdini-light-filter-lop` · cc01c44 · base e5e44ad (feature/houdini-light-filter-nodes) · merged, not built

Add a MoonRay Light Filter LOP with viewport handles. Review `Lop::DW_MOONRAY::moonraylightfilter::1.hda`, `build_moonray_lightfilter.py`, `moonray_light_filter_state.py`. The integrated Python sources were syntax checked. Host behavior requires a Houdini session with the matching definitions.

### Add MoonRay light filter HDAs for Houdini 22

`feature/houdini-light-filter-nodes` · e5e44ad · base 1f90953 (main) · merged, not built

Add MoonRay light filter HDAs for Houdini 22. Review `Vop::DW_MOONRAY::BarnDoorLightFilter::1.hda`, `Vop::DW_MOONRAY::ColorRampLightFilter::1.hda`, `Vop::DW_MOONRAY::CombineLightFilter::1.hda` and the related files. Source review covered the change and its integration history. Verify the resulting profile or node in the separate test install.

### Expose native MoonRay material builder in Houdini 22

`feature/houdini-material-builder` · bc23902 · base 1f90953 (main) · merged, not built

Expose native MoonRay material builder in Houdini 22. Fix Houdini 22 material builder outputs. Review `CMakeLists.txt`, `moonray_material_builder.py`, `MoonRayTools.shelf`. The integrated Python sources were syntax checked. Host behavior requires a Houdini session with the matching definitions.

### Default the Houdini scene scale to metres

`feature/houdini-metre-scene-scale` · 3cfd06b · base 1f90953 (main) · merged, not built

Default the Houdini scene scale to metres. Review `moonray_nodes.json`, `HdMoonrayRendererPlugin_Global.ds`, `moonray_Global.ds`. Source review covered the change and its integration history. Verify the resulting profile or node in the separate test install.

### Support MaterialX HDA generation with USD 26

`feature/houdini-native-vops` · b412295 · base 1f90953 (main) · merged, not built · **split before PR**

Support MaterialX HDA generation with USD 26. Expose native MoonRay spotlight controls. Review `moonray_nodes.json`, `Vop::DW_MOONRAY::AttributeMap::1.hda`, `Vop::DW_MOONRAY::AxisAngleMap::1.hda` and the related files. The integrated Python sources were syntax checked. Host behavior requires a Houdini session with the matching definitions.

### Add the MoonRay Render Settings node

`feature/houdini-render-settings-node` · 7365a19 · base a88b103 (integration snapshot) · merged, not built · **split before PR**

Add the MoonRay Render Settings node. Review `Lop::DW_MOONRAY::moonrayrendersettings::1.hda`, `moonray_render_settings.py`, `dev_validate_moonray_render_settings_lop.py` and the related files. The integrated Python sources were syntax checked. Host behavior requires a Houdini session with the matching definitions.

### Add MoonRay RenderVars Solaris asset

`feature/houdini-rendervars-node` · 301e498 · base 1f90953 (main) · merged, not built

Add MoonRay RenderVars Solaris asset. Review `CMakeLists.txt`, `moonray_rendervars.md`, `Lop::DW_MOONRAY::moonrayrendervars::1.hda` and the related files. The integrated Python sources were syntax checked. Host behavior requires a Houdini session with the matching definitions.

### Offer MaterialX texture nodes in the material builder

`feature/material-builder-texture-nodes` · 3e7114e · base bc23902 (feature/houdini-material-builder) · merged, not built

Offer MaterialX texture nodes in the material builder. Review `moonray_material_builder.py`. The integrated Python sources were syntax checked. Host behavior requires a Houdini session with the matching definitions.

### Add the new pixel filters to the render settings menus

`feature/pixel-filters` · 6fc154f · base 1f90953 (main) · merged, not built

Add the new pixel filters to the render settings menus. Review `moonray_nodes.json`, `HdMoonrayRendererPlugin_Global.ds`, `moonray_Global.ds`. Source review covered the change and its integration history. Verify the resulting profile or node in the separate test install.

### Drag the existing area spread from a Solaris Light LOP and draw its emission boundary

`feature/solaris-spread-handle` · b131dcc · base 41137b1 (feature/area-emission-panel) · merged, not built

Drag the existing area spread from a Solaris Light LOP and draw its emission boundary. Review `moonray_spread.py`, `HdMoonrayRendererPlugin_Light.ds`, `test_moonray_spread.py` and the related files. The integrated Python sources were syntax checked. Host behavior requires a Houdini session with the matching definitions.

### Regenerate five DWA nodes with a single coat roughening toggle

`fix/dwa-single-coat-width-nodes` · 83b33d2 · base 720387f (feature/dwa-coat-refraction-width-nodes) · merged, not built

Regenerate five DWA nodes with a single coat roughening toggle. Review `moonray_nodes.json`, `Vop::DW_MOONRAY::DwaBaseMaterial::1.hda`, `Vop::DW_MOONRAY::DwaMetalMaterial::1.hda` and the related files. A Houdini upgrade probe preserved ten connections from installed definitions. Two connections were lost in an unreleased synthetic two-switch scene.

### Generate the native SpotLight panel

`fix/houdini22-light-panel` · 82a4c53 · base 13b993a (integration snapshot) · merged, not built · **split before PR**

Generate the native SpotLight panel. Fix MoonRay light settings on Houdini 22. Review `HdMoonrayRendererPlugin_Light.ds`, `moonray_SpotLight.ds`, `update_hdas.py`. The integrated Python sources were syntax checked. Host behavior requires a Houdini session with the matching definitions.

### Show scene scale as off for normalized lights

`fix/usdlux-normalize-panel-default` · cd2e463 · base 82a4c53 (fix/houdini22-light-panel) · merged, not built

Show scene scale as off for normalized lights. Review `moonray_nodes.json`, `HdMoonrayRendererPlugin_Light.ds`, `moonray_CylinderLight.ds` and the related files. Source review covered the change and its integration history. Verify the resulting profile or node in the separate test install.

### Avoid host iterator exceptions on every spread guide redraw

`perf/solaris-spread-guide` · b98dc79 · base b131dcc (feature/solaris-spread-handle) · merged, not built

Avoid host iterator exceptions on every spread guide redraw. Review `moonray_spread.py`. The integrated Python sources were syntax checked. Host behavior requires a Houdini session with the matching definitions.

## moonray/moonshine

### Add clearcoat darkening to the Dwa materials

`feature/dwa-clearcoat-darkening` · 1282a2f · base ced3a80 (feature/dwa-secondary-specular) · merged, not built

Add clearcoat darkening to the Dwa materials. Review `DwaBaseMaterial.cc`, `DwaBaseMaterial.ispc`, `DwaMetalMaterial.cc` and the related files. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Scale optional DWA clearcoat roughening by refractive index

`feature/dwa-coat-refraction-width` · 3e8ef48 · base 1282a2f (feature/dwa-clearcoat-darkening) · merged, not built

Scale optional DWA clearcoat roughening by refractive index. Explain the near-normal scope of IOR coat roughening. Review `DwaBaseMaterial.cc`, `DwaBaseMaterial.ispc`, `DwaMetalMaterial.cc` and the related files. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Add a secondary specular lobe to the Dwa materials

`feature/dwa-secondary-specular` · ced3a80 · base 786c008 (main) · merged, not built · **split before PR**

Add a secondary specular lobe to the Dwa materials. Let a rough clearcoat blur the specular lobes below it. Review `DwaAdjustMaterial.cc`, `DwaAdjustMaterial.ispc`, `DwaBaseMaterial.cc` and the related files. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Route texture semantics through OCIO

`feature/ocio-textures` · 62aa397 · base 786c008 (main) · merged, not built

Route texture semantics through OCIO. Review `ProjectCameraMap_v2.cc`, `ImageNormalMap.cc`, `ProjectCameraNormalMap.cc` and the related files. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Group ISPC attribute ternaries before negation and conditional operators

`fix/dwa-attribute-precedence` · 12ff349 · base 596d4ec (fix/dwa-single-coat-width) · merged, not built

Group ISPC attribute ternaries before negation and conditional operators. Review `DwaBase.ispc`. The macro audit covered 184 uses and 32 truth-table cases.

### Avoid a second escape loss on metal beneath a refracting clearcoat

`fix/dwa-bent-metal-loss` · 8c57a49 · base 3e8ef48 (feature/dwa-coat-refraction-width) · merged, not built

Avoid a second escape loss on metal beneath a refracting clearcoat. Review `DwaBase.cc`, `DwaBase.ispc`. A stochastic return walk checked the smooth bent-metal limit.

### Use one IOR-aware clearcoat roughening control on entering rays only

`fix/dwa-single-coat-width` · 596d4ec · base 8c57a49 (fix/dwa-bent-metal-loss) · merged, not built

Use one IOR-aware clearcoat roughening control on entering rays only. Review `DwaBaseMaterial.cc`, `DwaBaseMaterial.ispc`, `DwaMetalMaterial.cc` and the related files. The 420-case width probe checked entering, exiting and disabled lanes.

## moonray/scene_rdl2

### Remove obsolete AppleClang alignof warning suppression

`cleanup/alignof-flag` · ff200d3 · base 4e4a463 (main) · merged, not built

Remove obsolete AppleClang alignof warning suppression. Review `SceneRdl2CompileOptions.cmake`. Source review covered the change and its integration history. Verify the resulting profile or node in the separate test install.

### Add triangle, gaussian and Blackman-Harris pixel filters

`feature/pixel-filters` · c399e09 · base 4e4a463 (main) · merged, not built

Add triangle, gaussian and Blackman-Harris pixel filters. Review `SceneVariables.cc`, `SceneVariables.h`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Skip reference AOV reads until their backing framebuffer is active

`fix/absent-aux-buffer` · f6822a2 · base 4e4a463 (main) · merged, not built

Skip reference AOV reads until their backing framebuffer is active. Size and clear byte output when its reference pixels are unavailable. Review `Fb_untile.cc`. The framebuffer test exercised inactive, active and reset odd buffers plus missing heat and weight references.

### Fix ARM half conversion in PackTiles

`fix/arm-half-conversion` · a2b508d · base 4e4a463 (main) · merged, not built

Fix ARM half conversion in PackTiles. Fix ARM half conversion in shmFbDump. Review `main.cc`, `PackTiles.cc`. The integrated translation units were checked against the local SDKs. Validate this change in the rebuilt host before release.

### Use the target path when signing rdl2_ispc_util

`fix/ispc-util-codesign-path` · e0a262f · base 4e4a463 (main) · merged, not built

Use the target path when signing rdl2_ispc_util. Review `CMakeLists.txt`. Source review covered the change and its integration history. Verify the resulting profile or node in the separate test install.

## Integrated topics after batch 2

The listed base is the dependency for each diff. Split any integration base into its prerequisite topics before submission. The local session retirement topic spans session ownership, process accounting and a child fixture. Review those as separate changes upstream. Keep spectral data and licence review separate from shader integration.

### Read Linear bakes per tile and preserve Raw data

moonray/moonray · `feature/linear-texture-policy` · 7e5daaa · base f9dd4a3 · merged, not built

7e5daaa from f9dd4a3. Four OCIO tests and scalar and ISPC lane probes passed.

### Honour MaterialX file colour metadata by default

moonray/hydra/hdMoonray · `feature/mtlx-authored-color-space` · a18562e · base ca11f5b · merged, not built

a18562e from 9628ffd. Tested USD add, edit and clear. Live delegate needs a build.

### Apply authored spaces to image, tiled and hex readers

moonray/materialx_shaders · `feature/mtlx-authored-color-space` · f5cfe3c · base 1d1b565 · merged, not built

f5cfe3c from 1d1b565. Requires the Linear policy. Retain typed gamma and UV fixes.

### Pass source colour space through projection readers

moonray/moonshine · `feature/projection-source-space` · ec7c11c · base 62aa397 · merged, not built

ec7c11c from 62aa397. Five generated interfaces checked with scalar and ISPC sources.

### Declare the light texture source space

moonray/scene_rdl2 · `feature/light-texture-space` · a8ae9e6 · base 4e4a463 · merged, not built

a8ae9e6 from 4e4a463. Default Auto retains legacy reads.

### Convert explicit light texture sources before importance sampling

moonray/moonray · `feature/light-texture-space` · c4a7072 · base f9dd4a3 · merged, not built

c4a7072 from f9dd4a3. Requires 7e5daaa and a8ae9e6. Light, cookie and lens syntax checked.

### Convert explicit display images before filtering

moonray/moonray · `feature/display-image-source-space` · 84e2d7f · base 7e5daaa · merged, not built

84e2d7f from 7e5daaa. Auto preserves RGB, monochrome is expanded for RGB loads.

### Offer Auto, Linear and Raw on MoonRay source inputs

moonray/moonray_dcc_plugins · `feature/linear-texture-menus` · 5e6ecb7 · base 28c2acc · merged, not built

5e6ecb7 from feature/area-focus-tint-panel. Seven regenerated HDAs and the Solaris light and camera menus.

### Add optional EON diffuse, LTC velvet and measured GGX attenuation

moonray/moonray · `feature/rough-diffuse-sheen` · 2860e09 · base 68c3dee · merged, not built

17b3d20 and 2860e09 from 68c3dee. Numerically tested on real lobes. Legacy controls match 90 baseline cases. The lossless common-normal stack with GGX in air returned 0.995535–1.00075. No live renderer test.

### Connect the new diffuse and sheen choices to DWA

moonray/moonshine · `feature/dwa-diffuse-sheen` · dc19468 · base 596d4ec · merged, not built

1b2036a and dc19468 from fix/dwa-single-coat-width (596d4ec). Both choices default off. Source only for DWA integration. The GGX correction excludes refracting coats.

### Refresh Solaris nodes for EON and LTC sheen

moonray/moonray_dcc_plugins · `feature/dwa-diffuse-sheen-nodes` · fd3adfc · base 83b33d2 · merged, not built

fd3adfc from fix/dwa-single-coat-width-nodes (83b33d2). Eight definition inventories checked against generated metadata in scratch. Live node edits need the build.

### Calibrate finite random walks in millimetres

moonray/moonray · `feature/controlled-subsurface` · 6ce8d26 · base 05b8c9b · merged, not built

bec7065, 0cc5e7a and 6ce8d26 from fix/overlapping-random-walk-sss (05b8c9b). Numerically tested. Maximum half-space inversion error 0.0005 across 2916 cases. Controlled walks use one extinction, HG and a normalized diffuse exit. Residual energy at the 4096-event limit is returned locally. No live mesh test.

### Add artist and physical inputs to DWA random walks

moonray/moonshine · `feature/dwa-sss-controls` · 493c333 · base dc19468 · merged, not built

493c333 from feature/dwa-diffuse-sheen (dc19468). Legacy remains default. Artist uses apparent diffuse albedo, physical uses single-scatter albedo. RGB distance is in mm. DWA integration source only.

### Expose the controlled random walk on four Houdini materials

moonray/moonray_dcc_plugins · `feature/dwa-sss-nodes` · 368b8d5 · base fd3adfc · merged, not built

368b8d5 from feature/dwa-diffuse-sheen-nodes (fd3adfc). Base, Skin, Solid Dielectric and Toon regenerated in scratch. Control inventories and legacy defaults verified. Live edits need the build.

### Sum internal returns for smooth coated diffuse

moonray/moonray · `feature/polished-pigment` · 73b3480 · base 2860e09 · merged, not built

73b3480 from 2860e09. Numerically tested scalar and ISPC. White error 1.38e-5, walk delta below 0.00046. Standalone kernel regression and 180 unchanged lobe rows. Air only.

### Route polished pigment on DwaBase

moonray/moonshine · `feature/dwa-polished-pigment` · 6864bb1 · base 493c333 · merged, not built

6864bb1 from 493c333. Source only for DSO wiring. Off by default. Smooth bending coat and plain diffuse only, no darkening, stable indices and unchanged normals. Additive mirror avoids a second debit.

### Regenerate Solaris DwaBase for polished pigment

moonray/moonray_dcc_plugins · `feature/dwa-polished-pigment-node` · 9e96f23 · base 368b8d5 · merged, not built

9e96f23 from 368b8d5. Houdini 22 inspected false default and show_clearcoat condition. Source only for live rendering.

### Pass physical layer response and RGB attenuation to native lobes

moonray/moonray · `feature/physical-layers` · 6b131e1 · base 73b3480 · merged, not built

6b131e1 from 73b3480. Numerically tested lookup, PDF and mixed lanes.

### Add three optional physical layers above DwaBase

moonray/moonshine · `feature/physical-layers` · 90dd306 · base 6864bb1 · merged, not built

90dd306 from 6864bb1. Numerically tested ten materials. Buried gloss is approximate and directional transport is nonreciprocal.

### Expose ordered DwaBase layers in Solaris

moonray/moonray_dcc_plugins · `feature/physical-layers` · ef08f7d · base 9e96f23 · merged, not built

ef08f7d from 9e96f23. Houdini 22 authoring and disconnect tests on 27 inputs. Strict backend test remains on hdMoonray feature/layer-edit-tests pending rebuild.

### Evaluate tabulated thin-film Fresnel and rough conductor averages

moonray/moonray · `feature/film-fresnel` · 9e88bbe · base 6b131e1 · merged, not built

9e88bbe from 6b131e1. Numerically tested 65539 mixed lanes and 18 rough lobe cases.

### Add measured metals and physical film to DwaBase and layer boundaries

moonray/moonshine · `feature/dwa-film` · 5f4b5a5 · base 90dd306 · merged, not built

5f4b5a5 from 90dd306. Requires film-fresnel and local OCIO texture integration. Numerically tested against 1 nm reference. Layer films use fast transport.

### Expose physical optics and film thickness in Solaris

moonray/moonray_dcc_plugins · `feature/dwa-film-node` · 06b9a67 · base ef08f7d · merged, not built

06b9a67 from ef08f7d. Tested USD authoring of 28 texture inputs and preserved nanometres at both stage scales.

### Keep shaped spheres and sample fitted rectangular beams as disks

moonray/moonray · `feature/fixture-beams` · dec13da · base 6e9eb4d · merged, not built

dec13da from 6e9eb4d. Numerically tested on 32 seeds, disk proposal 0.87 SE from the integrated reference. Clipped cones keep the conservative bounds. Renderer confirmation pending.

### Add directional LM-63 profiles to rect, disk, sphere and spot lights

moonray/moonray · `feature/ies-profiles` · 79ee5aa · base dec13da · merged, not built

79ee5aa from dec13da. Numerically tested on synthetic A/B/C files and 32 seeds with a disk receiver integral, within 0.87 SE. External TILT files unsupported. No renderer test.

### Unify scalar and vector light tree split decisions

moonray/moonray · `fix/light-tree-splitting` · cc14018 · base 3172888 · merged, not built

cc14018 from 3172888. Numerically tested on 36085 inputs and three 24-seed equal-time harness scenes. Angular rule won many and unequal, lost few. Vector noise patterns can change.

### Map opt-in fixture geometry, photometry and temperature in Hydra

moonray/hydra/hdMoonray · `feature/fixture-lights` · 074ee56 · base 1dd846c · merged, not built

074ee56 from 1dd846c. Numerically tested Planck RGB against Houdini USD. Karma 22 measured separately. Hydra sync CTest source only pending build.

### Expose fixture shaping, IES and physical temperature in Solaris

moonray/moonray_dcc_plugins · `feature/fixture-panels` · 043be38 · base 702a20b · merged, not built

043be38 from 702a20b. Numerically tested Light LOP create, edit and removal under Houdini 22 using generated dialogs. Viewport and renderer checks pending.

### Reuse prepared layer frames and equal channel walks

moonray/moonshine · `perf/layer-walk-setup` · 63cfa3f · base 2518bf9 · merged, not built

63cfa3f from 2518bf9. Numerically tested. Unequal scattering setup 8.71 to 5.71 ms. Saved outputs identical.

### Reduce absorbing film root cost

moonray/moonshine · `perf/film-roots` · bcde0d9 · base 63cfa3f · merged, not built

bcde0d9 from 63cfa3f. Numerically tested. Measured metal setup 1.106 to 0.589 ms, spectral sweep unchanged.

### Reload same-path photometry on resource invalidation

moonray/moonray · `fix/ies-resource-refresh` · c371c17 · base 00dbc9f · merged, not built

c371c17 from 00dbc9f. Numerically tested with replacement, failure, retry and disable. Live frame pending.

### Retire stale AOVs and update fallback lights consistently

moonray/hydra/hdMoonray · `fix/fixture-lifecycle-audit` · d92d82b · base 8ab3646 · merged, not built

d92d82b from 8ab3646. Numerically tested against proxy classes. Native config changes warn and await delegate recreation.

### Exercise strict layer binding and deletion checks

moonray/hydra/hdMoonray · `feature/layer-edit-tests` · 8605efb · base 79acfd0 · merged, not built

8605efb from 79acfd0. Numerically tested on fresh DwaBase proxy with the current delegate.

### Retire local session children safely on failure and shutdown

arras/arras4_core · `fix/local-session-retirement` · a5aa825 · base e8f9af4 · merged, not built

a5aa825 from e8f9af4. Numerically tested 201 reconnects plus active, abandoned and invalid registration shutdown.
