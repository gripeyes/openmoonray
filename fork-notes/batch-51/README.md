# Batch 51 • native graph and transport

Based on superproject 1e7189f and MoonRay de0ebe8. Local MoonRay merge e3179ed includes feature/metal-graph-transport, feature/metal-analytic-hits, feature/metal-filter-paths and feature/metal-opmaps in dependency order. Incremental staged builds only. The installed renderer remains batch 46.

## Evidence and failures

[Paired comparisons](results.tsv) cover 239 CPU vectorized and native Metal scene pairs across incremental candidates. Each pair has identical scene hashes, matching sample settings, verified log and image digests and an explicit native completion record. Fixed and tilt rows use the corrected GPU image with the original CPU reference. Pixel samples are per axis. The residual includes noise from both renders. A zero reference mean uses absolute units. Channel averages can hide local errors.

- The first clearcoat return furnace was 43.96% bright in red. Using the CPU Fresnel scale separately from sampling weight reduced the mean difference to 0.38%. CPU and Metal peaks were 1.127 and 1.116. Return and control scenes differed by at most 0.42%. The legacy layer furnace still inherits CPU energy bias. These comparisons do not establish conservation, reciprocal transport or agreement of every sampling PDF.
- Independent source review found insufficient layer lobe capacity, an incorrect legacy isotropic distribution and precision loss on distant spheres. The fixes allow 13 lobes, use Beckmann and stabilize the spherical cap computation. Layered base, dense and fast comparisons differ by up to 0.60%. Structured fuzz and polished pigment tests included white surroundings.
- Per-lobe light selection has the highest residuals, up to 204% for the split blue channel. Shared and unlinked red differ by about 3%. Empty sets are black on both. Oriented normals still show filtering differences up to 1.64% in channel means. The moving instance fixture has isolated bright samples.
- State layers were checked separately with mode-specific output filenames. Maximum absolute differences of channel means for camera pan, turn, deforming mesh, moving instance and combined motion were 0.000858, 0.000452, 0.000083, 0.000094 and 0.000012 respectively.
- Native Direct husk wrote named flat Cryptomatte and ran the four guide configurations with OIDN 2.5.1. Nuke 18 beta terminal selected the native flat matte and read and flattened CPU deep. No native deep result or visible Houdini or Nuke session was qualified here.

## Veiled Face

640 × 640 crop, original ten texture inputs, four threads and a 100 spp CPU reference. The earlier CPU reference and timings were explicitly reused across runtimes. Estimates use total elapsed time and inverse square error scaling. Early GPU timings at 4ac0e77 precede analytic geometry, selected filters and extended OpMap. The last two measurements include all changes at 802250b. Fine noise persists on the veil.

| Renderer | spp | Total seconds | Relative error | Estimated equal-quality speed |
|---|---:|---:|---:|---:|
| Vectorized CPU | 16 | 32.62 | 10.76% | 1.00× |
| Batch 50 warm Metal | 64 | 27.54 | 10.03% | 1.36× |
| Batch 51 early cold Metal | 64 | 28.38 | 10.03% | 1.32× |
| Batch 51 early warm Metal | 64 | 27.07 | 10.03% | 1.39× |
| Batch 51 cold Metal | 64 | 28.25 | 10.03% | 1.33× |
| Batch 51 warm Metal at 06b511a | 64 | 26.39 | 10.03% | 1.42× |
| Batch 51 warm Metal at 802250b | 64 | 26.74 | 10.03% | 1.40× |
| Batch 51 cold Metal at 5023be2 | 64 | 29.00 | 10.03% | 1.29× |
| Batch 51 warm Metal at 5023be2 | 64 | 26.90 | 10.03% | 1.40× |
| Batch 51 first cached run at 6ef7ec3 | 64 | 27.37 | 10.03% | 1.37× |
| Batch 51 repeat at 6ef7ec3 | 64 | 27.18 | 10.03% | 1.38× |
| Batch 51 cold Metal at 7d5fcd2 | 64 | 33.15 | 10.03% | 1.13× |
| Batch 51 warm Metal at 7d5fcd2 | 64 | 30.36 | 10.03% | 1.24× |
| Batch 51 cold Metal at 2453710 | 64 | 32.02 | 10.03% | 1.17× |
| Batch 51 warm Metal at 2453710 | 64 | 29.84 | 10.03% | 1.26× |

