# Veiled Face 01 — Arras transport

Claude reported six blank renders in eight attempts with the new build and zero in three with the installed build. The new-build log was `RDL message send failed: Not enough data written to fill frame`.

The transport regression used a 2 MiB scene payload and interrupted the outgoing frame after its header. A second sender placed a small credit message on the same connection. The old Arras endpoint reproduced the same framing error. The patched endpoint delivered both messages byte-for-byte; shutting down a blocked connection released its reader, active writer and queued writer in the separate shutdown case. Run `testPeerMessageEndpoint` from the Arras test build to reproduce the check.

The shared buffered writer and framing counters were reachable simultaneously through synchronous scene updates and acknowledgements. Texture invalidation and the optional receiver console were additional synchronous senders. A lock now covers each complete outgoing envelope and leaves input and socket shutdown independent. Solaris also uses the SDK's single outgoing worker for scene data, credit acknowledgements, texture invalidation and the optional console. It releases receiver state before queueing each credit. This lets the receive thread keep reading while the socket sends a large scene. Asynchronous transmission failures go to the renderer's existing connection-error callback.

Source topics are `7c4ed18` (Arras framing and regression) and `3405880` (Solaris outgoing queue), pinned in `3f37aa1`.

## Real scene acceptance

Targeted build and the 20 vector plus 20 GPU Veiled Face runs are pending.
