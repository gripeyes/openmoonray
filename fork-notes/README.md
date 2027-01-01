# Fork notes

[Restore the mac-houdini22 source, installed build and development archives](recovery/README.md).

Findings, measurements and tools behind this fork. Upstream documentation stays in `docs/`. What is merged, open or needs a build is in `../MOONRAY_UPGRADE_PLAN.md`, the only state page. Rules for agents are in `../AGENTS.md`.

| File | What it holds |
|---|---|
| `HANDOVER.md` | **Start here.** Where everything is, what is missing, where to continue |
| `CAPABILITIES.md` | What exists and how far it is proven, CPU against native Metal |
| `ARCHITECTURE.md` | How native Metal and the direct Solaris renderer work |
| `TESTING.md` | Every test as a command, and the list for a Houdini window |
| `STATE.md` | Open bugs, colour management, next work on the sculpture |
| `UI.md` | Every Houdini panel, how it is built and why settings are hidden |
| `METAL.md` | Metal on Apple Silicon: what works, timings, limits, wavefront plan |
| `LAYERS.md` | Physical layers in DwaBase and why they are built that way |
| `PROGRAMME.md` | Material programme and parked ideas, ranked |
| `BUILD_AND_TEST.md` | How to build and switch the install |
| `PRS.md` | Review notes for each topic branch, for possible upstream use |
| `papers.tsv` | Papers read and the decision on each |
| `results.tsv` | Every recorded test, including rejected and superseded ones |
| `install-20261231/` | What is installed for daily work, how it was checked, limits |
| `batch-NN/` | Report, code maps and final tables of each batch |
| `prompts/` | The instructions given for each batch. `index.json` shows which were parked or replaced |
| `tools/metal-kit` | Runs a scratch Metal library in an installed MoonRay and compares rays with Embree |
| `tools/native` | Scenes, comparisons, live edits and the build script of batch 48 |
| `tools/install` | Switches the install and puts the old one back if a check fails |
| `tools/guarded-render.sh` | One small husk render that stops when the Mac gets busy |
| `tools/harness` | Small benchmarks and previews for lobes and subsurface scattering |

Renders, logs, binaries, paper PDFs and the texture builder stay out, so some links in the batch reports point to files that exist only in the working folder `~/coding/moonray-dev`. Scripts are kept as they ran and may need their paths changed.

At the end of a batch add its report, maps and final tables here, failures included. No renders, logs, binaries, PDFs or private paths.

Batches 31B and 31C include the [CPU measurements and rejected walk trials](batch-31/31B.md).

Batch 32 adds [Metal ray comparisons and the standalone shading test](batch-32/REPORT.md).

[Resident Metal prototype and equal-noise results](batch-32/resident/README.md)

Build 01 includes the [installed MoonRay verification and rollback command](build-01/veiled-promotion.md) and the [finished Veiled Face pictures and panel checks](build-01/veiled-finish.md).

Batch 35 records the [Veiled Face controls, clean scene and technical tests](batch-35/README.md).

Batch 36 covers the [Solaris connection and worker lifecycle](batch-36/README.md).

Batch 37 covers the [light, filter, render and material controls](batch-37/README.md).

Batch 38 covers the [MoonRay render node, panel check and material test](batch-38/README.md).

Batch 39 records the [code-only geometry, camera and colour handoff](batch-39/README.md) and the [texture-to-EXR trace](batch-39/colour.md).

Batch 40 records the [Veiled Face Layer Walk profile and real glitter and colour checks](batch-40/README.md).

Batch 41 records the [programme audit, reciprocal smooth-layer reference and exact Beer weight optimization](batch-41/README.md).

Batch 42 records the [branch closeout, light layouts and native USD sidedness probes](batch-42/README.md).

Batch 43 records the [native sidedness fix, Volume Amount checks and fork publication](batch-43/README.md).

Batch 44 is the [build and install of batches 38 to 43](batch-44/README.md).
Batch 45 fixes [GPU memory, a glitter crash and the filter tool, and adds the weathering node](batch-45/README.md).

Batch 46 adds [accurate layers, fibers, growth over time, less memory for displacement and better close lights](batch-46/README.md).

Batch 47 measures [speed, the direct Solaris renderer and every execution mode](batch-47/README.md).

Batch 49 adds [native instance picking and map programs, Direct guides and production checks](batch-49/README.md).

Batch 48 adds [rendering completely on the GPU, Cryptomatte and faster edits](batch-48/README.md).

Batch 50 extends [native shading, light filters, instance outputs and guided rendering](batch-50/README.md).

Batch 51 covers [native graph evaluation, layer transport, motion and rendering comparisons](batch-51/README.md).

Batch 52 covers [native material composition, studio sampling, output routing and visible Houdini testing](batch-52/README.md).

The [report on the crash at quit](batch-52/quit-crash/README.md) holds the evidence, the likely cause and the next steps. It is still open.

Batch 53 tracks [native Metal parity, measurements and open tests](batch-53/README.md). Its [tools](batch-53/tools/README.md) rebuild and compare it.
