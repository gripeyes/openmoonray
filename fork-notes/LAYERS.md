# Physical layers in DwaBase

## Choosing the interface

Use DwaLayer to mix paint parameters. Use the existing clearcoat for its familiar finish. Batch 5's Polished Pigment handles a single smooth, aligned, bending clearcoat over plain Lambert pigment with darkening off. It combines a mirror with a reciprocal attenuated diffuse term and sums internal returns. Keep that narrow model for its supported cases.

A separate stack node could represent arbitrary depth but would require new traversal, binding validation and vector parameter storage. Extend DwaBaseMaterial instead. Physical Layers defaults off. Three groups, outside first, limit the number of mask combinations to eight. Each exposes a texture input for coverage, IOR, roughness, anisotropy, normal, thickness in mm, transmission colour at 1 mm, scattering per mm and phase asymmetry. The physical units cancel directly. Never apply stage scale to those inputs. Empty slots disappear before resolving indices and paths. Coverage chooses entire columns so an internal return sees the same holes.

## Transport

On entering from air, resolve the existing base. Evaluate film textures only for active masks. Emit native mirror or anisotropic reflection for each potentially visible top interface, weighted by the chance of reaching it through gaps. Use the adapted normal in its energy estimate. Keep outer specular and diffuse labels and their light sets. The base keeps its own labels. Internal events consume no extra scene path depth.

Fast mode adds backscatter above the base and applies the remaining RGB throughput once through BsdfBuilder. The solver sums internal returns, including absorption on both crossings. EON, sheen, subsurface, metal and glass retain native lobe or subsurface sampling. Flux weighting cannot refract a buried highlight or change its width. Glass and subsurface remain approximations.

Layer Walk is optional. For plain pigment and eligible rough metals it samples 4096 buried paths, bounded at 512 events each. A paired white estimate restores missing rough-interface energy. The direct interface stays separate. A projected 8 by 16 angular response uses FlatDiffuse evaluation, sampling and cosine PDF. Uncovered base remains native. Mixed materials, subsurface, glass, mirrors and high scattering depths use fast transport. Both modes are directional approximations without guaranteed reciprocity. Vector medium IOR currently assumes air.

## Budget and validation

The shared C++ solver runs per active lane. ISPC evaluates textures, constructs lobes and samples the result. Solver output occupies 24 bytes per fast point or 1548 bytes per walk point including the RGB integral. These sizes exclude native lobes, arena alignment and temporary storage. See [measurements](batch-06/README.md) for what was tested and [the earlier design](batch-06/design-before.md) for the polished-pigment derivation.

## Combined validation

Film belongs to the selected interface. Its directional response feeds the layer transport. A zero mask removes the corresponding layer. Keep legacy coat for existing assets. Use the walk when a narrow transmitted peak or tinted internal reflection is important. The table still has finite angular resolution.

Numerically tested in batch 10 with 65,536 lane comparisons, masked endpoints and 48 furnace cases. Prepared frames and reuse of identical channel walks cut unequal-channel setup from 8.71 to 5.71 ms per shading point on the profiled input. A table draw costs about 51 ns once prepared. The film and subsurface check exercises the entrance response. Only the combined renderer can validate exit paths, path labels and IPR invalidation.