At 2453710 the cold and warm float images matched. The sRGB preview matched 7d5fcd2. Preparation took 2327 and 360 ms, including 1935 and 8 ms of program work, with 430 MB of images. Peak process memory was 1159 and 1157 MB. The warm run took 2.30 seconds longer than Batch 50. Weekly usage reached 50% from 36%. Free space was 9.9 GiB, with about 199.3 MB of batch scratch including compressed evidence.

At 7d5fcd2 cold and warm pixels matched. The comparison with 6ef7ec3 failed the strict 1e-6 threshold on 1.4% of pixels, with RMS 0.00002188 and peak absolute difference 0.00648. Warm GPU time rose from 26.49 to 29.49 seconds. The cause was not isolated.

At 6ef7ec3 program preparation took 9 and 2 ms. Both runs used cached pipelines and peaked at 1168 and 1166 MB. The repeat matched 5023be2 in oiiotool. Weekly usage reached 43% and available disk was 8.8 GiB.

The 5023be2 warm output matched 802250b in oiiotool. Program preparation took 1618 and 8 ms. Peak memory was 1171 and 1167 MB.

Cold and warm images matched. Cold and warm program preparation took 1616 and 6 ms at 802250b. Peak memory was 1166 and 1169 MB. Image residency accounted for 430 MB. A single warm timing cannot establish a convergence or throughput improvement.

## Implementation map

Under MoonRay lib/rendering, rndr/native/NativeScene.cc lowers bounded programs, selectors, primvars, IES, motion and output requests. NativeFilters.cc packs path conditions. NativeRenderer.mm specializes pipelines and stages scene data. The Metal accelerator and primitive group share custom-hit records with the existing intersection functions.

Under rt/gpu/metal/native, NativeSurface.h evaluates maps and lobes. NativeMapNoise.h evaluates seeded Perlin noise. NativeLayerFlux.h resolves fractional coverage, RGB adding and exit terms. NativeWalk.h evaluates supported spatial fields at walk events. NativeLight.h samples emitters and reduces filter trees. Native.metal.h carries shutter and instance state, analytic hits, light selection, MIS and output routing. NativeTypes.h is the shared record layout.

The specular albedo topic b02287e merged as c48a100. The specular-guides scene compared seven RGB layers on smooth and rough glass and metal. Maximum mean difference was 0.000261 across 21 finite channels. Sampled guides use a separate random stream. Delta transmission and polished mirrors use their analytic throughput.

The USD wrap topic 282e527 merged as dacaab0. All 16 S/T combinations ran on two fixtures. The asymmetric corner image agreed within 0.66% on channel means. The high-frequency clamp fixture differed by 2.23% in red. Mip selection and seam filtering remain approximate.

Weekly usage rose from 36% to 42% at this checkpoint. Sol medium covered map and material lowering and light sets. Astra high worked on LayerFlux and a separate Astra high reviewed integration before the final analytic, filter, OpMap, AOV, wrap and glass additions. Free disk went from 11 to 9.6 GiB. Scratch used 185 MiB.

## Brushed glass and sampling

