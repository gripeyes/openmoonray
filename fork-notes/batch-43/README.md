# Batch 43 · Branch completion and publication

## Native implicit sidedness

hdMoonray `fix/implicit-shape-sidedness` started at `918e800` from `4573d68`. Commit `e9d142a` contributes the native `doubleSided` value through a keyless USD adapter, which is an existing extension mechanism in the MoonRay Houdini plugin. The Hydra conversion preserves that bool and the generated topology. The stable data source allows the first authored opinion to reach an already cached prim. The regular USD mesh and Plane paths remain on their existing adapters.

The Houdini 22 SDK test passed for Sphere, Cube, Cylinder, Cone, Capsule, Cylinder_1 and Capsule_1. It also passed the ordinary Mesh and Plane controls. It exercised first authoring, value edits, clear, block, property removal, time-sample invalidation and deletion. The native test exited 1 without the new adapter and 0 with it. An independent review required an A/B stage reset check. The raw USD index removed the old cube, while the upstream full chain supplied a stale cube to MoonRay, both with and without the adapter. Stage replacement therefore stays a separate failed diagnostic. No full build or live viewport render was run. The resolved compatibility test compiled with the Houdini SDK. Merge `aafb2ef` retains both current MaterialX checks and the held branch's retained-input test.

[SDK diagnostic fixture](TestNativeImplicitSidedness.cc) · [Keyless adapter registration in OpenUSD](https://github.com/PixarAnimationStudios/OpenUSD/blob/v26.05/pxr/usdImaging/usdImaging/adapterRegistry.cpp)

## Volume Amount

MoonRay commit `3f30e92` on `feature/volume-light-amount` preserves existing light field offsets by placing the new float in an existing alignment gap. The Clang record layouts and C++/ISPC validator offsets match except for the new member. The RDL schema exporter independently showed a Float with default 1, minimum 0 and the intended label and help across nine light proxy DSOs. The generated Houdini dialog exposed one Float, with default 1 and minimum 0. Its initial label was Volume Multiplier. Scene_rdl2 commit `833eb30` adds the display-name metadata. The real generator’s label-selection step returned Volume Amount for all nine amended schema exports. Regenerating the complete dialog from a rebuilt library is pending.

A guarded scratch render confirmed that both changed libraries loaded and reached render preparation. It timed out at 45 seconds before writing an EXR. The overlay was removed when free space fell below the reserve. Scene_rdl2 `833eb30` and MoonRay `3f30e92` are published on their paired `feature/volume-light-amount` branches and stay unmerged. Matched volume, surface and portal renders are pending. [Fixtures and EXR checker](../batch-42/README.md#volume-verification-handoff)

## Publish prerequisites

Seven upstream-only submodule pins verified fetchable at their OpenMoonRay remotes. The denoiser contains a local fix, so its public fork needed to exist alongside the other component forks. GitHub accepted creation of the owner fork. The main branch uses upstream URLs for the seven upstream-only components and resolves the remaining relative URLs under the owner's fork. The 13 forked component branches were pushed first. All 20 exact pins passed independent shallow fetches before the super-repo push. [Verified pins](remote-verification.tsv) · [Published fork](https://github.com/gripeyes/openmoonray/tree/mac-houdini22)

Luna was used in Batch 42 for the full branch inventory. Sol worked on the sidedness adapter and volume validation in this batch. Astra ran one independent review. Weekly usage was 38% on entry and 39% at handoff. Free disk was about 10 GiB at handoff.
