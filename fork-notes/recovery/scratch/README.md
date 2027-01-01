# MoonRay scratch recovery

This selection contains MoonRay development scripts, shader and renderer experiments, small scene fixtures, and selected synthetic binary inputs from the native Metal and volume checks. Archive paths are relative to the scratch workspace. The separate private backup contains the broader workspace, including the original versions of path-normalized files.

Extract the archives into an empty recovery directory.

```sh
mkdir moonray-scratch-recovered
tar -xzf scratch-source.tar.gz -C moonray-scratch-recovered
tar -xzf scratch-test-inputs.tar.gz -C moonray-scratch-recovered
```

Files classified as `archived-paths-normalized` use location markers. Replace each marker with the corresponding location as needed before running the recovered scripts.

| Marker | Location |
|---|---|
| `__MOONRAY_SCRATCH__` | Recovered scratch directory |
| `__MOONRAY_SOURCE__` | Active OpenMoonRay source checkout |
| `__MOONRAY_BUILD__` | Local build directory and its staged renderer |
| `__LOCAL_HOME__` | Home directory |
| `__LOCAL_TEMP__` | Writable temporary directory |

The [public file index](public-files.tsv) records each included path and its SHA-256. Some scripts require dependencies or fixtures available through the private backup.

The [Git inventory](scratch-git.tsv) records seven clean linked worktrees and the shallow pin-check caches. The worktree files are recoverable from the listed MoonRay commits. Each cache with a shallow pin was checked against the corresponding source repository with lazy fetch disabled. The empty cache had no objects.
