# Close light comparisons

studio.tsv transcribes area.log and solid.log: rectangle/disk, static/moving, area/solid proposal and pixel_samples 2/10. Each comparison uses its matching vectorized reference at pixel_samples 14 (196 spp). Noise is per-channel standard deviation of the image minus reference, divided by reference channel mean, in percent. Mean shift is the signed mean of the same difference divided by the reference mean, in percent; it measures channel brightness change, not perceptual luminance. These are measured in a running renderer. No absolute brightness was recorded in the logs.

Scenes use a 192 × 96 matte/specular floor, a nearby rectangle (2.2 × 1.7 m) or disk (radius 1.1 m), and optional shutter motion. Compare within each shape/motion pair; the reference is finite sample.

## Numerical checks

mesh-numeric.log reports disk moments 1.9e-6, reverse density 2.2e-5, scalar/vector 2e-4, density max/min 1.031; triangle moments 1e-5, scalar/vector 1.1e-4. Cosine warp moments 2.2e-5, reverse density 1.2e-6, scalar/vector 1e-6. Four matte relative noise pairs (new, before): 0.120/0.120, 0.301/0.554, 0.066/0.071, 0.468/0.765.

solidtest.log reports zero invalid samples in cases 0–9; maximum relative PDF discrepancy 4.52044e-7 (case 2). Angles in log are as recorded. These checks are numerically tested, separate from renderer measurements.
