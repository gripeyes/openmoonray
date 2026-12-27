# Physical layers • design review

## Authoring and resolution

Keep DwaLayer's interpolation for mixing paints. A generic stack node could represent arbitrary depth directly, but would need new node traversal, validation and vector parameter storage. Extend the existing DwaBase layerable path instead. Start with a bounded pair emitted after parameter resolution. A future explicit ordered stack can feed the same builder, with a fixed maximum checked at authoring time. Never interpret a blend as two boundaries.

The first slice is a polished dielectric over Lambert pigment. Opt in on DwaBaseMaterial only. Use existing resolved pigment colour, shared normal, clearcoat weight, index relative to air, attenuation colour per unit of coat thickness and thickness. Textures modulate resolved values. Coverage mixes complete bare and coated responses, including the mirror. No coat means existing shading. Limit the pair to smooth aligned coats on opaque diffuse front faces, no competing lobes or artistic attenuation. Other cases retain the legacy path. Future media use coefficients per mm times physical thickness in mm, converted from scene distances once. Apply the same coverage logic to the whole ordered column, never independently at each crossing.

## Transport and integration

For exterior cosine u, c is the internal refracted cosine, n the index, F exact dielectric Fresnel and D optical depth. T(u) = (1−F(u)) exp(−D/c). For a Lambert base of reflectance b, precompute R = integral of 2x F_inside(x) exp(−2D/x) over internal cosines. Include total internal reflection. Subtract the transmitted integral in external coordinates from the total attenuated integral to avoid quadrature across the critical angle. The continuous covered BRDF is b T(u) T(v) / [π n² (1−b R)]. This sums repeated diffuse returns. Share arithmetic and quadrature between scalar and ISPC. Cache the series gain per shaded point, with no sample-time allocations.

Reuse the mirror and flat diffuse lobes without another clearcoat attenuator. Keep outer specular and diffuse labels and light sets. The delta uses the mirror's discrete probability. The continuous term samples cosine with density v/π and evaluates the symmetric expression, including cosine only on request. The builder keeps its usual lobe selection and MIS. Internal returns consume no extra scene depth or AOV events. Future rough stacks must supply normalized directional densities for every continuous proposal, preserve delta mass separately and pass sample/eval checks before enabling them.

## Limits and next step

Batch 3 sheen belongs above the entrance with its own energy debit. Batch 4 subsurface replaces pigment transport and owns its exit boundary exactly once. Neither is Lambertian, so neither gets this geometric series. Keep both on existing paths until their boundary kernels are tested. The arbitrary walk is an offline reference, with single-scattering microfacets and planar transport. The fast moment approximation improves two tinted coats but increases coated-metal error. Do not ship it as a general solution. Use the ten directional tables, grazing groups, white furnace, reciprocity, scale and scalar/vector checks before widening scope.

## Accepted scope after challenge

Use Polished Pigment on DwaBaseMaterial with clearcoat bending on, darkening off, zero diffuse and coat roughness, zero primary specular and no competing lobes. This switch belongs to the standalone material. It does not propagate through a DwaLayer blend. An additive mirror leaves the diffuse term responsible for both crossings. Exactly matched indices omit the mirror. Use the existing coat between 1 and 1.001 exclusive, below 1 or above 3. Reject nonzero filtered width, disagreement with diffuse or mirror-adapted normals, and back faces. This includes the horizon region where MoonRay bends the mirror normal. The ISPC medium getter assumes air, so nested media are outside the design.

At 40,000 paths per direction and channel, two tinted coats have directional energy MAE 0.2744 for the outer slot and 0.2925 for the blend against 0.0121 for moments. Coated metal instead gives 0.0418 versus 0.0949. See batch-05/errors.tsv for all ten and tables/README.md for the proxy limits. In the first slice the scalar diffuse sample rose from 35.7 to 44.9 ns. Preparing the coated cache and calling directional albedo three times took 255 ns versus 10.6 ns for the uncoated queries. These are isolated harness costs. The installed renderer was unchanged.
