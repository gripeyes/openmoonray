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

## Scene

The scratch Veiled Face Controls scene starts with DwaBase assigned. The MoonRay Controls null switches back to the original sculpture material and operates the optional test light, texture gains and relief checks. The cloth retains its original material. The disconnected RenderMan controls are labelled. The installed Houdini definitions warned about newer `_ui_*` folder-state parameters on load. The scene and source changes are preserved for the final compatibility check.

[SideFX delegate retirement setting](https://www.sidefx.com/docs/hdk/_h_d_k__u_s_d_hydra.html)
