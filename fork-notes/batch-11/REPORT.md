# Batch 11 · fixture lighting

[Still life](still/harness.png) · [Kelvin comparison](kelvin.png) · [Existing paths](MAP.md) · [Hydra trace](hd/trace.md) · [Results](../results.tsv)

## Measured in a running renderer

Only the temperature plate used Karma 22.0.508. The installed MoonRay predates these topics. The white plane under one distant light gave 1.052144 in each channel without temperature. Divide the RGB means in means by this neutral value. Across 2000, 3000, 4500, 6500, 8000 and 10000 K the maximum channel difference between the physical function and Karma was 0.00760. Against Houdini's UsdLux helper it was 0.00104. The historical fit remains the default. The two calculated rows and the measured row share exposure and a 2.2 display gamma. See [Karma lights](https://www.sidefx.com/docs/houdini/solaris/kug/lights.html#base).

## Numerically tested

The 64 spp [harness](still/README.md) traces geometry and reflection rays with the shared emission and IES functions. The grid retains the rectangular aperture. The lamp leaves the arch quite dark. The sheet uses a synthetic Type C distribution and a common exposure.

Use Shaping preserves the area emitter. Use IES applies an LM-63 asset to rect, disk, sphere or spot. The [UsdLux shaping inputs](https://openusd.org/release/api/class_usd_lux_shaping_a_p_i.html) supply fallbacks when there is no native override. Normalization uses the spherical mean. The proposal is a 256 by 256 equal-solid-angle table mixed with geometry. Off-grid spikes can still be noisy. TILT=NONE and embedded tilt at zero are supported. External tilt files and malformed data issue a diagnostic and leave the light unprofiled. Black profiles remain black. The 16 MiB and two-million-value limits bound file parsing.

[Sampling log](mergedcheck.log) uses 32 seeds of 65,536 draws, compared with 512 by 512 quadrature. IES geometry and mixture gave 0.357 and −0.863 standard errors. Square and fitted disk proposals gave −0.458 and 0.865. Estimated time at equal variance from measured ns times squared standard error is 70% for the IES mixture and 45% for the fitted disk relative to their baselines. These are isolated estimates. The box and disk use analytic sampling in this test. The IES test calls the production helpers and MoonRay Distribution2D. In 6,000 matched draws PDF error peaked at 1.2e−7. The proposal took 1.53 ms to construct. Temperature math cost 3.53 to 341.49 ns per edit. Committed [Light LOP checks](committed.log) measured 1.39 ms median per USD angle edit. Separate disabled-path checks matched 1,200 legacy angular factors exactly.

[Tree trials](tree/run.tOj2Pt/summary.txt) used 24 seeds at 120 ms each with finite lights and stochastic visibility. The angular rule beat both variance biases on many and unequal lights. Few-light RMSE rose from 0.000702 to 0.000800 versus the double mapping. This affects vector sample sequences. All selected means fell within 1.55 standard errors. Production C++ and ISPC agreed on all 36,085 split decisions. The first point benchmark unrealistically rewarded exact enumeration and was rejected.

## Source only

Both paths passed isolated checks after merging. Removing the disabled IES blocks reproduced each prior sample and eval operation sequence. A renderer build must still confirm live Hydra resets, deletion and reconnection, all fixture intersections and filter combinations, OCIO output, reflected shapes, old-scene images and end-to-end noise and performance. Same-path replacement of an IES file may require clearing and reselecting it because the update cache keys on path, scale and normalization. No install or full build was run.
