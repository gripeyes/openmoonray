# Auxiliary Git history

The eight Git bundles preserve 90 commits from the current MoonRay checkout that were outside the branch backup, advertised remote history and earlier release bundles. They contain 68 recovery refs. The commit list includes detached and reflog history and commits from dropped stashes, including their index and untracked-file parents. The superproject had no additional commits to bundle.

[Commit inventory](commits.tsv) gives every preserved commit and identifies the refs at the tips of the recovered histories. [Prerequisites](prerequisites.tsv) lists the advertised fork or upstream ref that supplied each base commit when checked. All 1,373 local tags matched an advertised tag by object ID. All 21 repositories passed `git fsck`.

## Restore

For the repository listed in the commit inventory, fetch the prerequisite refs in a clone of that repository. Use the source URL and ref in the prerequisite table. Verify and import the corresponding bundle from that clone.

```sh
git bundle verify "$bundle"
git fetch --no-tags "$bundle" 'refs/recovery/history/*:refs/recovery/history/*'
```

The imported refs are under `refs/recovery/history/`. Use the full commit ID from the inventory to inspect or check out any preserved ancestor.

Each bundle was verified and imported into a temporary object store with the original repository available as an alternate. Its indexed commit objects were checked against the inventory.
