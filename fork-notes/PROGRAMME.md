# MoonRay material programme

Extend the existing DWA stack. Preserve the defaults. Compare fixed lighting, metre scale, scalar and vector results, energy and time at equal error on the same scenes. Paper decisions remain in papers.tsv.

| Batch | Artist goal | Acceptance test |
|---|---|---|
| 3 | Chalk, plaster, clay, textile edges and dust | Compare Oren–Nayar with EON, the porous vMF limit, and velvet with LTC sheen. Check the white furnace, directional response, sampling density and old settings on the sphere and drape. |
| 4 | Skin, wax and translucent sculpture | Measure channel spread against slab references, random walk and diffusion at scene scales 1 and 0.01. Verify radius, tint and thin edges. |
| 5 | Physical interfaces for glazes and varnishes | Compare a single rough coat over pigment and metal to the stochastic reference, including exiting rays, 75° and total internal reflection. Check reciprocity where applicable. |
| 6 | Physical transport through multiple layers | Compare two interfaces and an absorbing layer to the walk. Measure energy, angular blur and PDF at grazing angles. Test that attenuation is counted once. |
| 7 | Metals and thin films | Compare conductor reflectance, brushed directions and film interference with optical references. Zero film must recover bare metal. |
| 11 | Lighting for the material system | Measure exposure, beam profiles, sampling error and time at matched noise for small sources, domes and edited Solaris lights. |
| 10 | Final integrated check | Rebuild separately when authorized. Render the whole material grid, compare old scenes, test live edits and shutdown, and compare scalar and ISPC images, memory and time. |

## Parked after the combined check

No development started. After the first build, first measure large lights and portals on an interior with a glossy sculpture. Compare equal-time noise and reflection shape against brute force before changing sampling. The ranking assumes the first build passes the gates in BUILD_AND_TEST.md.

|Priority|Candidate|Visible or workflow gain|Risk|Size|
|---|---|---|---|---|
|1|Large lights and portals|High, cleaner interiors and soft shadows|Medium, biased sampling|Medium|
|2|Material library|High, repeatable measured sculpture finishes|Low, preset compatibility|Small|
|3|Speed|High if the walk dominates real frames|Medium, numerical drift|Medium|
|4|Nuke outputs|High, usable masks and Cryptomatte|Medium, EXR transport|Medium|
|5|Pigment and fibres|High, colour depth and textile edges|High, calibration|Large|
|6|OpenPBR|Medium, material interchange|Medium, parameter mapping|Large|
|7|Sky|Medium, outdoor illumination|Low, validation|Medium|
|8|Volumes|Medium, atmosphere|High, phase and sampling|Large|
|9|Path guiding|High in difficult interiors|High, memory and temporal stability|Large|
|10|Caustics|High for glass close-ups|High, convergence|Large|
|11|Native Metal|Potentially high throughput, unmeasured|Very high, backend parity|Very large|

Other deferred items include glitter stability, negative-lobe filters and unrelated Hydra changes. Earlier Cryptomatte notes remain in batch-03/programme-previous.md.

## Sequence after Batch 39

1. Qualify the current controls, Painter masks, old scenes and scalar/vector/XPU output. Track Cryptomatte, deep and LPE delivery through Solaris and Nuke as separate integration work.
2. Measure Layer Walk on the sculpture and an eligible controlled fixture. Use a matched-error budget before making transport more complex. Prioritize reciprocity, buried reflections and anisotropic interfaces, then general microflake layers, depth-dependent SSS and multiscale displacement.
3. Finish the Painter and Houdini weathering tools as inputs to the same material stack. Keep the texture builder responsible for UDIM assembly and conversion.
4. Profile texture and geometry costs alongside layers. GPU work earns its place by matching CPU images and improving time to equivalent quality. Before choosing a guiding integration, recover the rationale for upstream removal at `82e2bb7`. The local commit removes the guide, sampler integration and frame hooks. Its message gives no reason. Keep optics and other parked research outside the current implementation work.

## Sequence after Batch 41

[Reconciled source and programme](batch-41/audit.md) records current features, held branches and remaining qualification.
Advance physical layers first. Bring the deterministic smooth dielectric model into a candidate with separate specular-delta and reciprocal diffuse terms. Test equal-error cost against the current walk. Keep the existing fast mode and current eligibility while the candidate is qualified. Then measure rough and anisotropic interfaces with independent seeded walks. Once those transport interfaces are reliable, prototype general microflake extinction and phase in the existing layers with matched slab and Veiled Face checks. Continue authoring and production integration as separate streams.
