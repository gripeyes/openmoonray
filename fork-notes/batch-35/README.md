# Veiled Face controls and checks

The clean starting scene reopens in Houdini 22.0.508. Both mesh bindings and all four lights matched the source scene before saving. On reopening, Houdini cooked both meshes and the four lights without an error. The DwaBase is unassigned. Its editable albedo, metalness, roughness, normal and height maps use the existing cloned UDIM tiles. Normal strength, height multiplier and Autobump start at zero.

The separate [exploratory study](archived-study.md) was stopped at the owner's request. Weathering is paused pending review of the control and render checks.

## Houdini panels

Houdini parsed all updated Dwa panel definitions. A saved scene using the prior DwaSkin definition reopened with the updated definition and retained six authored values. The previous override dialogs lacked 135 existing shader inputs across seven Dwa materials. The updated dialogs preserve every prior parameter definition. A Solaris Edit Properties cook wrote the newly available DwaBase mask and film values to USD without a reported LOP error. The definitions were tested from scratch.

[Staged attribute audit](staged-controls.tsv) lists shader defaults, texture bindability and staged labels. [Feature crosswalk](feature-crosswalk.tsv) maps the previous build checklist to known controls and explicitly flags entries that still need a mapping or test. An absent label in the staged override dialog does not establish that the native material node lacks the same control.

Normal, Vector, Combine and Switch Displacement now include the Autobump override, off by default. DwaBase film and layer sliders use physical or normalized ranges. Houdini also authored the tested Render Settings, area-light and mesh controls into USD. These checks used scratch definitions.

## Input connections

Houdini connected map nodes to all 16 listed texture inputs and cooked their USD connections without a reported LOP error. The source evaluates the bound values at the shading point in scalar and ISPC. The layer positions are numbered from the outside in.

| Control | Texture or mask input | Values |
| --- | --- | --- |
| Layer 1, 2 and 3 Mask | Float | 0–1 coverage |
| Layer 1, 2 and 3 Thickness | Float | Millimetres |
| Layer 1, 2 and 3 Roughness | Float | 0–1 |
| Layer 1, 2 and 3 Absorption | RGB | Fraction transmitted through 1 mm. White is clear. |
| Layer 1, 2 and 3 Scattering | RGB | Scattering coefficient per mm |
| Film thickness | Float | Nanometres, 0–2000 |
| Film target and film IOR | Uniform | The target selects one interface. The film IOR is 1–3. |

The bindable entries are evaluated at the shading point. Coverage stays at zero by default, film target is Off, and the layer stack and layer walk are disabled by default.

## Neutral controls in Solaris

Measured in the staged renderer. A technical copy of the sculpture used one fixed camera, a white rectangle light, and no display styling in the renderer. The original bindings and lights remain in the clean working scene. Each series varies one authored input. Tests use frame 32, metre scene scale, locked noise, 96 × 72 pixels, nine camera samples, and four threads. IES uses Off and On.

[Summary](neutral-summary.tsv) · [Test setup](test-setup.md) · [Settings by series](neutral-series.tsv) · [Timing and GPU checks](neutral-matrix.tsv) · [Linear RGB comparisons](neutral-differences.tsv)

All 100 renders across 17 series produced finite, lit images in the requested mode. Each XPU log reported the Apple M2 and positive GPU intersection rays. Both modes show a response on each adjacent settings step, and each response exceeds the cross-mode RMS difference. Minimum response RMS across the full set was 0.00371 in linear RGB. Maximum vector–XPU RMS was 0.00163. These tests exercise GPU rays with MoonRay's existing XPU path. They do not measure shading on the GPU. The wall times include Houdini launch, asset loading and rendering.

## Known concerns

The previous 64 × 64 walk reached 53% in scalar after 60 seconds. The source builds a 387-float exit response at every eligible shading point, tracing 4,096 paths for each distinct scattering-band distribution. ISPC calls this scalar solver for each active lane. This explains the workload. Improving it needs a measured equal-quality comparison.

The legacy fixture sends random-walk RGB radii of 0.587, 0.353 and 0.213 mm into the renderer. The prior version raised each channel to 1 mm. Commit `05b8c9b` lowered the floor to 0.03 mm in metre scenes. This changes ballistic and scattered attenuation. Across eight seeds the staged renderer was 9.02% darker on average. Giving the staged renderer the old effective radii reduced the mean change to +0.000% and kept each seed within 0.076%. This reproduces the cause of the earlier 9.37% comparison. The corrected floor stays.
