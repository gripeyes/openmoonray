# Metal on Apple M2, history of the measurements

**For today's renderer read [ARCHITECTURE.md](ARCHITECTURE.md) and [CAPABILITIES.md](CAPABILITIES.md).** Sections 1 to 6 are older stages.

Keep CPU shading and lighting. Keep XPU optional. Shared buffers and Metal 4 are the defaults for explicit XPU on supported devices. The Metal 4 queue had the lowest instance median in the first series, while shared Metal 3.1 led in the second. The split scheduler remains experimental. No overall speedup is established.

## 1. What ran

**Measured in a running renderer.** Installed MoonRay loaded a scratch rendering_rt dylib and metallib. The SDK support headers came from 09665be to match the installation. New PBR, RenderDriver, materials, lights and Hydra binaries were absent. Four render workers, one job, a 2 GiB process RSS watchdog and a 45 s deadline per render. This measures the ray backend. It cannot certify all changes in mac-houdini22 together.

| Item | Result and limit |
|---|---|
| 1. Metal 4 | Runtime check for macOS 26 and MTLGPUFamilyMetal4, guarded for older SDKs. Reusable command buffers, allocator, argument table and residency set. Same Metal 3.1 shader and intersection functions. Both command APIs ran on the M2. |
| 2. Overlap | After commit, the same render worker traces an independent CPU suffix. It waits for the remaining GPU work before publishing results. No extra generation of CL1, deep or radiance handles. Two whole batches in flight were deferred to avoid extending those lifetimes. |
| 3. Buffers | 32,768 rays per worker. Four workers need 2.125 MiB for supplementary rays and results versus 17 MiB previously. The split adds 64 KiB. The existing 32 MiB UMA queue is counted separately. Scene refresh retains device, library, compatible pipeline and shared buffers. |
| 4. Closest hit | Distance-only benchmark. Production blocked by incomplete hit attributes, non-shadow visibility and instance mapping. Keep regular rays on Embree. |
| 5. Scene edits | Opt-in asynchronous structure construction after synchronous geometry extraction. CPU fallback until the new structure and binding table are published. Rebuilds the whole hierarchy. Selective refit needs stable primitive identities and a reliable change set. |
| 6. Scheduling | For batches of at least 4096, start at 25% CPU and move by 2.5 percentage points between 5% and 50% according to residual wait. Timing changes which rays see each backend. Leave off where repeatability matters. |

**Historical batch 30 settings.** Use the tip of feature/metal-scene-updates for all four experimental branches and follow-up corrections. Build with MOONRAY_USE_METAL and run -exec_mode xpu. Each variable accepts 1 to opt in. MOONRAY_METAL4 selects the command API, MOONRAY_METAL_OVERLAP enables splitting and MOONRAY_METAL_UPDATE reuses resources across edits. The first structure build is synchronous. The earlier branches lack the final resource guards and accounting corrections. Keep new RT and PBR binaries paired for live edits or failures.

