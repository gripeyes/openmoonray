# Texture colour from file to EXR

Source trace. For a future chart, use one tiled, mipmapped colour swatch with identical numeric samples in `swatch.tx` and `swatch.exr`. Keep texture filtering, the working space and the render output fixed. Use an unlit emission map so shading does not change the swatch values. No chart was rendered in Batch 39.

1. `ImageMap` takes `texture` and `source_color_space`. `ND_image_*`, `ND_tiledimage_*` and `ND_hextiledimage_*` take `file`. hdMoonray resolves the USD asset value and the MaterialX `source_color_space` string separately. The string can come from the file input metadata. The map passes the resolved filename and chosen space to `BasicTexture` or to `UdimTexture` for supported UDIM readers. The hex reader uses `BasicTexture` and blends its transformed samples.
2. `BasicTexture::update` opens the image through OpenImageIO and sets up the sampler, mip levels and an optional OCIO processor. Sampling filters the stored pixels first. The scalar sampler and the callback used by ISPC then apply the same RGB transform, preserving alpha. The native ImageMap may apply additional artist adjustments after sampling. Leave them at default for the chart.
3. Shading and film accumulation work in the rendering space. Native `RenderOutputWriter` writes the linear output through OpenImageIO. In Solaris, Hydra sends linear AOV buffers to husk, which writes the output. A viewer can apply its display transform. That transform is outside the EXR values being compared.

| Source setting | `swatch.tx` | `swatch.exr` |
| --- | --- | --- |
| Auto | With working OCIO, the colour reader follows the config's filename rule for this `.tx`. A data rule passes the sample through. | Same decision using the `.exr` rule. The two results can differ when the config assigns different rules. |
| Raw | Bypasses OCIO and old gamma even without a config. The filtered numeric channels are preserved. | Same bypass. |
| Named colour space | A recognised source such as `srgb_texture` in the active config overrides the filename rule and transforms RGB to the working space. | Same source and destination even if the extension has a different Auto rule. |

Auto on MaterialX image/tiled float and vector variants retains the existing Raw default. Colour variants and hex colour readers use Auto. A missing file colour-space opinion leaves those defaults and any existing explicit node setting alone. For Auto or an unresolved named space, the existing legacy fallback can apply gamma to 8-bit RGB when the config/rule cannot be used. `Linear` is a separate baked-source policy that can inspect bake metadata per tile. It is not a synonym for Auto or for an arbitrary named space.

Next render proof is Auto, Raw and a named space on both formats through both reader families. Compare linear EXRs with a known processor result and the Houdini viewport with the same project OCIO settings. Include a Raw hex roughness patch and add, change, then clear the file metadata without changing the filename.
