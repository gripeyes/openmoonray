# Fixture inventory before Batch 11

Source only. Paths below are relative to moonray/moonray/lib/rendering/pbr/light except where stated.

| Feature | Existing owner and behaviour | Missing |
|---|---|---|
| Geometry and texture | Light::updateVisibilityFlags, updateImageMap and LocalParamLight transforms. Each shape implements sample, intersect and eval in cc and ispc. | No photometric input. |
| Rect | RectLight::update, getOverlapBounds, sample, intersect and eval. Square linear x/y falloff by default. Batch 1C use_shaping already switches to AreaShaping.hh areaEmissionWeight and samples clipped square bounds for a circular cone. | Avoid wasted corners when the projected disk fits. |
| Disk | DiskLight::sample and intersect reuse the spread overlap with a circular emitting surface. AreaShaping.hh handles tint and angular softness. | Already preserves geometry with use_shaping. |
| Sphere | SphereLight::sample, intersect and eval sample the spherical surface and reverse interior. | Needs signed cone, absolute focus and tint. |
| Spot | SpotLight::sample and eval mix lens and focal plane by crossover distance. | Keep that behaviour, add photometry. |
| Hydra | hdMoonray/lib/hydramoonray/light.cc resolves USD shape and attribute mappings. isUsdShapedLight selects SpotLight on disk or sphere, except opted-in disks. colorTemperatureToRGB provides the historical fit. | Sphere opt-in, IES, Planck option, resets. |
| Tree | LightTree.cc and LightTree.ispc splittingHeuristic, LightTreeUtil.cc LightTreeNode::calcEnergyVariance | Scalar ignores stored variance, ISPC remaps it. |
| Solaris | moonray_dcc_plugins/scripts/update_hdas.py LopDialogScriptBuilder, houdini/python3.13libs/moonray_spread.py | Regenerate fixture controls and retain existing handle. |
