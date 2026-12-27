# Combined pre-build review

**Merged, not built.** The six local integrations are in [commits.txt](commits.txt), with topic, merge and super-repo hashes in that order. The baseline was c019bc6 and this review began at f900739. See [the lifecycle matrix](LIFECYCLE.md), [branches](pins.tsv), [DWA defaults](dwa.tsv) and [the build gates](../BUILD_AND_TEST.md).

## What the evidence supports

**Source only.** The review used a 202-path inventory, diffs and focused inspection. It does not certify every line or control. The translation unit and data checks are in checks. Three MaterialX template files require their ND wrappers, checked separately in log/mx. Houdini parsed 15 HDAs and 12 dialog scripts. Existing defaults and types matched in all 15 DWA definitions. That cannot prove identical evaluation, PDF and sampling through all 15 instantiated graphs. Authored MaterialX metadata, the entering-side correction and the old vector light-tree rule are intentional exceptions to global scene identity.

**Numerically tested.** The merged battery in final.tsv passed all 25 commands. The first 13 columns of 90 legacy diffuse and velvet rows matched. Legacy Fresnel buffers matched across 1,572,864 bytes. The film, subsurface entrance, sheen and flakes comparison covered 24,576 inputs, with maximum normalized scalar versus ISPC error 3.86e-7 or less. Layer tests covered 65,536 lanes, 48 furnace cases, mask removal and zero/full roughness. The SSS test covered 2,020 lanes and scale 0.01 versus 1, with maximum scale error 1.20e-7 or less. The walk reference and film tests ran separately from the mixed entrance comparison.

**Measured in a running renderer.** Only archived installed-renderer examples on the two sheets carry this evidence. Batch 2 uses flat value probes, with no shape or material detail. Batch 2B emulates a TX bypass with scratch rules. The later material views and fixture still life are harness pictures. They cannot establish production shader appearance. The early wax image clips and the directional approximation softens narrow reflected peaks.

## Failure analysis

- The old double variance weighting exceeded two standard errors in the unequal-light trial (2.336). The selected rule measured 1.544, 0.113 and 0.968 for few, many and unequal lights. At equal time the double rule had lower observed RMSE for the few-light scene. The selected rule had lower RMSE for the other two. See log/tree for all 24-seed comparisons.
- Failed registration could free process accounting before the final child exit. Active and abandoned children also needed draining. The standalone Arras test passed 201 cycles plus three shutdown cases. This uses a scratch socket path. Actual client teardown and husk failure reporting still require the combined build.
- The Hydra fixture had no prototype list under emulation. Supplying it restored the test. The five hdMoonray executables passed with current proxies, including strict layer edits. Same-path IES replacement was exercised with an isolated update body. Native config-only changes need a delegate restart. AOV retirement, product isolation, reconnect and frame delivery remain live tests.
- Early runs used a stale layer adapter, missing archived temperature frames and a scratch filename that shadowed a header. Subsequent runs corrected the harness. The only conflicting local branch is the deliberately dropped Python startup hook. All 132 other inventoried branches are ancestors of their integration lines.
- The review copy passed 58 unit tests, 34 preset checks and 120 graph builds. Source and preset checks cannot establish colour values at rendered pixels.

## Timings on this Mac

The columns are local test timings. They exclude integrated scene setup and renderer scheduling. They are unsuitable for estimating frame speedups.

|Operation|Baseline|New|
|---|---:|---:|
|DWA diffuse to EON median scalar sample|37.22 ns|71.02 ns|
|Velvet to LTC median scalar sample|31.12 ns|33.71 ns|
|Pigment sample|35.85 ns|44.97 ns|
|Exponential flight|2.50 ns|3.16 ns|
|Legacy to fast or walk layer sample|60.26 ns|39.60 or 50.54 ns|
|GGX evaluation and PDF at roughness 1|30.62 ns|32.56 ns with film|
|Temperature per edit|3.73 ns|414.79 ns physical|
|Unequal RGB walk setup|8.713 ms|5.705 ms|
|Shared RGB walk setup|3.201 ms|2.919 ms|
|Measured metal film setup|1.106 ms|0.546 ms|

Saved table outputs matched for the seven setup profiles. The separate 198-build spectral sweep matched its earlier CSV and averaged 434 µs. Equal-error frame timing and the contribution of each feature to the integrated frame remain open. The performance work targets the three most expensive measured setup cases. The different layer models have different means, so draw times alone do not rank their image quality.

## First build

Use the isolated profile in BUILD_AND_TEST.md only after space is available. The clean-build planning estimate is 60 GiB against 22 GiB available. Start with whole-graph comparisons, transport through the actual subsurface exit, live IES reload, native Hydra edits and shutdown. No full build, install or publication ran.
