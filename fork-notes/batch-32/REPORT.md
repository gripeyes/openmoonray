# Batch 32

No matched-stack pictures. No claim for image parity, long-frame speed, AOVs or live updates. The paused build has no matching PBR and render driver. The installed binaries cannot call the new regular-ray interface. No scene selection or thread tuning was inferred from the short replay.

**Measured in a running renderer.** Only rendering_rt and default.metallib were replaced, using 09665be support headers. Four workers, one job, 2 GiB and 45 s watchdog. [Shadow table](shadows.tsv) labels 3a06cda as base and f9a3841 as shadow. On the merged path, 41/641,065 mesh, 9/694,351 point and 112/1,141,122 instance answers differed. Moving flat Bézier went to CPU with a message. All flat, round and oriented curves now use CPU, including hair and fibres. Earlier flat linear, Bézier and B-spline plus round linear exceeded 0.05% even without motion. The first moving-curve launch lacked the scratch scene. It passed after staging the input.

**Numerically tested.** [Replay](hits.tsv) compares Embree with captured rays inside RT. First is db2eac3. V2 and legacy are f9a3841 using Metal 4 and 3.1 respectively. The final seven cases had 229,376 comparisons with zero hit, distance, primitive, geometry, user data or identity transform disagreements. Thirteen UV and one normal exceedances at 1e-4. The largest recorded UV error was 0.000396 on subdivision. Several were grazing, one was near normal. No edge candidates. Gather for 32,768 packed records took 102–148 microseconds per case, excluding RayState pointer chasing. Stale shader lookup fell back on CPU. The no-shadow foreground test recorded 12 extra shadow hits and zero missing ones out of 640,367. Both extracted queues delivered 98,317 entries exactly once under failures.

At f9a3841, instance chains, motion, quadrics and volumes remain CPU for regular rays. The first probe observed CPU fallback for nested and moving instances. Mixed curve scenes also rejected the accelerator. No separate volume-boundary proof. Unsupported scenes, residual errors and the missing stack block release. The mesh captures were also reused for visibility, linking, triangle-floor and subdivision variants. See [code and reproduction map](map.md).

**Numerically tested.** The standalone shading test passed per-value checks but lost on total time at all seven sizes. [Medians and ranges](../METAL.md), [raw timings](shading.tsv), [absolute errors](errors.tsv). No renderer integration.

**Source only.** 67 build contract tests passed. Syntax checks used retained ISPC stubs after the paused build proved incomplete. Metal compiler emitted signed comparison warnings. Solaris selection exists in source. Live cancellation and close still need the paired build.

Merged, not built as a full stack. fix/metal-xpu-safety from 4956a51 incorporated all four Metal topics in 3a06cda, pinned by 5de54ed. Committed, not built as a stack. feature/metal-regular-rays from 3a06cda holds 7573cad, db2eac3, 8aa72b2 and f9a3841 unmerged. Disk 14 to 15 GiB. Weekly usage unavailable before and after. Independent high-effort review inherited the main model before the helper model rule changed.

[Continued field checks and numerical diagnosis](fields/README.md) supersede the earlier geometry limits.
