# Veiled Face 01 — Arras transport

Claude reported six blank renders in eight attempts with the new build and zero in three with the installed build. The new-build log was `RDL message send failed: Not enough data written to fill frame`.

The transport regression used a 2 MiB scene payload and interrupted the outgoing frame after its header. A second sender placed a small credit message on the same connection. The old Arras endpoint reproduced the same framing error. The patched endpoint delivered both messages byte-for-byte; shutting down a blocked connection released its reader, active writer and queued writer in the separate shutdown case. Run `testPeerMessageEndpoint` from the Arras test build to reproduce the check.

The shared buffered writer and framing counters were reachable simultaneously through synchronous scene updates and acknowledgements. Texture invalidation and the optional receiver console were additional synchronous senders. A lock now covers each complete outgoing envelope and leaves input and socket shutdown independent. Solaris also uses the SDK's single outgoing worker for scene data, credit acknowledgements, texture invalidation and the optional console. It releases receiver state before queueing each credit. This lets the receive thread keep reading while the socket sends a large scene. Asynchronous transmission failures go to the renderer's existing connection-error callback.

Source topics are `7c4ed18` (Arras framing and regression) and `3405880` (Solaris outgoing queue), pinned in `3f37aa1`.

## Real scene acceptance

[64-pixel crop](veiled-01-crop.png) · [40-run results](veiled-01-renders.tsv)

The targeted Arras and Houdini delegate build passed the transport test, then staged only its affected libraries and executables. Shader metadata stayed as it was. Each acceptance run started fresh in Houdini 22 husk at frame 32, using the same 26 MB copied USD, the added camera and 64 × 64 output. The scene retains 168,092 points across its sculpture and cloth. Each run exercised the full first scene upload.

- Vectorized — 20/20 completed with finite nonblank RGB and no framing error. Median active process time 4.740 s.
- XPU — 20/20 completed with finite nonblank RGB and no framing error. Median 4.705 s. The Apple M2 handled 97.21–99.80% of bundled intersections and 99.54–99.77% of bundled shadows.
- The crop is dark, and alpha is zero independently of transport. That remains an image and AOV issue. The acceptance criterion used RGB and confirmed frame completion. Two initial harness launches failed before rendering because of a scratch Python filename collision and an invalid resolution argument. Both were corrected before the 40 counted runs.

The original Houdini scene and textures were read only. The copy used the existing .tx files, kept both material bindings and bypassed texture rebuilding. Disk stayed above 19 GiB during acceptance.
