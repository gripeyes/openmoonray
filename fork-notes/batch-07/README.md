# Batch 7 evidence

[Studio spheres](data/thin-film-spheres.png) and [thickness sweeps](data/thin-film-sheet.png) are standalone reflection harness pictures. The glass ball shows reflection only. Heated steel uses measured iron and an ideal coating. Copper has a transparent film without chemical corrosion or a scattering crust.

## Numerically tested

The [independent reference](data/bench.cc) uses optical admittance at 401 wavelengths. The production calculation samples 1 nm for coated measured metals and 5 nm otherwise. The comparison covers 198 combinations of substrate, IOR and thickness from 0 to 2000 nm at 65 cosines. Worst RGB errors were 0.000194 at [stored angles](data/sweep.csv) and 0.00565 on [144 additional midpoint sweeps](data/mid.txt). Midpoint columns are metal ID, film IOR, nm, mean absolute error, maximum error and cosine of that maximum. The earlier uniform grid reached 0.03243.

The [rough-lobe tests](core/log) cover GGX and Beckmann. The [additional gold run](core/gold.log) reached 1.00595 red in the white furnace. The [uncoated perfect white control](core/white.log) reached 1.02087 with the same compensation. These are small excesses above unity. The production change leaves the existing energy compensation model intact. [Layer checks](core/layer.log) cover both masks, black and white, a buried interface and extreme roughness. The earlier 180 lobe cases and 131,072 uncoated Fresnel RGB results matched the preceding source.

[Vector data](core/vector.log) covers 18 groups of 32,768 red-channel draws each. Columns give distribution (0 Beckmann, 1 GGX), roughness, outgoing cosine, film flag, time per draw, mean, predicted milliseconds at absolute standard error 0.001 and normalized differences for evaluation, density, sampled response and sampled density. The last four fields apply only to film rows. The maximum difference was 0.00001936. The separate Fresnel test covered all channels on 65,539 mixed lanes.

| Median scalar sample | Analytic | Film |
|---|---:|---:|
| Beckmann | 66.06 ns | 65.29 ns |
| GGX | 52.07 ns | 52.42 ns |

The equal-noise red-channel estimate rose from 19.41 to 23.69 ms for Beckmann and 14.27 to 21.35 ms for GGX. The two materials have different reflectance. No scene-speed claim follows. Table construction took 831 µs on average, down from 2508 µs with complex division. Uniform tables are cached on material update. Varying thickness can pay this cost per shading point. One table is 792 bytes before optional layer metadata.

[Houdini authoring](scale.log) checked 28 sockets including connection, reordering and removal. The same 340.015625 nm survived stage scales 1 and 0.01. [Colour checks](color.log) compared the linear basis transform with Houdini OCIO in Rec.709, ACEScg and Rec.2020. These checks cover the processor and USD authoring separately.

## Source only

Fourteen merged C++ and ISPC translation units passed isolated checks. See [material routing](MAP.md). The rough metal and layer tests use real lobe and solver sources without loading the complete DSO.

## Measured in a running renderer

No Batch 7 renderer measurements. A matching build is required to check shader linkage, actual Solaris changes during rendering, glass transmission, full layer images, frame cost and memory.
