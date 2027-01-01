# Recovery verification

On 1 January 2027 the private release was downloaded and decompressed. Every archived regular file from the Mac matched its local SHA-256 digest. Directory inventories and link targets were also checked. The RATS assets matched the sizes and SHA-256 digests in the pinned upstream revision.

| Group | Verified entries | Parts | Compressed bytes |
| --- | ---: | ---: | ---: |
| install | 31,789 | 8 | 514,130,643 |
| legacy | 18,822 | 17 | 1,103,002,550 |
| scratch | 102,012 | 37 | 2,478,310,945 |
| build-work | 114,623 | 43 | 2,823,671,111 |
| current-source | 18,124 | 7 | 428,686,484 |
| rats-lfs | 93 | 4 | 204,645,305 |

The scratch inventory excluded 810 inactive Unix socket endpoints created by Houdini. Each endpoint was checked against the local file inventory. They contain no saved scene or development data.

The current-source archive preserves the Git databases at superproject commit `a11f29fe23e9f23f27d8ea75c4fd9dd20c83be40`. Subsequent recovery documentation is on this branch. All 20 submodule commits were fetched into independent empty repositories and checked with Git. The branch and tag references were compared with the remote inventories.

## Restore and cleanup checks

A fresh recursive clone of the public branch checked out all 20 exact submodule commits. The installed Batch 53 renderer produced a 128 × 128 RGBA OpenEXR with the development directories removed from their original paths. All pixel values were finite and all three color channels contained nonzero values. Houdini 22.0.508 found the installed package and the seven shared library paths resolved.

An earlier standalone Python shader-loading probe exited with a segmentation fault during shutdown. The cleanup rolled back that attempt. On the next pass all source inventories were rechecked, and the renderer itself completed the scene before permanent removal of the 16 archived development paths.
