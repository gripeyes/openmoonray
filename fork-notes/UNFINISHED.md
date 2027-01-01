# Unfinished work, 1 January 2027

**The last finished and installed source snapshot is `45c175c`.** The recovery branch now pins the work in progress below. Those pins are newer than the installed build.

## In progress

Start from the superproject branch `wip/karma-light-temperature`. It pins the commits below.

| Change | Repo and branch | Commits | Written | Built | Rendered | Installed |
|---|---|---|---|---|---|---|
| Light color temperature uses the blackbody tint of USD and Karma by default | hdMoonray `feature/karma-light-temperature` | `aaad66c` | Yes | **No** | **No** | **No** |
| The same default and help in the light panel | moonray_dcc_plugins `feature/karma-light-temperature` | `dc8fc0d` | Yes | Not needed | **No** | **No** |
| Light Sampling is disabled on the MoonRay node when Render On is GPU (Metal) | moonray_dcc_plugins `feature/karma-light-temperature` | `44a5169` | Yes | Node file rebuilt | Not needed | **No**, not opened in Houdini yet |

**Why.** With an ACEScg config, white, colored surfaces and colored lights already match Karma. A 3866 K light does not: Karma gives 4.6/3.6/2.1, the installed MoonRay 3.8/3.0/2.4 (same scale). The blackbody formula was already in hdMoonray, but off by default.

**Side effect.** Existing scenes with Enable Color Temperature on will change color and brightness. Setting Physical Color Temperature to off brings back the earlier tint.

### To finish

1. Check out `wip/karma-light-temperature` and update the submodules.
2. Build `moonray/hydra/hdMoonray/all` with `fork-notes/tools/native/build.sh` through `one_at_a_time.py heavy`.
3. Run the light fixture test. `TestFixtureLights.cc` already expects the new default, but has not been compiled.
4. Render a white card under a 3866 K and a 10000 K light in Karma and MoonRay, and compare the numbers.
5. Open the MoonRay node in Houdini and check that Light Sampling is greyed out on GPU (Metal) only.
6. After verification, merge both component topics into their respective `mac-houdini22` branches, update the superproject pins, install and update this handover.

The matching material work is in the texture builder repository, branch `fix/moonray-metals-and-menu`, file `UNFINISHED.md`.

## On hold, older

| Repo | Branch | State |
|---|---|---|
| moonray | `feature/metal-glitter53` | Glitter on the GPU, wiring unfinished |
| moonray | `feature/metal-lights53` | GPU lobe selectors and subsurface fallback, untested |
| moonray | `feature/metal-analytic-motion` | Fails with a GPU command error on the M2 |
| moonray, scene_rdl2 | `feature/volume-light-amount` | Volume Amount per light, on hold by decision |
| moonshine | `perf/layer-walk-boundary-cost`, `perf/layer-walk-exit-column` | Speed experiments, not merged |
| moonray | `feature/metal-box-check53` | Old comparison copy, superseded |
| hdMoonray | `test/local-viewport-handoff-trace`, `test/solarislive-first-image-marker` | Tracing for tests only |
| moonray_dcc_plugins | `dropped/python313-startup-hook` | Dropped |

Reasons for the Batch 53 branches are in the [handover](HANDOVER.md).
