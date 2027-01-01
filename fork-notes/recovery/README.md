# Restore MoonRay development

Clone the recovery branch with its pinned submodules. This checks out the latest source, including the unfinished light-temperature and render-node changes.

```sh
GIT_LFS_SKIP_SMUDGE=1 git clone --branch mac-houdini22 --recurse-submodules https://github.com/gripeyes/openmoonray.git
cd openmoonray
git submodule status --recursive
```

This restores the same Git LFS pointer state as the development checkout. To materialize the 93 upstream RATS test assets, run `git -C rats lfs pull` with Git LFS installed. The private release also contains the complete assets and their recorded SHA-256 values.

All 20 submodule lines should start with a space. The superproject records the exact commits. The component repositories hold their source and history.

The installed Batch 53 source snapshot is `45c175c89a46fe6ccb61fd7d4b70b57e048613ca`. The two newer source pins entered the superproject at `194eb0d`. Read the [install report](../install-20261231/README.md) before building the installed revision, and the [unfinished handover](../UNFINISHED.md) before continuing development.

[Branch inventory](branches.tsv) maps the previous local topic and component branches to their full commit IDs and remote branches. To restore a topic, enter its repository, fetch the listed remote branch, then create a local branch at the recorded commit. The superproject's active recovery branch is the one cloned above.

## Additional development material

- [Build workspace](build-work/README.md) contains build scripts, test fixtures and differences from the committed source trees.
- [Legacy development](legacy/README.md) contains older Git recovery bundles, Houdini connector probe sources, compatibility shims and runtime tests.
- [Auxiliary history](history/README.md) identifies 90 additional commits and the prerequisites for restoring them.
- [Scratch development](scratch/README.md) contains selected first-party test and development materials. Original scratch files are in the private release.

## Installed build and original working files

The [private recovery release](https://github.com/gripeyes/openmoonray-recovery-private/releases/tag/mac-houdini22-20270101) holds the original build and working files. Sign in with an account that can read the private repository. The public source can be cloned independently.

| Archive group | Contents |
| --- | --- |
| `install` | The installed renderer, Houdini nodes and package configuration, and the shared MoonRay installation dependencies |
| `legacy` | Earlier source checkouts and Git databases, legacy bundles, runtime fixtures, probes and development files in the application folder |
| `scratch` | Development batches, tests, original scenes, failed experiments, linked worktrees and reference outputs |
| `build-work` | Build and test workspaces, staged installations, older Git bundles and trial checkouts |
| `rats-lfs` | All 93 upstream test assets referenced by Git LFS in the pinned RATS revision, under their `rats/assets` paths |
| `current-source` | Local source checkout and Git databases, including local branch names, reflogs and worktree metadata at the archival checkpoint |

To recover a group, use an empty directory on a volume with enough space for both the downloaded parts and the extracted files. This example uses Python 3, Git credentials with access to the private repository, and Zstandard. The downloader verifies each part and can resume after an interruption. The parts can also be downloaded through the release page.

```sh
group=install
python3 /path/to/openmoonray/fork-notes/recovery/download.py "$group" .
awk -v prefix="$group.tar.zst.part" 'index($2, prefix) == 1' /path/to/openmoonray/fork-notes/recovery/SHA256SUMS > parts.sha256
shasum -a 256 -c parts.sha256 &&
  mkdir recovered &&
  (set -o pipefail; cat "$group".tar.zst.part* | zstd -dc | tar -xf - -C recovered)
```

Extract each group into a separate empty directory. Paths inside the archives mirror the original Mac layout. Inspect the recovered files there before moving them into place. The installed build expects the Houdini version and filesystem layout documented in the install report. Some libraries resolve through the directory `/Applications/MoonRay/source/openmoonray/building/macOS` on their way to the shared install.

The [installed file inventory](installed.tsv) records the exact byte hashes for the 4,413 files in the live renderer prefix. The archive also includes the shared dependencies outside that prefix. Older rollback installations already retained on the Mac are outside the install archive.

When restoring the install at its original location, create this directory before starting Houdini or loading the renderer DSOs.

```sh
mkdir -p /Applications/MoonRay/source/openmoonray/building/macOS
```

See the [verification report](VERIFICATION.md), [archive part index](archive-parts.tsv), [SHA-256 checksums](SHA256SUMS) and [RATS asset hashes and sizes](rats-lfs-pointers.tsv).
