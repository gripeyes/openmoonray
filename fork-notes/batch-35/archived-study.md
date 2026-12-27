# Veiled Face archival study

## Stopped exploratory study

The owner redirected the work to controls and technical tests. Beauty renders were stopped. This records the existing files for reference.

The comparison uses frame 32, the reverse three-quarter view from the previous camera sheet, a 48 mm virtual lens and a warm neutral sweep. A soft lateral key, cooler fill, rim and background wash reveal the face and folds. The camera, lighting and display transform remain fixed across the studies. In the original-material shot the original sculpt and cloth bindings remain. Only the exhibition rig and camera were replaced.

Houdini reopened the older authored material scene with the new staged definitions selected. The tested authored label, fuzz enable, thread type, thread angle and roughness values survived a save and reload. This was a parameter compatibility check in Houdini. The comparison images use the Veiled Face copy. No panel files changed this batch.

The simple scene uses a real Material Library built by the existing Automated Texture Builder from a scratch manifest redirected to the existing cloned UDIM tiles. Copper Oxidation, Crevice Dirt, Dust and Edge Wear are editable native layers. The underlying DwaBase has a thin physical layer and 6 mm height scale with Autobump. Builder code, the original project and the installed renderer remained read-only.

## Weathering sources

- Gravity projected onto the surface guides transport. Accumulation near slow routes and sinks is separate from the trail itself. The prototype routes over connected mesh points and accumulates a bounded seeded field. This borrows Dorsey et al.'s distinction between flow, absorption and sedimentation. [Flow and Changes in Appearance](https://graphics.stanford.edu/papers/flow/)
- Geometry and source location guide where particles reach a surface and what they deposit. The rough SOP uses upward exposure, shelter and accumulation as surrogates for these roles. [Visual Simulation of Weathering by Gamma-ton Tracing](https://faculty.cc.gatech.edu/~jarek/graphics/papers/15WeatheringChen.pdf)
- Exposed substrate, oxidation and deposits stay independently adjustable. Edge wear plays the role of removing or thinning material. [Modeling and Rendering of Metallic Patinas](https://graphics.stanford.edu/papers/patina/)
- Surface height and optical staining are separate outputs. The paper's porous volume and mineral transport motivate that distinction. Chemistry is outside this preview. [Modeling and Rendering of Weathered Stone](https://graphics.stanford.edu/~henrik/papers/sig99/)

The rough HIP emits separate runoff, pooling, deposit and wear point masks plus signed height in metres. It samples the original height textures and preserves the 66,393-point topology and face-varying UVs. Maximum point movement was 1.212 mm. Reopening the rough HIP preserved the input points exactly with weathering bypassed. The seed and viewport mode were exercised. The prototype used the actual mesh. Subdivision-density validation, Copernicus baking, the reusable HDA and Painter slots remain paused.

RfSP is a useful historical reference for export metadata and channel mapping. It targets a legacy RenderMan and Python 2 workflow. The proposed Painter inputs are raw named UDIM masks. [RfSP](https://github.com/pleprince/RfSP)
