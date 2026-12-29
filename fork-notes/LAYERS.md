# Physical layers in DwaBase

## Choosing the interface

Use DwaLayer to mix paint parameters. Use the existing clearcoat for its familiar finish. Batch 5's Polished Pigment handles a single smooth, aligned, bending clearcoat over plain Lambert pigment with darkening off. It combines a mirror with a reciprocal attenuated diffuse term and sums internal returns. Keep that narrow model for its supported cases.

A separate stack node could represent arbitrary depth but would require new traversal, binding validation and vector parameter storage. Extend DwaBaseMaterial instead. Physical Layers defaults off. Three groups, outside first, limit the number of mask combinations to eight. Each exposes a texture input for coverage, IOR, roughness, anisotropy, normal, thickness in mm, transmission colour at 1 mm, scattering per mm and phase asymmetry. The physical units cancel directly. Never apply stage scale to those inputs. Empty slots disappear before resolving indices and paths. Coverage chooses entire columns so an internal return sees the same holes.

## Transport

On entering from air, resolve the existing base. Evaluate film textures only for active masks. Emit native mirror or anisotropic reflection for each potentially visible top interface, weighted by the chance of reaching it through gaps. Use the adapted normal in its energy estimate. Keep outer specular and diffuse labels and their light sets. The base keeps its own labels. Internal events consume no extra scene path depth.

Fast mode adds backscatter above the base and applies the remaining RGB throughput once through BsdfBuilder. The solver sums internal returns, including absorption on both crossings. EON, sheen, subsurface, metal and glass retain native lobe or subsurface sampling. Flux weighting cannot refract a buried highlight or change its width. Glass and subsurface remain approximations.

Accurate Layers (`layer_walk`) is optional. Since batch 46 every evaluation walks through the layers once and connects each event to the light, without a table. It covers plain pigment and metal under up to three layers, with mirrors, rough and brushed metal, bumps, particles and scattering depths up to 8. Other bases, film and deeper scattering use fast transport. It is reciprocal within noise. Fast mode is a directional approximation. Vector medium IOR currently assumes air. See [batch 46](batch-46/README.md).

## Budget and validation

The shared C++ solver runs per active lane. ISPC evaluates textures, constructs lobes and samples the result. Solver output occupies 24 bytes per fast point or 416 bytes per accurate point. These sizes exclude native lobes, arena alignment and temporary storage. See [measurements](batch-06/README.md) for what was tested and [the earlier design](batch-06/design-before.md) for the polished-pigment derivation.

## Combined validation

Film belongs to the selected interface. Its directional response feeds the layer transport. A zero mask removes the corresponding layer. Keep legacy coat for existing assets. Use the walk when a narrow transmitted peak or tinted internal reflection is important. The table still has finite angular resolution.

Numerically tested in batch 10 with 65,536 lane comparisons, masked endpoints and 48 furnace cases. Prepared frames and reuse of identical channel walks cut unequal-channel setup from 8.71 to 5.71 ms per shading point on the profiled input. A table draw costs about 51 ns once prepared. The film and subsurface check exercises the entrance response. Only the combined renderer can validate exit paths, path labels and IPR invalidation.

## Why the Batch 38 comparison was inconclusive

Source trace and inspection of the saved renders. Both fixtures used albedo 0.8, full outer coverage, a 0.5 mm outer layer and the same outer transmission `(0.9, 0.4, 0.1)` at 1 mm. That shared outer layer strongly colours the buried response. The one-layer fixture set outer roughness to 0.05. The three-layer fixture left it at 0.2, added a 0.3 mm second layer with scattering 4/mm, and set third-layer roughness to 0.4. The three layers share IOR 1.5, so the buried boundaries have no index contrast. The third layer has white transmission and zero scattering. It is effectively optically neutral in this fixture. The second layer can still contribute neutral backscatter, with an optical depth of 1.2 before phase weighting.

