# Hydra fixture lights

Base is hdMoonray `mac-houdini22` pin `1dd846c`. Topic is `feature/fixture-lights`.

## Parameter trace

- `light.cc` reads MoonRay light inputs through `GetLightParamValue` in the same order as the existing override path, starting with `moonray:*` and falling back to `inputs:moonray:*`.
- On dirty parameters, class selection keeps shaped DiskLight and SphereLight emitters if either option is enabled. Explicit valid `moonray:class` still wins. Class transitions use the existing teardown, link refresh and creation logic.
- Sphere `cone_angle` receives the USD off-axis angle in degrees, clamped to 0–180. A missing value resets the RDL attribute. Focus, tint and softness use the common existing area-light sync path.
- The IES input path delegates asset conversion to `ValueConverter.cc`. It prefers the USD-resolved path and falls back to the authored asset path. Missing or disabled USD IES settings reset to RDL defaults. Native overrides retain priority. The Houdini 22 SDK records USD defaults of empty file, angle scale 0 and normalize false.
- The explicit physical temperature path converts the base color through the existing scene-linear input and the physical tint through the `lin_rec709` name, then clamps negative tint components before multiplication in working space. The Houdini ACES config has that alias. The old temperature path still uses the existing approximation when physical temperature is off.
- In stock OpenUSD's [LightAPI scene-index adapter](https://github.com/PixarAnimationStudios/OpenUSD/blob/v26.05/pxr/usdImaging/usdImaging/lightAPIAdapter.cpp), live property invalidation covers `inputs:*` and `light:*`. Use `inputs:moonray:*` for new authored controls so edits invalidate the light. The existing bare-name lookup is retained. The [legacy light adapter](https://github.com/PixarAnimationStudios/OpenUSD/blob/v26.05/pxr/usdImaging/usdImaging/lightAdapter.cpp) reports DirtyParams for its catch-all property change path.
- [OpenUSD ShapingAPI](https://openusd.org/dev/user_guides/schemas/usdLux/ShapingAPI.html) documents the IES and cone parameters. [SideFX Karma Lights](https://www.sidefx.com/docs/houdini/solaris/kug/lights.html#base) documents energy-linear base color multiplied by the temperature tint and specifies the UsdLux blackbody helper for Karma parity. The physical tint integrates Planck radiance independently.

## Verification

Source only. Isolated syntax checks passed for light.cc and TestFixtureLights.cc. The linked CTest is pending.

`hdmoonray_fixture_lights` exercises the production sync path through a test HdSceneDelegate and NullRenderer. It checks legacy sphere-to-spot behavior, opt-in sphere creation and class reversal, focus/tint/softness/cone edits and reset, IES creation and removal in all four classes, resolved and authored paths, Kelvin opt-in/removal and finalization. It supplies explicit dirty bits. The Houdini scene-index dirty propagation and rendered light output still need runtime checks.
