# Batch 42 · Unmerged branch closeout

Base `84494e2`. The [inventory](branch-inventory.tsv) covers 255 local topic heads in 21 repositories. Ten heads are outside their repository's `mac-houdini22` ancestry. Three heads represent two unfinished production topics. No branch or pin was changed.

## Production topics

| Branch | Work finished in this pass | Blocker to merging |
|---|---|---|
| hdMoonray `fix/implicit-shape-sidedness` at `918e800` | SDK test across sphere, cube, cone, cylinder and capsule. Retained Hydra input fails on parent `4573d68` and passes with the topic. Ordinary USD Mesh is the positive control. | Native USD does not expose authored `doubleSided` on these implicit prim data sources and emits no sidedness invalidation for an edit. Both parent and topic fail native true. The installed SDK stage scene index provides no generic stage recovery for the downstream plugin. Fix USD data-source exposure and invalidation upstream or through an application-owned bridge before qualifying the native feature. |
| scene_rdl2 and MoonRay `feature/volume-light-amount` at `f4aa0eb` and `0dc855c` | The compiled C++ and ISPC layout fingerprints match for the base and candidate across Light, LocalParamLight, Rect, Portal, Sphere, Cylinder, Disk, Distant, Env, Spot and Mesh. An existing RATS volume fixture now generates implicit default, 0, 0.5, 1, 2 negative and one-light-at-a-time variants. The linear RGB EXR checker passed synthetic inputs. | The candidate base Light layout differs from installed layout. Mixing the changed header and installed objects is unsafe. The matched C++/ISPC build, generated Houdini control and real volume, mixed surface/volume and portal renders are pending. |

The SDK test also isolated a stage reset issue in the test chain. After replacement and flush, the raw USD stage had removed the prim, while the full USD scene index still presented it to both MoonRay revisions. USD prim deletion without stage replacement passed. This is separate from the sidedness topic. [Native A/B fixture](sidedness/TestNativeImplicitSidedness.cc) · [OpenUSD implicit source](https://github.com/PixarAnimationStudios/OpenUSD/blob/v26.05/pxr/usdImaging/usdImaging/dataSourceImplicits-Impl.h) · [OpenUSD Mesh positive control](https://github.com/PixarAnimationStudios/OpenUSD/blob/v26.05/pxr/usdImaging/usdImaging/dataSourceMesh.cpp)

## Remaining branch dispositions

- Four diagnostic heads. The two Hydra timing heads `ae7d831` and `600b184`, Arras `bcb8229`, and worker `4873ee9` are record-only. The first Hydra head is an ancestor of the second.
- The Python 3.13 startup hook at `3590227` is marked dropped. Its historical tree diverges substantially and it did not provide the intended Houdini lifecycle behavior.
- The rough-boundary Layer Walk trial at `4a021b6` lost the paired solver benchmark. The stacked branch at `112334d` retains that trial. Its exact exit-sector work was separately integrated as `e5d0a7a`.

## Volume verification handoff

The [layout script](volume-layout/check-layout.py) accepts the source and build folders and reads existing compile recipes. It uses only standalone C++ and ISPC probes in scratch. Candidate `Light` CRC is `a4456887` versus `5e71558f` in the baseline. A matching fingerprint is a layout check, not a render or an exhaustive binary compatibility proof.

[Generate the eight RATS variants](volume-layout/make-volume-fixtures.py) from `rats/tests/moonray/volume/equiangular_mis/scene.rdla` in an existing empty scratch output directory. Set `RATS_ASSETS_DIR` to an authorized asset library containing the real `cloud_small.vdb`, not the source LFS pointer. With a matching build, render and compare each mode at identical settings. [Check the EXRs](volume-layout/check-volume-images.py) with the matching OpenImageIO tools and a tolerance chosen from fixed-seed baseline variation. The checker requires nonzero measured response, implicit=1, negative=0, half, double and additivity of separate lights. It tests linear RGB and does not infer a GPU dispatch. Independently validate the surface and portal fixtures and the real control in Houdini.

No new merge is justified by these checks. Tests and notes are in scratch. Full build and installation were outside this pass.

Luna inventoried the branches and located the RATS fixtures, Sol ran the native and retained-input sidedness checks, and Astra reviewed the evidence once. Weekly usage was 38% at entry. Free disk was approximately 12 GiB at handoff.
