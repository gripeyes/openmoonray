# Batch 45: GPU memory, stability, handles, weathering

29 December 2026, on an M2 with 16 GB, Houdini 22.0.508. Results are "measured in a running renderer" unless a row says otherwise.

## Fixed

| Fault | Cause | Fix | Check |
| --- | --- | --- | --- |
| XPU took most of the memory | husk asks for refine level 8. Every face became 65,536 quads, so three balls needed 13 million triangles | Default subdivision halves until a mesh has at most 262,144 quads. An authored level still wins | Lowest free memory 78 percent, was 3 to 9. 8 seconds. CPU against XPU RMS 0.0014 |
| Large scenes could still fill a small Mac | Metal structures were allocated without a limit | They wait for each other and stop at two fifths of the memory. The scene then renders on the CPU with a message | Source only. No scene reached the limit after the first fix |
| Dense glitter ended the renderer with a bus error, now and then | The render thread also shades tiles and has 512 KB of stack on macOS, 8 MB on Linux | 8 MB for the render thread and for the message thread, which builds geometry | One 8 MB stack seen in a live process. With the installed version a 200 × 94, one sample copy of the failing scene finished five times, three on the CPU and two on XPU. The full size scene is too slow to finish and was stopped by the time limit. The fault was never repeatable on demand |
| The light filter tool raised an error window on every redraw | Houdini gives no node when the tool is chosen in the viewport | It uses the selected filter, or asks for one | Entered both ways without errors |
| Masks read with the MaterialX primvar reader were missing | hdMoonray did not know `ND_UsdPrimvarReader_*` | Mapped to the USD readers of MoonRay | Weathered clay on CPU and XPU |
| New glitter showed nothing in a scene in metres | Default flakes are one metre wide | New material builders start with 5 mm | Rendered with 8 mm flakes |

## New

MoonRay Weathering, a SOP. Water streaks, water in hollows, dirt and worn edges as point masks, with optional relief. It is
the batch 35 prototype without its fixed file, frame and units. A test covers every control, a box and an empty input.

## Live test in Houdini

| Test | Result |
| --- | --- |
| 14 edits, with delete, undo, camera and CPU to XPU | each sent one update, first response 0.2 to 0.5 s |
| Renderer killed | new one after 0.4 s |
| Renderer switched away and back 4 times | one process left, none after leaving |
| All 16 filter handles | right setting, 3 to 5 updates during a drag, undo correct, longest pause 0.07 s |

The handles were driven through their own code. Artificial mouse clicks do not reach Houdini, so picking a dot with a real
mouse is not covered. The pictures of the last two runs were blank because the screen was in use, so they count updates and
not pixels. An earlier run on the same scene showed the first three edits in the picture.

## Other checks

- Texture builder: five MoonRay validations. Four pass. The preset one expects old tab names and passes when they are corrected.
- 130 material nodes against the renderer: two differing defaults, both harmless.
- Seven hdMoonray unit tests pass.
- Crash reports of the last days: every cause is known and fixed.

- Test scene with 12 materials, a rod and an intensity filter: CPU against XPU RMS 0.0017.
- Install check: CPU and XPU give the same mean, 99.89 percent of the intersections on the GPU.

## Open

- The glitter copy differs between CPU runs (RMS 0.19) and more against XPU (0.38). With one sample and very bright
  glints this says nothing about parity. It needs a comparison at high samples.

- The iridescence rules name a moisture setting that DwaBase does not have. Upstream. It only matters with specular off.
- Panels of the light filters, DwaBase and image planes were checked as data and not in a window.
- Colored noise on random walk skin at low samples.
