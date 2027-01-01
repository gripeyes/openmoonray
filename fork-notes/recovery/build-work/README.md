# Build 01 work recovery

Source only. This snapshot covers the local Build 01 build tree, its Git bundle backups, and the later promotion and live-edit scratch tree. The roots are identified by their final directory names in the tables.

## Git history and working files

- [Checkout inventory](checkout-inventory.tsv) covers two source trees and all 42 repositories inside them. Every commit reachable from a checkout’s HEAD, refs or reflogs was reachable in its corresponding canonical repository. The check found no stashes. [Checkout refs](checkout-refs.tsv) preserves the original ref names and detached HEADs.
- [Bundle refs](bundle-refs.tsv) covers the 765 ref entries advertised by all 13 bundles. Each advertised object was present and its history reachable through canonical refs.
- [Worktrees](worktree.tsv) records the source checkout, base commit, file state, mode and blob hash for each tracked change and non-metadata untracked file. For a row marked “canonical reachable object”, run `git cat-file blob <git_blob>` in the canonical repository named in the row to obtain the exact bytes. For a deletion row, use the listed HEAD and path to inspect the previous file.
- [Unique worktree files](worktree/) contains the pre-Build 01 renderer CMake change and two rejected-patch diagnostics. The pre-Build 01 RATS index recorded 880 deletions. The 787 corresponding working files still on disk matched their HEAD blobs and are listed as such. Its HEAD can restore the full baseline.

## Build and test material

[Loose-file map](loose-files.tsv) maps 256 originals, including build scripts, dependency context, smoke scripts, USD and RDL inputs, audit tables and test results, to their copies. Identical content reuses a stored copy. The map gives SHA-256 hashes of the originals. In archived text, `/path/to/local-home` stands for the original home directory. Historical build and promotion scripts retain their original operational behavior, including writes to their configured destinations.

[Local assets](local-only.tsv) records scene and asset files by size and SHA-256. These include the editable Veiled Face scene, the live-edit and viewport scenes, converted textures and the Veiled Face asset copy. Keep the listed scene dependencies with the local originals. The three viewport HIP files share one digest. Renderer output, binary stages, generated cache trees and raw logs were left in their original locations. The existing [Build 01 notes](../../build-01/README.md) document test settings, visual references and known results.

## Cleanup disposition

| Location | Approximate size | Disposition |
|---|---:|---|
| Build tree `obj/` | 3.1 GiB | Generated compilation state. Releasing it discards incremental rebuilds and leaves the archive’s source and fixtures available. The workspace protection applies to this tree. |
| Build tree `install/` and `install-batch52/` | 1.1 GiB combined | Staged executables, libraries and plugins. Keep until the owner verifies which stages the launchers and tests still use. The workspace protection applies to these trees. |
| Build tree `src/` and `src-before-build01/` | 831 MiB combined | Reconstructible from canonical refs plus the worktree manifest and archived text. The workspace protection applies to these trees. |
| Backup bundle tree | 205 MiB | All bundle ref histories are reachable through canonical refs. The ref manifest also records their original names. Verify equivalent remote retention before removing the independent backup. |
| Try tree and build-tree scene folders | Varies | Keep local assets and any reference renders required by the original test settings. The manifests identify the retained source text and local scene dependencies. |

Verification compared the 256 mapped files and the three unique worktree copies with their originals after path substitution. Syntax checks passed for all 51 Python and 26 shell scripts. This audit made no build, install or cleanup changes.
