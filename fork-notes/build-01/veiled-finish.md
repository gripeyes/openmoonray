# Veiled Face — finished pictures and working scene

[Original look](original-look.png) · [Enhanced look](enhanced-look.png) · [Side-by-side](veiled-looks.png)

Both 960 × 720 pictures were rendered in vectorized mode in the staged build. They use frame 32, the same added 46 mm camera, metre units, 36 camera samples per pixel and Open Image Denoise. The pictures use the same ACES D65 display transform. The EXRs retain their rendered alpha. RGB and alpha were finite in both, with mean alpha 0.53514 and 0.53180, respectively.

The original keeps the material bindings and four lights from the copied scene. The enhanced sculpture uses DwaBase, a low-weight wax coat, the existing albedo, roughness, metalness, normal and height UDIMs, and 6 mm displacement with Autobump. A broad key and bounce reveal the vertical relief. Spread, focus and tint shape the existing rig. The cloth uses its original binding and pose. Existing dark gaps and the narrow cloth edge to the left are visible in both views.

The enhanced height map bounds its displacement lookup to the two authored UDIM tiles. This removed the out-of-atlas errors seen in the first Autobump preview. The explicit RGBA Beauty RenderVar resolves the zero-alpha output from the underspecified stress fixture. It needs no post-render alpha repair.

The editable Limited Commercial scene is named Veiled Face - MoonRay.hiplc. It lives with the independent asset copy and two EXRs in the Veiled Face working folder. Its added camera, native look, height, normal strength, coat, key, fill and beauty settings are editable in the Solaris chain. The original project and textures were read only. The saved scene reopened under the normal Houdini 22.0.508 user package. At frame 32 it resolved the promoted delegate, both cloned UDIM tiles, the 960 × 720 camera, the 6 mm displacement, Autobump and the RGBA Beauty RenderVar. The known socket error at exit appeared after image output.

## Panel layout

DCC topic 9c2d433 is merged and staged. DwaBase and DwaMetal have seven tabs, DwaFabric six. Base is first and Advanced is last. The area-light panel groups Beam and IES Profile. All 945 parameter contracts matched the previous definitions. Houdini replayed older authored values and exercised spread, focus and IES authoring and removal. The panel data is staged for development. The [promoted build](veiled-promotion.md) remains the version verified through the normal Houdini package.

[Base](veiled-panels/base.jpg) · [Coat and layers](veiled-panels/layers.jpg) · [Fabric](veiled-panels/fabric.jpg) · [Metal](veiled-panels/metal.jpg) · [Area light](veiled-panels/area-light.jpg)

The light follow-up 8652ccf puts Properties first inside MoonRay for a RectLight. Its Beam and IES groups are visible on entry. The existing tab set and all 142 light parameter definitions were preserved. The final screenshots came from an isolated staged Houdini session.

Helpers ran on Luna low for inventories and repeat renders, Terra medium for visual checks, Sol medium for implementation and Astra high for one final check. Weekly account use was 53% before and after the final verification window. Free space was 19 GiB at completion.