MoonRay feature/metal-brushed-transmission from dacaab0 landed as 5ac35e1 and merge 06b511a. DWA uses two Beckmann widths for reflection and their arithmetic mean for transmission. Each direction is clamped separately. The independent transmission setting applies the same construction to its own roughness. The initial thin and unit-index gates were superseded by the [brushed sheet changes](#brushed-thin-transmission).

The original 64 spp furnace peak was 344.37 versus CPU 1.15. A cosine proposal for the broad transmission term with the same mixture PDF for MIS reduced that to 16.92. Including tilted facets when estimating transmission selection under total internal reflection reduced it to 3.87. The RGB residual fell from 212.03% through 19.63% to 9.53%. Outliers remain. The lit shared and independent roughness cases have higher residuals than the first trial (79.35% and 103.78% versus 69.69% and 100.81%). No overall glass speedup is established. The 21-channel specular guide comparison after resampling had maximum absolute mean difference 0.000343.

Numerical quadrature in glass_pdf.py compares integrated directional mass and first moment against forward sampling over the accepted hemisphere. At alpha 0.36, ratios 2/3 and 1.5, view cosines 0.55 and 0.91, maximum absolute discrepancy was 0.000090. This independent mathematical check does not exercise Metal arithmetic directly.

## Directional filtering and DWA families

MoonRay feature/metal-filtered-dielectrics from 06b511a landed at e313aaa, merge 3cfa793. The directional reflection widths and scalar transmission spread use the shared filter. The original wide-base render exposed a 4.30% shift. ISPC did not evaluate explicit directional covariance without a normal map. Moonshine fix/directional-variance-without-normal from 29d541b landed at 0001175, merge ec0b72f. This intentionally changes ISPC shading for materials explicitly requesting nonzero directional covariance without an input normal. Scalar and ISPC now differ by 0.09% on that fixture and scalar and Metal by 0.02%. The -new rows use the corrected staged library on both sides. Transmissive surfaces remain noisy. The build tool now stages libmaterial_dwabase.

MoonRay feature/metal-skin-velvet from 3cfa793 landed at 9b523de, merge a32f358. DwaSkin moisture is a non-bending outer interface. DwaVelvetMaterial_v2 supplies fuzz_coverage as fuzz roughness. The three surface pairs agree within 0.08% in channel means. The artist-distance skin walk with moisture and interior fibers differs by up to 1.63%. Legacy scattering modes remain gated.

MoonRay feature/metal-normal-facets from a32f358 landed at 1a68d5b, merge 2848d6f. NormalFacets.h shares groove visibility, escape and mirroring across scalar, ISPC and Metal. The Metal specialization retains all three escape paths and the bent remainder, with the CPU eight-point escape estimate. Strong and flat normal controls and a tilted furnace ran natively. Means differed by at most 0.44%. Furnace maxima were 1.069 CPU and 1.088 GPU. Bright isolated samples remain in the lit tests. Incremental material and rendering targets built together across this group.

MoonRay feature/metal-legacy-walk (8b0cc41 from 2848d6f, merge e05aedb) and feature/metal-diffusion (4c0b7d1, merge 852788b) extend NativeWalk.h and NativeDiffusion.h. Correcting indirect origin and decorrelating exit trials reduced the legacy white shift from +8.37% to +0.16%. Key and mixed means differ by up to 1.11%. Normalized and dipole key tests across four radii differ by at most 0.28% at 36 spp. White shifts were −0.07% and −0.03%. Noise remains visible. Limits include 64 primary attempts, 64 crossings, 256 walk flights and a ray-width approximation to the CPU footprint.

MoonRay feature/metal-light-motion from 852788b merged at 6041f07. NativeScene.cc, NativeFilters.cc, NativeMath.h and NativeLight.h share shutter rotation and evaluate mapped distant caps. The first moving light fixtures omitted the per-light mb switch. These remain static controls. The moving-active fixtures enable it. Independent time sampling fixed rod and door shifts from 5.23% and 8.55% to 0.18% and 0.32%. Active rect, dome and attached doors differ by at most 0.30%. The moving glossy sun still differs by 6.69% with a 155% residual. The matte isolation differs by 0.02%. The textured cap differs by up to 2.32%. Dome and distant barn doors ran but the latter has a 296% residual.

Native.metal.h keeps pre-shadow values for both MIS proposals. The first LPE test requested an absent second light and failed on XPU fallback. The corrected single-light test reported CPU and Metal pre-shadow totals of 226.558 and 226.741, diffuse 167.345 and 167.328, and beauty 212.832 and 213.003. Zero channels are inconclusive.

MoonRay feature/metal-visibility from 6041f07 merged at 6c7117c. NativeScene.cc compiles the existing visibility expressions into the light transition table. Native.metal.h records primary arrivals and attempts, including camera misses. Default and named output means differ by at most 0.005477 across the moving rect, rod, matte sun and two-light image. Direction-specific mixed lobe masks and multiple simultaneous filters remain unqualified.

MoonRay feature/metal-texture-footprint from 6c7117c merged at 33fc620. ImageNormalMap uses raw signed vectors for encoding 1 and ignores single-image transforms for tiled normals, consistent with scalar and ISPC. Mean shifts reach 1.37% signed and 1.80% tiled. Global blur adjusts UV footprints using the CPU resolution and sample compensation with native ray cones. The blur 3 comparison moved by at most 0.10% with a 5.07% residual. The zero-blur path retains its existing footprint.

MoonRay feature/metal-lobe-properties from 33fc620 merged at 25119d0. NativeScene.cc maps primary properties and Native.metal.h uses normal-incidence Fresnel, lobe normals and roughness axes. The 54-channel glass and metal comparison had a maximum absolute mean difference of 0.000033. The 15-channel subsurface and emission comparison reached 0.000053. Zero channels and complex layered property semantics are unqualified.

MoonRay feature/metal-iridescence from 25119d0 merged at b640cb4. The specialized reflection path in NativeSurface.h evaluates DWA hue direction, ramp controls and mapped thickness at the symmetric half angle. The four pairs differ by at most 0.66% on channel means. The mapped mirror has a 61.60% red residual.

MoonRay feature/metal-map-registers from b640cb4 merged at 802250b. NativeScene.cc allocates postorder results by last use and reschedules high-pressure trees. The first pressure and 35-operation cases fell back. After scheduling and increasing the depth bound, these and five other paired fixtures completed natively within 0.04% on means. The 66-operation chain crossed both limits and correctly failed the native gate.

## MaterialX and camera

MoonRay c2452d8 from 802250b adds typed math, color composition, texture coordinates, ramps, splits and checker. Thirteen 16 spp comparisons differed by at most 0.07% in channel means. Camera merge 61d2fef adds animated projection, stereo, orthographic rays, filter and aperture distributions. Six 16 spp camera comparisons shifted at most 0.16%. Motion channel means differed by up to 0.000261 for tracking zoom, 0.000024 for stereo and 0.000009 for moving orthographic. Filter types 3–5 shifted at most 0.04%. Lens means shifted at most 0.58% with 34.60–36.14% residuals. The CPU warned about unsupported 1×1 mips. The image aperture test verifies execution and average brightness only. Distinct highlight shapes still need visual qualification.

## Brushed glass, dispersion and cookies

MoonRay feature/metal-spectral-glass from 61d2fef merged as 27f3a60. Three native 64 spp tests covered a mapped brush direction, studio lighting and white surroundings. The shader uses the Moonshine primary-only split. Studio RGB mean shifts stayed within 0.26% but residuals reached 81.08%. The white test shifted at most 0.24% with residuals up to 25.07%. Colored speckles remain conspicuous. These comparisons do not prove energy conservation.

Feature/metal-cookie-projection merged as 5023be2. Nine 25 spp pairs exercised original checker, image, ST, mixed original and v2 projection, v2 perspective, orthographic, inverted spherical and two nested blur modes. The largest mean shift was 0.38%. The perspective image showed matching red and green projected regions and boundaries. Individual projector motion and pole behavior remain unqualified. The image path limits each texture to 16 million texels and checks combined curve storage before appending.

## Optical substrates and physical layer coverage

MoonRay feature/metal-layer-base-filter from 5023be2 merged at 9140e9c. The 36 spp CPU conductor run exceeded 120 seconds. At 16 spp CPU took 85.36 s and native Metal 2.13 s, with up to 70.25% residual. This is a fixed-sample comparison only. The dielectric, coated and iridescent comparison shifted up to 0.04%. Metal initially attenuated compensation by layer transmission. Following the CPU order reduced the accurate metal crop red error from 16.7% to 0.013% and the full variance scene maximum mean shift from 2.15% to 0.16%. The filtered two-sphere control improved from 3.89% to 0.26% and the plain control remained at 0.24%. This matches the historical CPU compensation convention and carries its energy limitations forward.

## Physical interface films and DWA wrappers

From 9140e9c, feature/metal-layer-films merged as 2235864. Six 16 spp comparisons covered the three slots, full and partial occlusion, skipped slots, zero thickness and a thickness map. Native mean shifts reached 0.50%, residuals reached 52.70%. The CPU integrates a buried interface at the exact cosine. Metal interpolates a preintegrated angular table for the corresponding incident medium.

Feature/metal-dwa-color merged as 5edd6f3. Four comparisons of diffuse, metallic, emissive and fuzzy bases covered off, hue and saturation, mapped mix and nested TMI. Shifts stayed within 0.02%. Fractional presence correctly failed the native harness because the ISPC wrapper converts it to a boolean. Feature/metal-dwa-adjust merged as 6ef7ec3. Ten comparisons covered mesh specular overrides, roughness remapping, scalar and RGB gain, presence, disable flags, emission and off. Preserving an implicit outer lobe independently of scene specialization changed the plain specular test maximum shift from 0.42% to 0.57%, with lower residuals. Presence remained visibly noisier. Adjust on instance-specific overrides and combined wrappers still needs direct testing.

## Analytic cutouts and motion

Merge dc4f5c7 combines 63d9f68, ba93922 and 0cbe7b9. Four mesh, sphere, box and point cutout comparisons at 36 spp stayed within 0.18% in channel means. Fractional coverage remains noisy. The M2 aborted moving-point work with kIOGPUCommandBufferCallbackErrorImpactingInteractivity at both resolutions, including beauty on the earlier pin. XPU retries failed the native check. Callback experiment 658123d remains unmerged. Using static swept bounds with shutter interpolation fixed both resolutions. The driver internals remain unknown. Moving-point beauty at 16 spp agreed within 0.03% on Metal and 0.00% rounded on separate XPU. Absolute motion channel mean differences were at most 0.000025 and 0.000042 for small and full points, 0.000075 for instanced spheres and boxes and 0.000093 for points with deforming mesh.

## Ray termination

Merge f30df19 tested terminal51-0, -1 and -4 at 36 spp. Native BSDF samples reach the light through blockers only when transmission stops. Scalar CPU relative mean differences were 0.02% at depth zero and up to 1.18% on the very dim fourth-depth result, with high variance. Vectorized CPU also lights diffuse objects through unoccluded explicit light samples in PathIntegratorMultiSampler.ispc. Native means were 25–26% below vectorized at depths zero and one and 92–93% below at four. These are failed vectorized comparisons, excluded from the paired table. Existing CPU behavior is unchanged.

## Legacy rough diffuse

Merge ffb5793 follows FlatDiffuse at zero flatness with uniform or textured width. Area, constant environment and mixed comparisons at 36 spp showed at most 0.25% channel mean shift. The legacy sampler draws cosine directions but reports the Fujii intensity divided by pi. For normal viewing the tangential term vanishes, so the density integrates to 1 − 0.5σ²/(σ² + 0.33), or 0.570858 at roughness 0.9. This compatibility mode is biased. EON and porous remain separate.

## Mixed interior graphs

Merge e7191d4 preserves entry normals, derivatives, view direction and mesh interpolants across dispatches. Native walk-entry51-frame and walk-entry51-attribute at 36 spp agreed within 0.02% in channel means with roughly 10% residual noise. Instance overrides are carried but untested with spatial walks.

## Filter reduction

Merge 3aa9f40 replaces the eight-group stack with parent links, retaining only earlier sibling results during traversal. Both fold51 scenes passed at 36 spp. Left nesting exercised 36 levels with all five operations. Right nesting exercised 13 levels of multiply and add. Channel means were within 0.05% in each pair. The two GPU renders differed in 74.8% of pixels.

## Shutter-keyed attributes

Merge 4593c0e stores only changed second keys on deforming meshes, with one row per key for spatial constants. Continuous typed data shares interpolation in readPrimvar. The three prim-motion51 trials at 36 spp showed 9–10% residual and up to 2% higher means. On a left crop the red mean changed from 203.50 to 92.97 when swapping the keys, compared with CPU 203.09 to 92.53. The right crop changed from 86.44 to 187.49 compared with 85.93 to 186.83. RGB vertex variation was also visible. Static cached geometry and instance overrides retain their original paths. The residual brightness difference is unresolved.

## Displacement

Merge ca772e6 includes 1d3f137, 0f2e9e6 and bae2d8b. Eight 36 spp comparisons cover enabled and disabled procedural relief, checker displacement, signed add, min and max magnitude with object and both tangent vector conventions, cyclic and mapped selection. Largest RGB mean difference was 0.28% on the checker. Switching to 65 reproduced the direct input 1 exactly. Enabling procedural autobump changed 4,934 Metal pixels and 23,951 CPU pixels at a 1e-6 threshold. The ray footprint approximation differs and the change counts include indirect noise. Disabled and enabled images are distinct. Displacement tessellation remains on CPU. The shader supports two keys in source, tested on static geometry only.

## Subsurface trace sets and selectors

Merge 3c24660 compiled trace membership from geometry and part, separate from the selected material. Six 36 spp trace51 cases covered including and excluding the source, Switch and TwoSided walks and projected diffusion, front and rear cutouts, and ColorCorrect with fractional presence. Mean shifts were within 0.40%. This supersedes the earlier wrapper rejection. Although one ISPC helper returns a boolean, rendered vectorized cutouts agreed with fractional Metal coverage within 0.15%.

## Crease attenuation

Merge 4c16bc9 stabilizes the shared principal frame and samples an elliptic cap on entry, including legacy retries. At strength 65 the CPU originally produced black triangles on an umbilic mesh and native means differed by up to 15.74%. Scalar also failed. PrincipalCurvature.h diagonalizes the symmetric tensor in an orthonormal basis, avoiding a negative discriminant and zero eigenvector. The default off path is unchanged. The fixed CPU image no longer had black triangles. Native comparisons were within 0.58% for constant and 0.42% for mapped attenuation at 36 spp. The stable rows repeat the original scene inputs after the fix. The residual includes noise and packed-normal derivatives. The standalone curvature.cc test covered 100,000 skewed frames plus a degenerate metric and an umbilic with maximum residual 3.55e-6.

## Surface outputs

Merge 4cdf50c reconstructs adjacent camera rays, transfers them to the tangent plane and solves in the dominant projection. Quad wire coverage excludes the triangulation diagonal. Three 16 spp comparisons with five float layers each verified finite values and native completion. Mean differences were at most 0.000010 perspective, 0.000005 orthographic and 0.000010 skewed. Skewed dTdx was 0.000544 on both. Animated, lens and instance variants remain unqualified for these channels.

## Surface attributes and moving shadows

Merge 7c5ebe0 extends NativeScene map lowering, NativeSurface shading and NativeWalk entry state. Ten fields51 pairs at 16 spp include integer and ID inputs, normal derivatives, surface position, normals, UVs and ImageMap point footprints, acceleration, velocity and motion-vector lookup. The motion case does not establish that the authored key overrides its default. Stable and near suffixes use the original scenes with corrected motion preparation and closest-hit traversal respectively.

Constant velocity previously read beyond the vector in Primitive.h. Constant and repeated vertex keys now produce identical native pixels. With four valid keys a separate 56% loss remained even at zero velocity and with the material binding removed. Disabling shadows reduced the error to 0.13%. Native.metal.h keeps fast any-hit for static tracing and uses nonopaque closest-hit for moving tracing. Mean shifts fell to 0.12% or less on the moving cards. The open deforming RGB test improved from 2.00% to 0.03%, with residual 4.84%, 2.51%, 5.08%. The original motion-mesh pixels were unchanged. The precise hardware or compiler cause and performance cost of the traversal difference remain unknown.

## Shutter-dependent paint

Merge 7d5fcd2 checks requested attribute key counts separately from mesh motion and retains animated attribute sampling on geometry reuse. In PolyMesh both normal calculation paths used the maximum key count of any attribute. Paint animation could read and write a missing second normal, causing black patches in CPU and GPU images. Both paths now use the normal count. Four stillpaint51 pairs at 16 spp covered constant, per-vertex, disabled and biased shutter cases. The normal suffix denotes the corrected candidate. Mean shifts were at most 0.16%. At shutter bias −2 the left card interior averaged 420.55 red and 178.07 blue on CPU, 422.27 and 178.71 on Metal. Live edits remain unverified.

## Brushed thin transmission

Merge 2453710 follows the anisotropic DWA builder on both faces of thin rough sheets. It preserves the outside refraction ratio. Smooth and isotropic thin glass continue to transmit straight through. Exact unity uses delta transmission in scalar and in ISPC when all transmitting lanes match. Mixed matched and unmatched indices in one SIMD packet still need separate lobes. Near-unity rough refraction has no new numerical guarantee.

At 16 spp brushed sheet and matched-index scenes with caustics had RGB residuals up to 75.40%. Scalar versus vectorized reached 89.60%. Disabling caustics in dedicated 144 spp tests exposed an independent 7.13% excess. NativeScene now honors the DWA diffuse hints for full unbound metal and transmission, instead of reintroducing diffuse when specular paths are disabled. After correction the worst mean shifts were 0.02% for glass, 0.03% for metal. The direct suffix indicates caustics off, not a change of renderer.

## Outstanding conditions

- Varying substrate and incident indices at a filmed layer need additional response dimensions. Varying artist conductor colors need additional film dimensions. Film IOR is uniform in the current schema. Coat on glass, mixed-index SIMD transmission and nested dielectric priorities need coupled interface or spectral state. Microfacet normals under coats and physical layers need coupled escape handling. Glitter needs sampled flake state.
- Dedicated Fabric, Toon and hair closures and Layer and Mix material blending remain open. Both new wrappers reject sided, layered, filmed, SSS and darkened coat inputs. ColorCorrect also excludes iridescent ramps. Adjust cannot nest another Adjust. Switch needs a fixed choice. Selectors reject layered or filmed children and mismatched two-sided subsurface models.
- Programs remain bounded to 128 instructions, 64 levels and 16 live results. Triplanar, hex, other noise families, larger ramps, alternate coordinate transforms, full derivative propagation, and remaining MaterialX nodes need graph lowering and filtering. Singular arithmetic and out-of-range integer inputs remain unqualified.
- Unsupported instance keys, instanced and multi-segment autobump, curves, hair, explicit point frames, full nested motion vectors, time-varying integer and ID primvars, non-rigid light motion, heterogeneous volumes and VDB remain open. Animated orthographic scale remains unqualified.
- Mesh emitters, remaining distant and spot shaping, VDB filters, and trees beyond 128 levels or 16 live accumulators need emitter or filter data. Large rigs still enumerate lights. IES uses geometric PDFs without a dedicated importance mixture.
- Secondary, labeled and LPE-bound material AOVs, heat maps and display filters need more event and film data. LPEs are limited to 32 outputs and 4096 states. Advanced Cryptomatte, reflected, refracted and multi-presence payloads, native deep, checkpoint and resume need persistent per-sample records. Sample maps, fast preview, real-time, multi-machine and path visualization modes remain gated.
- Interactive editing, cancellation during a large mesh, long sessions, renderer switching, auxiliary-only products and visible production qualification remain unverified on this candidate. Direct remains in process. Arras remains available separately.
