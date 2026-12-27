# Build 01 stage 3

**Built and measured with a loader workaround.** A subsequent clean launch reproduced two TBB and two allocator images. The smoke results below used an explicit TBB-only loader path and did not verify ordinary startup.

**Built and measured in a running renderer.** Unix Makefiles, three jobs, staged install only. Source snapshot a1cc80b. The staged tree is 437 MiB. The usual installation was untouched. The comparison used a 96 × 96 native scene in metres with a floor, sphere instances and a rectangle light. All four EXRs were finite and nonblack. Terra found the original previews very dark and the edges noisy. Display previews use the same +3 stops on all four images. The EXRs were not changed.

| Native mode | Mean linear RGB | RGB RMS vs installed scalar | GPU intersection / occlusion utilization |
|---|---:|---:|---:|
| Installed scalar | 0.00228166 | 0 | CPU |
| Staged scalar | 0.00228166 | 0 | CPU |
| Staged vector | 0.00227381 | 0.00126736 | CPU |
| Staged XPU | 0.00227329 | 0.00126716 | 99.74% / 99.94% |

Staged scalar and old scalar match exactly. XPU vs staged vector RGB RMS was 0.00012004, peak 0.00682486, mean 0.023% lower. Frame is noisy and only one seed was used. This is a startup and GPU dispatch test. It leaves broad visual parity and retry validation for step 5.

Houdini 22.0.508 Commercial loaded the staged hdMoonray delegate and rendered the built-in sphere USD from a cooked Solaris Sublayer LOP. PNG is 256 × 186, finite and nonblack. Host exited successfully after writing it. A shutdown socket warning and child-worker signal 15 remain. The first launch found the existing renderer through package discovery and was stopped before rendering. The isolated retry loaded the staged delegate. A File LOP experiment failed with an invalid node type. No existing package or preference file was changed. The actual stage used Houdini's TBB and OIDN libraries. The CLI and Solaris used an explicit TBB-only loader path to keep both ABI names on the same Houdini SDK image. Loader logs show no old MoonRay binaries in the successful staged runs. Ordinary startup after promotion still needs a check without the smoke wrapper.

## Fixes and retained failures

- 712db8b in mcrt_denoise removes the public OIDN include leak that mixed GUI OCIO and OIIO headers with the wrong library. GUI subsequently linked.
- 5ff555e in the super-repo gives the Houdini SDK runtime search priority. Generated links select Houdini TBB and OIDN, with plugin-specific OIIO and OCIO choices. The two dependency roots still overlap. CMake warns about ordering and some linked dependencies require newer macOS than the configured deployment target.
- 6402425 in MaterialX gives shader metadata generation a TBB-only loader path. Before this change the generator loaded both TBB copies and segfaulted at exit twice. The final build passed with shaders.py generated.
- The stage launch specifies its prefix explicitly. The generated setupHoudini script has a configured staging fallback. Promotion needs the final environment to point to the normal installed prefix.
- Seven additional original-branch bundles verified. A new mcrt_denoise bundle and refreshed MaterialX and super-repo bundles include the build fixes. The prior 9% object tree was kept. 20 GiB free after install and smoke.

[Native fixture](smoke-native.rdla) and [audit](work.tsv). Luna verified backups and prepared tests, Sol diagnosed and fixed link failures, Terra compared the images and Astra performed the independent final check. Weekly usage counters unavailable. Stop before replacing the installed renderer.
