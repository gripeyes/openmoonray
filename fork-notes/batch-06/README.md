# Batch 6 evidence

## Numerically tested

The [comparison](layers.png) and [worn lacquer](worn.png) use harness angular tables under shared studio lighting. The adapter in stack.h exercises real scalar lobes and the production transport solver. It bypasses DSO loading. The worn sample interpolates depth and coverage. The skin target is an optical proxy.

[Error by material and angle](errors.tsv) compares 21 incident cosines across RGB against batch 5. Fast improves directional energy on nine materials but cone error increases for lacquer, stone and metal. A multiplier on a base lobe preserves the ratio of any two angular samples. It cannot broaden buried metal. On metal the cone error increases from 0.04728 to 0.25842 and the walk reduces it to 0.01517. Energy error remains 0.04261 against the old 0.04175. The white compensation and the reference single-scatter losses differ, especially on frosted glass. The walk shows fixed angular noise and broadens tiny highlights.

[Tests](test.txt) include 48 furnace cases with 30,000 draws each. Worst white deviations for fast and walk were 0.001413 and 0.004879 sampling each lobe, or 0.010936 and 0.014267 sampling the mixture. The 65,536 mixed lanes test the scalar and vector exit lobe with and without the response table. It does not execute the entire material in ISPC. The 180 earlier lobe cases matched fields 1 through 13. Separate Beer, identity, zero coverage, tilted normal and opaque mirror tests check the composition. Stage units 1 and 0.01 preserved all three mm values in Houdini USD.

| Two tints, normal view | Legacy | Fast | Walk |
|---|---:|---:|---:|
| Setup with one changed thickness and a draw, µs | 0.269 | 9.621 | 3055.6 |
| Native lobe draw, ns | 59.38 | 39.68 | 50.79 |
| Proposal draw, ns | 76.60 | 54.35 | 73.69 |
| Estimated ms at absolute SE 0.001 including one setup | 2.007 | 0.967 | 3.375 |

The proposal estimate uses 300,000 draws and conditional variance for a fixed table. Means differ. This is a noise comparison for one integral. It excludes bias, walk table variance, scene traversal and live edit latency.

## Source only

Three simultaneous interfaces each need up to 152 bytes for a scalar anisotropic lobe and 24 for Fresnel, plus 104 for Lambert or 184 for flat diffuse and the solver output. Allow 8 KiB per lane for extra persistent payload including divergent branches as an engineering estimate. Only the 1548-byte solver output bound is exact. Arena peaks need a matching build.

From the super-repo export B=$HOME/coding/moonray-dev/batch-06 and source "$B/env". Check other builds before each job. Run bash "$B/recheck" for merged syntax, bash "$B/gendwa" for authoring and bash "$B/binding" for converter checks. In batch-06 run bash unitbuild, bash runtest and bash runbench sequentially with the small harness objects available. Check [live edit evidence](hydra/trace.md) before running the strict test with a rebuilt delegate.

## Measured in a running renderer

No batch 6 renderer measurements. A matching build is required to confirm full DSO linkage, vector stack parity, native glass and subsurface integration, renderer memory and Solaris edit delivery.
