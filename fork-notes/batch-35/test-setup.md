# Reproducing the technical checks

## Solaris material and light matrix

- Compose the existing Veiled Face stress USD, frame 32. The scene uses metres. Disable the authored scene lights in the test layer. Bind the same test material to the sculpt and cloth.
- Aim a 48 mm camera on a 36 × 27 mm aperture from (-1.38, 0.67, -2.24) towards (-1.39, 0.46, -0.62). Use a white 1 m square rect light at (-2.2, 1.3, -1.7), aimed at the same target, normalized, intensity 7.
- Render 96 × 72 with 9 camera samples, 2 light and BSDF samples, depth 6, locked frame noise, and the MoonRay Houdini plugin with 4 threads. Render the raw color4f beauty in vectorized and XPU modes. [Fixed and changed attributes](neutral-series.tsv)
- Measure the RMS of linear RGB differences across all channels. Compare adjacent settings within each mode, then compare the modes at each matching setting. Verify the mode, finite nonblank RGB and positive GPU intersection counts in XPU.
- Keep render-settings selection and metre metadata on the session's top layer. Sub-layering the camera and settings prim alone can leave husk using its default resolution, sample count and units.

## Legacy skin cause

Use the prior Part B skin-controlled-artist default RDLA. Compare the archived pre-promotion renderer and staged scalar at frames 41–48 with frame noise unlocked. For the third image at each seed, use the staged renderer and only change the RGB scattering multiplier to white and the radius to 0.003000300030003 m. The legacy shader multiplies that radius by 0.3333, yielding the exact old effective floor of 1 mm in each channel. [Paired image means](skin-clamp.tsv)

## Visualizing the matrix

Convert linear RGB to sRGB at one common exposure for every tile. The comparison sheets include upscaled test pixels. The linear measurements use the original EXRs and never use the clipped display previews.

SideFX documents how an Edit Properties LOP authors the override templates onto the target prim. [Edit Properties](https://www.sidefx.com/docs/houdini/nodes/lop/editproperties.html)
