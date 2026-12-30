# Batch 53 native Metal parity

The analytic box failed the earlier six-sample absorption comparison at (48,36). The CPU vectorized pixel was white and the native Metal pixel was (0.742, 0.483, 0.255). Compare scalar, vectorized and the closed mesh control on 989fc3f before testing the candidate CPU boundary correction. See the [handover](../HANDOVER.md).

The [checklist](checklist.tsv) covers the renderer's native scene, filter and accelerator gates. The [results](results.tsv) preserve failures and historical picture evidence. The [qualification queue](to-test.tsv) lists feature commits awaiting picture qualification, test inputs, expected CPU behavior and prerequisites. Test prerequisites first, reading the queue from the bottom.

Phase 1 permits source checks, small compiles and numeric programs. CPU and native Metal pictures, combined-feature comparisons and performance measurements await the owner's testing signal. Each group uses the Batch 52 warm Veiled Face baseline of 29.72 s at 64 spp, with a 5% ceiling of 31.206 s.

Feature work stopped at the owner’s request. Seven topic cutoffs are combined on `batch-53-together` at `af29a06`. The PBR and executable links are pending. See the [integration handover](../HANDOVER.md).
