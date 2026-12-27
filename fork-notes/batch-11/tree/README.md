# Batch 11 light-tree split

Numerically tested in run.tOj2Pt. See the parent REPORT.md. `run.QwsmvA` and the saved experimental patches predate the visibility and parity changes.

## Provenance

- Alejandro Conty Estevez and Christopher Kulla, *Importance Sampling of Many Lights with Adaptive Tree Splitting*, PACMCGIT 1(2), Article 25, 2018. Section 5.4, page 12, equations (8)–(10) and Algorithm 3. [Author-hosted paper](https://fpsunflower.github.io/ckulla/data/many-lights-hpg2018.pdf#page=12) · [DOI](https://doi.org/10.1145/3233305).
- Public URL found by web search. Local public PDF extracted with batch-01's PDFKit JXA script. PDF SHA-256 `ee37e6b6326431c80c0da1a61d821af3600f5086cd54ca06ec6fb177b8e6e9ec`.
- Inspected MoonRay checkout `6e9eb4d019eb12260e16999aeb3a46ff986c7190`. Relevant files are `lib/rendering/pbr/light/LightTree.cc` (scalar angular heuristic), `LightTree.ispc` (angular heuristic plus twice-mapped bias), and `LightTreeUtil.cc` (build-time energy mapping).

The paper models inverse-square falloff across the uniform distance interval from sphere entry `a = d - r` to exit `b = d + r`. For positive `a`, the mean is `1/(ab)` and the variance simplifies to `(b-a)^2/(3a^3b^3)`. Assuming emitter energy and falloff are independent, their product variance is `V_e V_g + V_e E_g^2 + E_e^2 V_g`. The cluster standard deviation is the square root of that variance scaled by `N`. The paper maps it with the fourth root of `1/(1+σ)`, splits below the threshold and samples one light after stopping at a subtree.

These patch choices use MoonRay's angular spread. Each evaluates the same shared score in C++ and ISPC. Traversal keeps the quality-zero stochastic case, stochastic branch probabilities and PDF accounting. The patch generator emits only the selected score and retains the existing build-time variance mapping.

| Mode | Behavior |
| --- | --- |
| `scalar` | Existing scalar score `1 - sqrt(2 asin(r/d)/π)` on both paths |
| `single` | Schlick bias using the mapped build-time energy variance |
| `double` | Schlick bias after the extra legacy ISPC mapping |

Both paths use half the full box diagonal as radius, which is the existing scalar computation and can round differently from the former ISPC half-diagonal. ISPC uses the degree-seven Taylor series below a ratio of 0.125 to avoid a cancellation in the default `asin` implementation. C++ keeps `std::asin`. Transcendental approximations can still move a decision near a threshold. If the stored bias rounds to 1, the single mode splits that node at any positive quality. This is most likely for large absolute energy variance. Mode selection should account for cost as well as variance.

## Run

```sh
cd ~/coding/moonray-dev/batch-11/tree
./bench.sh 100 16 4096 0.5
repo=/Applications/MoonRay/source/openmoonray-v2026.51.0/moonray/moonray
python3 patch.py --repo "$repo" --mode scalar > chosen.patch  # or single, double
git -C "$repo" apply --check "$PWD/chosen.patch"
git -C "$repo" apply "$PWD/chosen.patch"
```

`bench.sh` defaults to the existing MoonRay install's ISPC binary. `ISPC` and `CXX` override the executables. Arguments are trial milliseconds, seed count, fixed sweeps per seed and sampling quality. Run on a quiet machine. Each run preserves CSV results and its summary under a new `run.*` directory. Only the final git apply writes to the checkout.

## What the checks measure

- Parity calls the actual shared C++ and ISPC helper over mixed lanes and the tail of a partial gang, 36,085 cases per mode. It checks finite confidence, range and maximum absolute error of `2e-5`. It reports decision disagreements near a threshold and fails on disagreements outside the tolerance or at endpoint thresholds. The original scalar angular expression also serves as a bitwise scalar control.
- The timing harness uses 8, 512 and 256 analytic lights over eight shading points. The unequal fixture includes lights 10,000× the normal range and a simple shadow screen. Each seed runs all modes in rotated order at the same time budget, rounded up to complete batches of 256 point samples. The output shows realized time, nanoseconds and direct light selections per point sample, and the relative RMSE across seeds and points. It also reports paired differences in seed-average relative MSE.
- Each light samples one uniform position on a horizontal rectangular emitter for the shadow test. The geometry term stays at the emitter center. The reference integrates the exact rectangular footprint against the finite periodic slats and sums the resulting mean contributions. Light selection and shadow sampling have separate RNG streams. At least one emitter in each fixture must have partial visibility, so even full enumeration has shadow noise.
- Fixed-count trials check the spatial mean over independent seeds against that reference within two estimated standard errors. The script exits nonzero if any case exceeds two standard errors. This is a finite-sample diagnostic with nine comparisons. A threshold crossing can occur by chance. Equal-time trials are used for noise because finishing at a wall-clock deadline can couple sample count to work.
- The timing harness is single-threaded C++. Its synthetic median tree, softened center-distance branch weighting and occlusion screen are fixtures. The measured result excludes production BVH topology, culling, BRDFs, ray accelerator and SIMT occupancy. ISPC is exercised for score parity separately. Renderer noise, MIS behavior and live performance require renderer tests.
