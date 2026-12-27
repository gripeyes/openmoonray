# Physical layer material edits through hdMoonray

Source only. Test topic `feature/layer-edit-tests` starts at `feature/unit-tests`
(`79acfd0`), which introduces the existing CTest harness. The integration pin
already includes the generalized material-assignment live-update topic
(`1c1bd54`), so both the test base and that integration path were reviewed.

## Hydra graph and RDL2 state

1. An assigned material's `HdMoonray_Material::Sync` consumes
   `HdMaterial::DirtyResource` as part of `AllDirty` and refreshes the terminal
   via `getSurface`. The current integration path also checks terminal identity
   changes and asks for assignment refresh when a terminal is replaced.
2. `shader_utils.cc` groups `HdMaterialRelationship` entries by downstream node
   path and input attribute name. `getTerminalInternal` then imports the nodes
   upstream-first. `MoonrayScene::create` acquires the writable scene context
   and reuses scene objects of the same path and class.
3. `makeMoonrayShader` sets a connected input, or clears its binding before
   applying the authored literal or RDL default. Each fixed slot name is looked
   up independently. Reordering independent nodes or relationship records
   therefore preserves bindings. Reordering the authored layers swaps the
   connections' slot names. Removed slots lose their bindings. An un-authored
   master toggle and direct values return to DSO defaults.
4. `MoonrayAttribute::set(MoonrayObject)` routes Float and Rgb inputs to
   `ValueConverter::setBinding`, which compares pointers before writing a
   binding. `SceneObject::setBinding` marks the binding set and update masks
   on a real change, including a null binding. Retexturing at the same map
   path writes the map's file attribute, preserving material binding identity.

## Renderer and reset

- `MoonrayScene::acquireSceneContext` starts the renderer update. The render
  pass ends it, and `ArrasRenderer::endUpdate` serializes the whole scene for
  a new session or delta-encodes marked attributes and bindings for an
  existing one. The writer emits a null binding when a previously set
  binding is cleared. `BinaryReader` restores the corresponding flags.
- `RenderContext::updateScene` reads the serialized scene. `applyUpdates`
  reaches materials through `Layer::updatePrepAssignments`. RDL2
  `SceneObject::updatePrep` recursively traverses the bound maps and marks
  the material's binding tree changed even when only a map attribute was
  edited. `DwaBaseMaterial::update` calls `DwaBase::update`. The material
  scalar and ISPC shading entry points resolve their parameters from the DSO.
  RDL2 clears prior update flags through `resetUpdates` after processing.
- `DestroySprim` destroys the Hydra material object. The same-path RDL
  objects can stay in the context. Clearing a geometry material path
  chooses the default material through `HdMoonray_Material::assign`.
  Recreating the shader at that path reconciles all of its attributes again.
- The proxy test runs material Sync and assignment, checks per-slot dirty
  masks, and runs RDL2 update preparation for an in-place texture filename
  edit. It verifies deletion with an explicit cleared material assignment.
  Solaris geometry dirty delivery on delete, Arras transport and restart,
  file content reload at an unchanged filename, and rendered shader output
  remain unmeasured.

## Batch 6 numerical checks

Houdini 22 authored all 27 sockets through wiring, reordering and partial
and full disconnection. TestLayerEdits on the installed library detected extra
dirty flags for unchanged bindings. The diagnostic run logged these failures
while retaining the other assertions. The current ValueConverter.cc passed
18 direct change and no-op checks. The installed material class lacks the
current assignment state and its getSurface signature differs. Mixing those
class layouts would invalidate an end-to-end test. Keep the strict CTest on
feature/layer-edit-tests until the matching delegate and shader are built.
