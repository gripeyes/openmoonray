# Batch 44: build and install of batches 38 to 43

Installed 29 December 2026 from super-repo pins of `de049ac` plus one test fix. Previous install kept as a backup
beside it. Volume Amount is not included.

## Faults and open points

- **GPU mode was not verified on this build.** The three ball scene (skin and two glass balls, 240 x 80) took free
  memory from 73 to 9 percent during render preparation on XPU and was stopped. The previous install did exactly the
  same, so it is not new. Find what allocates it before using XPU on a 16 GB Mac.
- **Back faces are now visible in every scene.** The install check scene has a camera behind the 10 m cloth. The old
  build looked through the cloth, the new one shows it. With `HDMOONRAY_DOUBLESIDED=0` the old picture came back
  (mean 0.02653, alpha 0.53515). The owner's two scenes have no camera, the test had added its own. An object that
  must stay invisible from behind needs Side Type single-sided in Render Geometry Settings.
- **The MaterialX colour test from batch 39 crashed.** The function was declared in `hdMoonray` but defined in an
  unnamed namespace, so the test called a missing symbol. The renderer used the right function. Fixed on hdMoonray
  `fix/materialx-colour-test-link`.
- The panels and live edits still need a look in a Houdini window.

## Checks

| Check | Result |
| --- | --- |
| Source against build copy, all 20 submodules | only batches 38 to 43 differed |
| 4042 compiled objects against their sources | none stale, apart from two test programs |
| compatibility, primvar sampling, render pass convergence | pass after the fix |
| Skin and glass, CPU, previous install against this build | black skin ball is now skin, glass gains reflections. 15 and 14 s |
| Installed copy in hython and husk, CPU | loads from the main install, renders, no NaN |

Built targets: hydramoonray, hd_moonray, hd_moonray_debug, hdMoonrayAdapters, DwaBaseMaterial and three tests, with two
jobs, paused while SpektraSynthetic compiled.
