# Solaris live viewport

[Connection design](viewport-design.md)

## Initial fixes

- `cf58d1b` checks positional RDL attribute lookups and reports unsafe records. The incident showed a Vec3f array lookup crash while decoding the backup scene. Five scratch BinaryReader tests passed, including schema mismatch and existing delta and binding coverage.
- `2fab9da` names the failed scene target and sync ID before the dispatcher ends that session. The affected source passed a targeted compiler check.
- `e49dd91` rejects stale local image payloads before they mutate the framebuffer. The policy test passed, and the isolated handler returned credit for all six inputs.
- `3a9d551` uses Houdini's delegate retirement setting on renderer changes. The test worker exited when the viewport switched away in the scratch build.
- `7b77162` keeps the first MCRT snapshot STARTED even when the frame already completed, so the receiver can reset before FINISHED. The extracted source regression reproduced the failure on the old branch and passed three sequences after the fix.

The command-line production-bridge smoke test also passed three ordered revisions with a real worker. The beauty mean went from 0.000013 to 0.004516 and back to 0.000009 after the final edit.

The debug renderer comparison did not close normally. The two scratch Houdini sessions and their workers were closed before continuing with command-line and source work.

## Connection changes

- **a.** `2f0fe06` checks the worker session and orders frame publication by revision while preserving the previous display. The standalone policy test passed after merge, including intermediate revisions and late packets.

- **b.** `9c98435` keeps one local viewport update in flight until a picture is copied. Changes to the authoritative scene accumulate for the next update. A small client running the real ArrasRenderer and execComp delivered the final edit after a 200-edit burst. In ten seconds it received 238 displayed pictures from 1,768 authored edits and reached the final state. The automatic slot test covers reservations, publication and reconnect. [Command-line harness](tests/LocalArrasViewport.cc)

The b baseline reproduced both lifecycle failures in the same command-line harness. A manual restart blocked the caller beyond 200 ms. Killing the worker left no replacement after 25 seconds without another scene edit. These cases are the regressions for c and d.

- **c.** `424ad8d` puts local SDK startup, sends, pause, restart and close on one background owner. The automatic lifecycle ordering test passed. The real worker test passed the 200 ms caller limit for restart, showed the edit made during pause after resume, and reaped both retired workers. Closing the test process produced the existing socket shutdown message and exited successfully.

- **d.** `ed79832` adds bounded restart and a progress watchdog. `4da5b4d` fixes a duplicate-symbol link error in the watchdog option. The first stall test replaced the process but found that the old update still held the only send slot. `73ad03c` releases that slot at session replacement. The deterministic lifecycle test passed, then the real worker passed ten forced exits without an edit to trigger recovery and one deliberate stall with an edit pending. All retired children were reaped. The recovered scene's beauty mean was 0.004512–0.004539, and the stalled edit finished at 0.0000131. The preceding recovery build also completed a 200-edit burst and 1,747 edits over ten seconds with 232 returned pictures and the final authored state.

## Follow-up by Claude

- `9d8a2af` (hdMoonray). The watchdog compares the worker's CPU time over five seconds before replacing it. A busy worker is kept for up to ten minutes without progress. An idle one is replaced after 60 seconds plus the check. After the retry limit, the next edit starts a new worker with a fresh budget. The lifecycle test passed under the thread sanitizer. The real-worker scenarios `hang`, `gaveup`, `recovery` and `lifecycle` passed. CPU time is only read on macOS. Elsewhere the plain 120 and 90 second limits remain.
- `ff386a2` (arras4_core). The new `gaveup` scenario showed two gaps of 20 seconds. The local session waited for a connection from a process that had already exited. It now checks for the exit every 100 ms. `testLocalSessions` covers this and passed.

## Scene

The scratch Veiled Face Controls scene starts with DwaBase assigned. The MoonRay Controls null switches back to the original sculpture material and operates the optional test light, texture gains and relief checks. The cloth retains its original material. The disconnected RenderMan controls are labelled. The installed Houdini definitions warned about newer `_ui_*` folder-state parameters on load. The scene and source changes are preserved for the final compatibility check.

## Handoff to Claude

The owner assigned the full build and the single scripted Houdini run to Claude. The current work uses targeted scratch relinks for command-line verification. The main build folder and working installation are untouched by this round.

Build the recorded `mac-houdini22` revisions and launch one Houdini 22 session from the command line with the matching material definitions. In the actual Solaris pane, verify vector and XPU, revision ordering and last-picture retention, renderer switching, pause and restart, and close with worker reaping. Record edit-to-first-picture timings and test recovery on a converged pane without adding an edit. Confirm the new delegate and worker are the binaries used and check `_ui_*` load warnings with the matching definitions. The old definitions do not recognize newer folder-state names. Relief, Layer Walk and weathering are outside this handoff.

For a reproducible short watchdog test, use `HDMOONRAY_LOCAL_WATCHDOG_SECONDS=5` with the command-line `hang` scenario. Leave it unset for normal use. The defaults are 120 seconds without prep progress or a first picture and 90 seconds without shading progress. The test only stops its own worker. Production recovery stops trying if the previous child cannot be confirmed reaped or the retry budget is exhausted. Long uninterrupted work on the Veiled Face scene still needs a real viewport check against these limits.

Helpers used for this batch were Luna low for test and build investigations, Sol medium for the source fixes, and Astra high for one independent source review before c and d. Weekly usage was 56% at batch start and 61% at handoff. Free disk was 16 GiB at handoff.

[SideFX delegate retirement setting](https://www.sidefx.com/docs/hdk/_h_d_k__u_s_d_hydra.html)
