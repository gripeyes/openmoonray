# Batch 1B review

[Patch chart](patches.png) and [hex comparison](hex.png) use Houdini OCIO and the compiled MoonRay processors. [Preset sheet](presets.png) uses installed MoonRay CPU. [Spread sheet](spread.png) names the renderer for each row. Glass and glossy metals are grainy. The highlight example combines linear images of two single lobes. Near grazing, the optional coat approximation can still concentrate the highlight too much.

## Colour evidence

[Path table](paths.tsv) records source inspection. [All trials](../results.tsv) includes the earlier coat sweep and negative controls. Config indices 0, 1 and 2 mean Houdini 22 default, ACES CG and the owner's config-2020.ocio. The builder preset directory held no standalone OCIO config. RGB triples without declared primaries are interpreted as working values. Dome images must arrive in working RGB.

Six patches and an eleven-step ramp went through Houdini OIIO and SideFX OCIO 2.5.0. The scratch library links production TextureColorManagement and Hydra ColorManagement. ISPC dispatches active lanes to the C++ lookup. BasicTexture and UdimTexture compiled separately. Hydra comparisons use decoded RGB, independent of how a host supplies source tokens. All 108 explicit comparisons, 36 filename-rule comparisons and 12 baked Raw comparisons matched, including white. This excludes an extra adaptation at the tested boundaries. It cannot prove the picker, display or file metadata. Before and after charts for valid configs were identical.

Eight baked TX auto cases differed by up to 2.75158 linear and three hex auto cases by up to 0.45144. Auto cannot distinguish a bake from source pixels. Use explicit Raw for working-space bakes. The hex picture compares processor choices. The two unmerged branches use MOONRAY_MTLX_FILE_COLOR_SPACE=1 to prefer authored image space. Sixty-four isolated selector tests passed. No integrated render of these branches.

Missing and invalid configs previously changed explicit Raw 0.501961 to 0.21952. Raw, none and data now bypass gamma. Auto and unknown tokens retain diagnosed legacy fallback, so diagnostics matter. Six same-process config swaps changed both environment and OCIO current config, with 72 lookups including target and source edits. An environment-only reload, reloading the same file in place, Hydra dirty propagation and final viewport pixels are unproven.

A full build must trace the chart through actual ImageMap, UDIM, MaterialX, primvars, volumes, lights, filters, AOV and denoising paths to EXR and the displayed viewport. No end-to-end equivalence claim. It must also exercise render restarts and object deletion, compare full light PDFs for textured emitters, and repeat coat furnace, reciprocity and sample/eval checks with the linked lobes. The new emission weight has no reciprocal BSDF or scattering PDF of its own.

## Builder and controls

[Switch and rollback](../BUILDER.md) • [Patch](../texture-builder.patch) • [275 preset records](presets.tsv). The 51 complete looks were rendered without maps on the installed engine. The other entries are component presets. Three glitter looks needed object space on the reference mesh. Nine rebuild-only variants live in a separate module. The scale test checked 20 radius triples at two USD scales. The Houdini scene reload kept the fuzz and specular connections on all five new DWA definitions and the added switches stayed off.

Enable use_shaping on RectLight or DiskLight. Native overrides precede [UsdLux shaping](https://openusd.org/release/api/class_usd_lux_shaping_a_p_i.html). Spread times 90 degrees gives the half-angle. Focus narrows emission and softness fades the edge inward. [RenderMan area lights](https://renderman.atlassian.net/wiki/spaces/REN27/pages/542225952/PxrRectLight) informed control semantics. Existing area normalization remains. No compensation for energy cut by a cone. Narrow beams may converge slowly. No photometric comparison with RenderMan. USD edit, clear, remove and delete passed on stages at both scales. The scalar and NEON helper agreed within 9.835e-7 across 48 profiles. The independent area-to-solid-angle arithmetic agreed to 4.69e-16 relative. Four extracted legacy expressions matched at 300 cases each with shaping disabled. The angular calculation is independent of scene scale.

For highlights use secondary_specular for the broad share and secondary_roughness for its width. Keep primary width fixed. A coat adds a separate interface. See [specular controls](https://renderman.atlassian.net/wiki/spaces/REN27/pages/542215275/Specular%2BParameters).

Batch 4 should expose existing scattering_radius times scattering_color as RGB distances in metres, document the distinction between artist radius and [mean free path](https://renderman.atlassian.net/wiki/spaces/REN25/pages/20416088), and compare normalized diffusion with random walk on thin skin and thick wax. Measure radial profiles at 1, 3 and 10 mm with scales 0.01 and 1, black and white albedo, layer off and furnace illumination. Check scalar and vector agreement before changing transport.

## Cost and review

No timing benchmark. A valid map still uses zero or one processor per lookup. Raw fallback removes a gamma operation. Config checks occur at settings updates. Shaping off adds one branch per light evaluation. Shaping on uses a local direction, optional power, and for finite or soft cones a square root and atan2 plus edge interpolation. Sampling stays on full area or texture density. Coat width adds arithmetic during material resolution only when selected.

|Repository|Topic|Base|Commits|Local merge|Super pin|
|---|---|---|---|---|---|
|moonshine|feature/dwa-coat-refraction-width|1282a2f|7c46a5e 3e8ef48|f02bc85|5ff65f0|
|moonray|fix/ocio-data-bypass|f0eba54|f9dd4a3|676a68d|b748873|
|hydra/hdMoonray|fix/ocio-live-config|ca11f5b|1b37632|e3cea03|3201d5c|
|moonray|feature/area-emission-shaping|68c3dee|b53f31e|4427eda|849f1c8|
|hydra/hdMoonray|feature/area-emission-shaping|3235168|ba22d4d|8206f7e|7ecbd91|
|moonray_dcc_plugins|feature/area-emission-panel|cd2e463|41137b1|1b99b20|b95fc59|
|moonray_dcc_plugins|feature/dwa-coat-refraction-width-nodes|731d966|720387f|434b672|2988ff8|
|hydra/hdMoonray|feature/mtlx-authored-color-space|ca11f5b|9628ffd|held||
|materialx_shaders|feature/mtlx-authored-color-space|1d1b565|7c05aed|held||