The three-layer fixture requested Layer Walk but left the base at specular 1 and metallic 0. Those settings pass neither the pigment gate, which requires specular 0, nor the rough metal gate, which requires metallic 1. With the normal USD defaults, the source therefore uses fast flux adding for both fixtures. The 9 s and 8 s recorded in Batch 38 cover whole jobs. They give no estimate of Layer Walk cost. The common outer tint, matched indices and clear third layer explain why similar orange pictures are plausible. The comparison cannot show how much of the difference came from layer 2, the outer roughness or sampling. No fault was demonstrated, so the solver stayed untouched. A controlled follow-up holds outer roughness, mode, base and lighting fixed, then toggles only layer 2 or 3. Include a buried absorbing layer with a contrasting IOR and an independently eligible walk fixture.

## Layer Walk cost at equal noise

History. The table solver described here was replaced in batch 46.

Historical numerical harness and recorded profile, not a new sculpture timing. `LayerExit.h` builds a 387-float response per eligible point. `LayerWalk.h` traces 4,096 paths per distinct compatible group of RGB channels, up to 12,288 paths in the three-group case, each bounded at 512 events. Boundary sampling, scattering paths and the paired white normalization are setup work. The projected 8 by 16 table is cheap to draw from once built. ISPC currently invokes the C++ solver one active lane at a time. Batch 35's special 64 × 64 quality probe sampled 1,102 of 1,128 active worker stacks inside the solver and timed out before the final EXR. Batch 38 did not reproduce that test, and neither batch measured this cost on the sculpture.

1. Reuse prepared work for exactly identical transport inputs. Start with frame and interface data shared even when the outgoing directions differ. Cache an entire exit response only when direction, media, masks, film, normals, tangent and other response inputs match exactly. Record hit rate, memory and invalidation on texture and IPR edits. The existing channel and frame reuse preserved output in the numerical harness.
2. Reduce variance per internal path. Test stratified boundary/free-flight draws or a fast-flux control variate with an independently sampled residual. Account for the paired white ratio and angular table error. Choose the internal sample budget from measured mean error and variance over independent seeds. Cutting the fixed path count alone does not establish equal noise.
3. Reduce work per event. Profile boundary, scattering and table accumulation separately on the sculpture and an eligible controlled fixture. Try packetizing independent internal paths where the profile supports it. Preserve random streams and estimator weights first, then compare scalar and vector results, furnace energy, bias and wall time over repeated seeds.

Judge all three against matched image error, including layer table variation in addition to camera sampling noise. Keep a fixed light and view, log the actual fraction of walk-eligible points and compare the time needed to reach the same error. These are candidates for the next performance round.

Batch 40 verified the walk on Veiled Face. The dominant sampled subroutine was rough-interface crossing. Its first optimization was held after a solver timing regression. The merged change classifies interior exit sectors without `atan2` and keeps the original calculation near sector boundaries. It reduced the isolated solver median from 1.854 to 1.733 ms/table with bit-identical tables. The 96 × 72 sculpture render was within the observed stock image and time spread. [Batch 40 measurements](batch-40/README.md)

## Reciprocal smooth limit

[Batch 41](batch-41/README.md) adds a dense intensity reference and a checked directional adding prototype for aligned smooth absorbing films over a Lambert substrate. Both separate delta reflection from diffuse return, including repeated internal returns. The prototype is standalone. The existing renderer still uses the exit table and keeps its eligibility. An exact identity Beer-weight optimization is merged. It benefits clear-layer solver fixtures, with no speedup established on Veiled Face.

## Batch 51 native transport

NativeSurface.h evaluates layer slots at the hit. It keeps the accurate solver for eligible plain pigment or metal. Legacy settings, complex bases, scattering above the supported optical depth and varying particle parameters use NativeLayerFlux.h. Partial masks select coverage subsets and RGB adding terms. This preserves the CPU path choice and its known legacy brightness bias. Compare layer-fast, layer-dense, layer-bases and layer-white in the [paired results](batch-51/results.tsv). A comparison against CPU cannot independently certify energy conservation.
