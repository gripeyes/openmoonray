# Batch 31, CPU speed. Unfinished

Written by Claude. Codex stopped on 2026-12-27 at 15:16, when its safety filter mistook a crash fix for security work. There is no report by Codex.

- **Scalar against vector:** the earlier 10 to 20 percent vector penalty was not reproduced. Median CPU times were within 1 percent on the three kit scenes. Scalar led on the layered scene, vector on the textured one. Auto stays unchanged. Measured in a running renderer, see `kit.tsv`, `matched.tsv`, `modes.tsv`.
- **Eight lane NEON:** faster on single lobes (`kernels.tsv`), but the renderer's four lane data layout rules out a mere compiler flag. Not pursued.
- **Merged, not built:** shared RGB samples for coated layers, adaptive sampling comment, adaptive help in Solaris, negative frame fix (37a1b83).
- **Installed build:** vector random walk SSS renders nearly black. Fixed in this checkout.
- **Not done:** Solaris edit latency (`lifecycle.md` lists where to measure), random walk termination, memory and thread study.
