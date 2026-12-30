# Batch 53 native Metal parity

Status on 30 December 2026. All libraries of `batch-53-together` link, and the scratch build at `fdc5576` renders. It is merged locally as `ff7be28`, not installed and not opened in Houdini. Every new Metal feature stays behind a switch that is off in the repository.

**Still wrong or missing.** Metal cannot light objects from glowing volumes and falls back instead. Overlapping scattering volumes are up to 0.74% too dark in red, unexplained. The multiple-scattering hair fixture is too dark to test anything. Two upstream faults concern the vectorized CPU, not Metal: combined glints and deep volumes. Use scalar as the reference there.

**Fixed and measured in a running renderer.** Glowing boxes and spheres no longer crash. The box absorption failure was a CPU fault, corrected in `233733d`. VDB edges, round hair strands, hair transmission color and hair maps now match the CPU. With the switches off, Veiled Face matches Batch 52 pixel for pixel at the same speed.

**Not tested.** Maps, lights, cameras, glitter, Toon, material and checkpoint candidates still in the [queue](to-test.tsv). Houdini, Arras, deep IDs and the open [Qt crash of Batch 52](../batch-52/quit-crash/README.md). The mcrt_computation, moonray_gui, hdMoonray debug and test targets were not rebuilt against the changed headers.

The [results](results.tsv) hold every measurement, failures included. The [checklist](checklist.tsv) covers the native scene, filter and accelerator gates. Lit hair scenes are in [scenes/curve/lit](scenes/curve/lit). [volume-bounds-test.cc](volume-bounds-test.cc) checks the box and sphere bounds.

Feature work stopped at the owner’s request. Seven topic cutoffs are combined on `batch-53-together` at `af29a06`. Eight corrections follow, up to `fdc5576`. See the [handover](../HANDOVER.md) for branches left out, and the [tools guide](tools/README.md) to repeat the tests.
