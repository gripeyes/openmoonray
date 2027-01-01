# Restore MoonRay development

Clone the recovery branch with its pinned submodules. This checks out the latest source, including the unfinished light-temperature and render-node changes.

```sh
git clone --branch mac-houdini22 --recurse-submodules https://github.com/gripeyes/openmoonray.git
cd openmoonray
git submodule status --recursive
```

All 20 submodule lines should start with a space. The superproject records the exact commits. The component repositories hold their source and history.

The installed Batch 53 source snapshot is `45c175c89a46fe6ccb61fd7d4b70b57e048613ca`. The two newer source pins entered the superproject at `194eb0d`. Read the [install report](../install-20261231/README.md) before building the installed revision, and the [unfinished handover](../UNFINISHED.md) before continuing development.

[Branch inventory](branches.tsv) maps the previous local topic and component branches to their full commit IDs and remote branches. To restore a topic, enter its repository, fetch the listed remote branch, then create a local branch at the recorded commit. The superproject's active recovery branch is the one cloned above.
