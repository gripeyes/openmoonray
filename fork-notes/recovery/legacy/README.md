# Legacy MoonRay recovery

The 2026-12-26 backup and the legacy development checkouts are indexed here. The recovery bundles preserve original Git commit and tag objects that were outside the ancestry of the advertised refs available for comparison. The manifests also record object IDs for history available from the legacy forks and upstream.

## Git objects and original refs

- `repositories.tsv` identifies the original repositories and the old experiment checkouts that share their Git object stores.
- `refs.tsv` records refs from the December backup and from the legacy checkouts. `reflog-oids.tsv` indexes commit and tag object IDs found through reflogs. These tables omit commit messages and reflog messages.
- `bundles.tsv` records the size and object counts for each compact bundle. `bundle-prerequisites.tsv` identifies the refs that exposed each prerequisite and the advertised object at the time of this archive.
- Each bundle advertises its recovered tips under `refs/heads/recovery/<original-object-id>` and any recovered annotated tags under `refs/tags/recovery/<original-tag-object-id>`. Original ref names remain in `refs.tsv`.

Restore into a scratch repository. Fetch the prerequisite refs in `bundle-prerequisites.tsv` for the bundle you want to open. Fetch into temporary names if more than one provider uses the same branch name. Use complete history for those prerequisite refs.

```sh
git init recovered
git -C recovered fetch https://github.com/<provider> <provider-ref>
git -C recovered cat-file -e '<prerequisite-object-id>^{commit}'
git -C recovered bundle verify "$absolute_bundle_path"
git -C recovered bundle unbundle "$absolute_bundle_path"
git -C recovered branch recovered-topic <original-commit-id>
```

Look up the original branch tip or reflog commit in the tables. The absolute bundle path points into this directory. The old Hydra archive includes history shared with the DCC plugin repository. Some prerequisites therefore come from a different provider repository than the original checkout. If a provider branch has moved, use the recorded advertised object ID to locate the appropriate history in a backup.

## Runtime fixtures

`runtime-fixtures` contains 43 USDA files, 16 RDL files, the half-float reproduction script and four historical JSON reports. The RenderVar run report covers 40 cases. `inputs.tsv` records original file hashes before path normalization. Authored dome scenes use the local test texture from hdMoonray commit `77a673e`. Render targets use relative names. When running RenderVar tests, set `FIXTURES` to the absolute path of this directory's `runtime-fixtures/moonray_rendervars` or pass a scratch output path to the renderer. Resolve the legacy textured RDL inputs from their own directories so they can find `../assets/dome_texture.ppm`.

The connector probe and its earlier definition are preserved in `hda-source` as Houdini's VCS-friendly source format. Rebuild either with `hotl -l hda-source/<definition-directory> <output.hda>`. Houdini's `hotl` rebuilt and listed both definitions. Its `usdcat` parsed all archived USDA fixtures. The JSON reports and Python script also parsed successfully. Render execution and Houdini UI loading remain unverified.

## Compatibility experiments

`shims` contains the custom hdMoonRay 10 USD and TBB compatibility files. The scene_rdl2 ARM headers used alongside these shims are already in Git at `moonray/scene_rdl2/lib/common/arm`. The legacy blob IDs are listed in `paths.tsv`.

`paths.tsv` records generated builds, raw Houdini scenes and other files that are kept separately or can be located from their source. It also identifies the dependency symlinks. The rendered images, raw logs, generated HDAs, build caches and downloaded papers are outside this source archive.
