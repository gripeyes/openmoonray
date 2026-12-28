# Batch 41 · Layer Walk cost and reciprocal smooth-layer reference

The programme was reconciled against super-repo `809b861`, its submodule pins, open branches, the paper ledger, the local paper library, and earlier validation. [Programme and source audit](audit.md)

## What is still broken or unproven

The production Layer Walk is a Guo-inspired forward estimate. It bins directions, normalizes by an estimated white response, and evaluates the resulting table with a cosine PDF. Its discrete mixture and finite draw count do not enforce reciprocity. The separate fast mode gives a cheaper flux approximation. Neither implements the complete models of Guo, Jakob, Belcour, or Weier and Belcour.

The varying-IOR smooth buried-reflector comparison differs from the independent oracle by 53.505% RMS at 4,096 draws and 57.335% RMS at 65,536. Maximum absolute buried flux error is 0.030344 and 0.033373 respectively. This fixture bypasses normal artist-facing eligibility to test the resolver directly. Smooth buried interfaces can produce specular delta returns separate from Lambert reflection. The current table is continuous, and these results do not isolate the amount of error caused by the delta returns or the white normalization. The eligibility restriction stays.

On the absorbing Veiled Face layer settings, the new code has no demonstrated solver or frame gain. The 96 × 72 one-sample guarded vector render loaded the scratch DwaBase DSO and completed with four EXR channels and no reported error. Wall time was 22.65 s and user CPU time was 24.84 s. Earlier comparison renders ran from 14.33–18.45 s wall. The new image differs by 0.004428 linear RMS from the previous scratch image and 0.004494 from the second stock image. Batch 40 observed 0.004485 between two stock runs. The largest channel difference is 0.114343 on one pixel. This is a fixed-settings runtime smoke test with ordinary one-sample variation. The measurements do not establish renderer equivalence or a frame speed claim. The integrated build, old-scene, scalar and XPU image comparisons are pending.

## Exact Beer weight optimization

Moonshine `perf/layer-walk-transparent-beer` starts at `1e7964d`. Topic commit `16a8f80` was merged at `b19f515` after numerical testing and independent review. The common RNG stream, solver interface and artistic controls keep the same behavior. The walk selects a compiled path per shared free-flight distribution. It skips only the identity Beer weight for zero absorption and a finite distance. Nonfinite distances keep the original expression. The first per-segment branch variant was held in scratch after the Veiled synthetic timing did not improve.

The candidate and the Batch 40 exit-sector library gave 15,480 bit-identical float32 values on 40 response tables. The same fixtures gave 240 bit-identical fast-mode values. Five smooth white-furnace angles passed the analytic transmission check. The C++ compile used the installed ABI and the shared C++ resolver used by scalar and ISPC. Equal table values fix the solver’s output error for this benchmark. The seven paired timings measured 17.80% lower solver time for clear fixtures and 2.55% for the colored fixture group. The Veiled layer-input probe measured 0.16% paired gain within the timing spread. [Timing table](solver-timings.tsv)

## Physical model experiment

The independent dense intensity solve models aligned smooth dielectrics, Beer absorption and a depolarizing Lambert substrate. The scalar mode averages Fresnel power at each interface encounter, matching the production convention. The optional resolved mode keeps s and p apart until Lambert scattering. The reference explicitly separates specular deltas from Lambert return. White-furnace analytic checks and branch checks at critical angles pass.

A standalone C++ implementation adds interfaces using power transmission, Beer attenuation and a geometric sum of internal returns. It matches the dense reference to 1.28e-14 maximum absolute directional power error across 8,400 checks. The measured reciprocity residual was zero for the tested diffuse direction pairs and the white-furnace residual was 2.22e-16. These are numerical results for smooth, fully covered, non-scattering layers. The prototype has no renderer integration and no measured frame cost. Directional interface adding is an exact scalar intensity calculation under those assumptions. It is not a port of the paper methods for rough, anisotropic or volumetric layers.

The table comparison averages incoming and outgoing directions over equal projected-solid-angle bins. At 4,096 draws, the eligible smooth and matched-index fixtures showed 4.466–7.678% RMS error versus the reference. At 65,536 draws that dropped to 0.850–1.619%. Their reciprocity residuals dropped from 6.251–10.659% to 1.169–2.150%. This change indicates a substantial finite-draw contribution. The residual also includes bin quadrature and estimator effects. Fixed-seed results at two draw counts do not estimate confidence intervals. [4,096 draws](smooth-stack-results.tsv) · [65,536 draws](smooth-stack-high-samples.tsv)

Next, shape a renderer candidate for the exact smooth limit whose matched specular delta and regular diffuse lobe own disjoint paths. Compare its energy, evaluation, sampling and PDF in scalar and ISPC before expanding eligibility. Rough and anisotropic directional transport should be compared against an independent walk with multiple seeds and controlled delta cases. Start general pigment and microflake layers after those transport interfaces can carry their phase and extinction without double-counting.

## Reproduce the numerical checks

From this directory, compile the standalone adding implementation and pass the resulting library to the check. `BASELINE_DSO` below should be a Batch 40 or Batch 41 scratch DwaBase material. The high-draw result uses a scratch-only `dwaResolveLayerExit` with 65,536 draws in place of 4,096. Use an existing allowed scratch folder for outputs.

```sh
python3 -B smooth_stack_reference.py
c++ -std=c++17 -O3 -Wall -Wextra -Werror -dynamiclib smooth-stack-adding.cc -o "$SCRATCH/smooth-stack-adding.dylib"
python3 -B check-adding.py "$SCRATCH/smooth-stack-adding.dylib"
python3 -B check-smooth-stack.py "$BASELINE_DSO"
python3 -B time-transparent.py ../batch-40/compare-layer-walk.py "$BASELINE_DSO" "$CANDIDATE_DSO"
```

Helpers were Luna low for the programme and branch inventory, Terra medium for the layered-transport papers, Sol medium for the independent dense oracle, and Astra high for one code and validation review. Weekly usage was 37% at start and 38% at handoff. Free disk was about 11 GiB. SpektraSynthetic had priority. No full build or install was run.