Apple references include [command submission](https://developer.apple.com/documentation/metal/mtl4commandqueue), [argument tables](https://developer.apple.com/documentation/metal/mtl4argumenttable), [residency and hazards](https://developer.apple.com/documentation/metal/mtlresidencyset) and [feedback](https://developer.apple.com/documentation/metal/mtl4commitoptions).

## 2. Evidence and limits

**Measured in a running renderer.** First series, 120 × 120, 16 samples per pixel, five rotating interleaved runs. Total renderer seconds, median and range, with identical scene settings. Mesh resolution was reduced to 180 × 90 while disk space was low. Points isolates the kit's two point sets. Instancing uses 400 copies. Load at starts ranged from 3.58 to 5.92 in the original sample. Shared-machine outliers remain. See [per-run quality](batch-30/quality.tsv).

|Scene|Vector CPU|Original XPU|Shared 3.1|Metal 4|Metal 4 split|
|---|---|---|---|---|---|
|Mesh|0.563 (0.561–0.674)|0.640 (0.523–0.982)|0.656 (0.526–0.887)|0.542 (0.512–0.749)|0.526 (0.524–0.641)|
|Points|0.651 (0.639–2.037)|0.689 (0.679–1.319)|0.688 (0.580–0.893)|0.684 (0.577–0.691)|0.997 (0.576–1.331)|
|Instances|1.808 (1.781–1.990)|1.647 (1.623–1.950)|1.640 (1.517–1.902)|1.534 (1.512–1.736)|1.631 (1.525–2.457)|

[Second series](batch-30/quiet/quality.tsv), final RT tip, original 700 × 350 mesh, 144 × 144 images and 25 samples per pixel. Five repeats per cell. The test driver paused between jobs when competing activity was detected. Launch load ranged from 2.92 to 9.41. The Mac was shared throughout, so neither series constitutes a controlled quiet-machine result.

|Scene|Vector CPU|Original XPU|Shared 3.1|Metal 4|Metal 4 split|
|---|---|---|---|---|---|
|Mesh|1.824 (1.422–2.446)|2.087 (1.529–2.476)|1.907 (1.569–3.194)|1.851 (1.551–3.655)|1.953 (1.521–2.908)|
|Points|1.256 (1.046–2.883)|1.298 (1.089–2.607)|1.226 (1.099–2.591)|1.304 (1.094–2.280)|1.300 (1.076–2.804)|
|Inst|3.542 (2.929–4.310)|3.630 (2.939–5.322)|2.994 (2.658–4.874)|3.296 (2.554–6.147)|3.459 (2.781–6.266)|

Second-series CPU / Metal 4 RMS percentages were 1.15 / 1.16 mesh, 1.31 / 1.30 points and 1.37 / 1.38 instances. The ranges overlap for every timing comparison.

[Worker waiting](batch-30/waits.tsv) in ms per million input rays, summed across threads, medians of three trials. Shared 3.1, Metal 4 and Metal 4 with overlap measured 73.5/71.4/28.3 mesh, 77.7/78.2/19.1 points and 218.0/235.7/60.8 instances. CPU suffix work replaces waiting. Reduced waiting alone did not establish faster frames.

In the first series, median normalized RMS against vector for Metal 4 was 1.34%, 1.67% and 1.73%. Vector versus vector was 1.34%, 1.68% and 1.74%. Across variants, average signed mean shifts stayed within 0.015%. Separate [scalar checks](batch-30/parity.tsv) matched all decoded RGB values between the two RT libraries on three scenes.

[Shadow comparisons](batch-30/agreement.tsv) include 25 cases per backend, four CPU fallbacks for round cubic curves. Metal 4 had 75,947 disagreements in 16,242,044 tested rays. Excluding dedicated curves, 786 of 9,686,361 rays differed (0.0081%). The largest error was moving flat Bézier at 2.99%. Standard mesh was below 0.01%. The split counts CPU answers too. A lower disagreement rate there does not establish a more accurate Metal intersection.

[Edit stress](batch-30/updates.tsv) reused each of three scenes four times. First refresh calls returned in 0.11–0.24 ms. Back-to-back calls joined a prior build and took 22–36 ms. A mesh run sent 131,024 pending rays to a scratch Embree fallback. These are repeated preparations, not Solaris edit latency.

**Numerically tested.** The extracted queue delivered 98,317 entries exactly once, including reset, partial drain and injected GPU failure. The [closest probe](batch-30/closest.tsv) replayed 16,384 real primary and 16,384 secondary rays per scene. After warm-up, four-worker Embree versus GPU median milliseconds were 1.69/1.44 mesh, 2.46/1.95 points and 4.27/6.07 instances. CPU includes worker launch. None exceeded the distance tolerance of 0.0001 times max(1, distance). CPU worker startup favors the GPU in these timings. The GPU used shadow-visible scenes and skipped the full shading payload. The four-thread limit rules out an all-core test.

## 3. Production gates and wavefront plan

**Source only.** First build the matched stack in isolation. Force dispatch failure and cancellation mid-pass, change topology during updates and close Solaris during build. Compare live and cold frames, scalar and vector, deep data, light links, AOVs and every new material. Verify stage units and camera scale in [the scale audit](batch-30/scale/map.md). Check resident memory across hundreds of edits. No full build or install was run here.

For a wavefront renderer, retain RenderDriver and TLS ownership. Carry frame generation, path ID, sample dimension and bounce through bounded intersection, shading, shadow and accumulation queues. First implement exact hit metadata, instance transforms and masks. Route unsupported geometry to Embree. Reconstruct the existing CPU intersection and use the same material and light evaluators. Drain or discard a generation before recycling handles.

Then measure queue occupancy, copying, wait and error per wall-clock second. Move one verified material path at a time, beginning with simple diffuse evaluation and direct lighting. Keep each unsupported lobe on the CPU with unchanged PDFs, MIS weights, random dimensions, colour and AOV labels. Require equal-quality gains and paired reference checks before moving layered film, flakes, subsurface transport or volumes.

## 4. The road to full Metal

**Owner's decision, 27 December.** The goal is the whole light path on the GPU, from camera to film. Rays on the GPU with shading on the CPU is a stage, not the result. Go step by step, not all at once.

Three requirements hold throughout: keep all our materials and lights, keep CPU and GPU results in agreement, compare speed at equal image quality.

| Item | State | Next |
|---|---|---|
| Metal 4 with 3.1 fallback | merged, not built | none |
| Shared buffers | merged, not built | none |
| Shadow rays | merged, not built | none |
| Camera and bounce rays | batch 32, unmerged | field replay passed with guarded retries. Validate pictures and retries with the matched stack |
| Less waiting, CPU/GPU split | first version merged, off by default | paused, no proven gain, wavefront changes the division of work |
| Scene updates in Solaris | first version merged, off by default | measure after the full build |
| Wavefront path | standalone M2 bench | take EON, GGX and direct light to real geometry next |

Order after batch 32: one full build and Houdini test by Claude, then the wavefront path with plain materials, textures and direct lights, then layers, thin film, flakes and fabrics, and last random walk scattering, volumes and hair. Prompts 28 and 29 hold the older detailed plan and are the source for it. A material that is not ported yet stays on the CPU and must still render correctly. The shading measurement of batch 32 sets the order and shows whether the M2 gains enough.

## 5. Batch 32 on M2

**Measured in a running renderer.** XPU selects Metal 4 when available. MOONRAY_METAL4=0 forces 3.1. Split work and async updates remain opt-in. Auto uses CPU. All curves go to CPU. [RT replay and failures](batch-32/REPORT.md) leave camera and bounce rays on CPU in the main branch.

**Numerically tested.** No go for an isolated shading handoff. Five interleaved pairs after warmup. Total microseconds including packing and unpacking, median and range. Metal command time is inside the wait interval, so do not sum them.

| Hits | ISPC, four tasks | Metal | Metal gather / encode / wait / GPU / scatter medians |
|---|---|---|---|
| 4,096 | 32.6 (29.9–41.7) | 192.0 (185.0–250.9) | 5.7 / 10.4 / 172.1 / 18.2 / 3.2 |
| 8,192 | 54.5 (46.7–56.0) | 221.1 (215.2–224.1) | 11.4 / 6.7 / 192.2 / 26.2 / 6.2 |
| 16,384 | 82.2 (73.5–84.1) | 278.6 (251.7–297.5) | 23.0 / 6.2 / 233.6 / 42.8 / 14.8 |
| 32,768 | 144.9 (143.2–147.0) | 360.6 (349.3–383.9) | 43.9 / 6.1 / 276.3 / 71.3 / 32.1 |
| 65,536 | 271.1 (268.1–274.9) | 486.7 (465.5–503.3) | 87.0 / 6.1 / 334.1 / 123.2 / 59.8 |
| 131,072 | 561.7 (539.2–779.4) | 738.5 (719.4–769.3) | 184.2 / 9.7 / 439.2 / 216.5 / 110.4 |
| 262,144 | 1,184.1 (1,148.8–1,197.0) | 1,474.0 (1,312.6–1,548.3) | 394.1 / 20.5 / 666.8 / 403.6 / 299.4 |

Repeat 20,106 replayed mesh normals with new random dimensions. Eight planar float inputs hold the normal and five uniforms. Six outputs hold local direction, scalar BSDF, mixture PDF and unoccluded direct contribution. The view is normal to the surface. Lambert plus GGX samples a 50/50 mixture, retaining below-surface null events. The light is a uniform cone. Shared memory avoids a separate transfer. Input preparation and output conversion are included for both backends. Maximum absolute difference 2.39e-7 across outputs. This tests matching arithmetic with a common formula, not production Dwa or full-frame speed.

Next test a resident chain that keeps state across plain Dwa and texture reads, direct lighting with MIS, then path continuation. Keep unique sample IDs, dimensions, path weights and AOV routing. Transfer unsupported paths once to the CPU before consuming a sample. Return contributions to their original film slots once. Keep all production shading on CPU until parity and full-chain speed pass. Then consider layers, thin film, flakes and fabrics, with random walks last.

## 6. Resident path verdict

[Three sculpture scenes](batch-32/resident/README.md) passed paired mean checks and ran 1.99–2.34× faster at matched noise on the M2 queue than the four-worker C++ bench. Stay on GPU through film. First take EON and GGX to real geometry with direct lights. Keep the CPU default. Full-frame white furnace still differs by 6.81 paired SE at sub-float-spacing magnitude. No renderer speed claim.

## 7. Batch 47 on the sculpture

- GPU + CPU against CPU vectorized: about 14 percent less time, 25 percent less CPU time, about 250 MB more memory.
- `MOONRAY_METAL_OVERLAP` gives nothing measurable. `MOONRAY_METAL_UPDATE` is correct, a little smoother while geometry
  moves, but needs 1851 against 1179 MB on a dense mesh. Both stay off.
- The all-GPU path on the real mesh, 335,000 and 1,342,000 triangles: 2.3 to 2.7 times faster than four CPU cores with
  Embree, mean colors within 0.0012 percent. Still a separate test. [Report](batch-47/README.md),
  [source](batch-47/resident-mesh). Next: smooth normals and textures, then MoonRay's lights and scene.

## 8. Batch 48: the native renderer

- Render On, GPU (Metal), `-exec_mode metal`. Code: `lib/rendering/rndr/native` prepares the scene and drives the GPU,
  `lib/rendering/rt/gpu/metal/native` is the GPU program. C++ and GPU share `NativeTypes.h` and the lobe headers.
- About 2.2 times faster than the CPU at equal noise on the sculpture. [Numbers, limits and tests](batch-48/README.md)
- `NativeScene` names every obstacle and the frame goes to XPU. A new feature needs its obstacle removed there, a bit in
  `native::Features` if few scenes use it, and a comparison with the CPU.
- Programs are saved in `~/Library/Caches/MoonRay`, one per set of features. Deleting them only costs time.

## 9. Batch 49

[Runtime evidence and failures](batch-49/README.md) cover instance offsets and picking, bounded blend
programs, native flat Cryptomatte and total-time comparisons. The historical 2.2× estimate above is
superseded for this build. The mixed live feature suite deliberately reports XPU fallback as a failure.
