# Batch 53 build and comparison tools

Copies of the scratch scripts. They expect `~/coding/moonray-dev/batch-53` with the `together` worktree and its `together-objects`, and the staged build in `~/coding/moonray-build`. The scratch originals stay in place. The run copies are APFS clones of the staged install and use little real space.

| Script | Use |
|---|---|
| `cycle.sh "sources"` | Compile the shader and the given sources, relink, refresh `run-off` (switches off) and `run-on` (switches on). Run from the batch folder |
| `rebuild.py`, `trial-build.py` | Compile with switches off, and the same files with them on |
| `together-*.py`, `make-run.py` | First full compile and links, and the run copies |
| `pair.sh N scene` | Vectorized CPU against native Metal at pixel_samples N. Lives in `cmp` with the scenes |
| `scal.sh`, `base.sh` | Scalar CPU against Metal, and vectorized against scalar |
| `deep.sh`, `deepcpu.sh`, `deepall.py` | Deep images. Use scalar as reference |
| `avg.py scene` | Channel means. Check these for black images, a black pair always matches |
| `vf.sh` | Interleaved Veiled Face timing against Batch 52 |

Start every compile and render through the gate:

```bash
python3 ../../tools/one_at_a_time.py heavy bash cycle.sh "lib/rendering/rndr/native/NativeScene.cc"
```
