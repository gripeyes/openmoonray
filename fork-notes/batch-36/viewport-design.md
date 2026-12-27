# Houdini live viewport connection

Keep Houdini as the Hydra client and run MoonRay in a local Arras child process. The in-process debug delegate is a comparison for separating scene-authoring and shading failures from transport and process failures.

## Measure first

Use the active Solaris pane with the owner's packages and the same scene in vector and XPU. Timestamp the edit, Hydra sync, scene serialization, successful wire send, worker receive, render-prep completion, first snapshot, and first current beauty buffer handed to Houdini. Include the same session and update number on each trace event. Record snapshot receipt separately from the copy into Houdini. Use one monotonic clock per machine and keep trace output off during ordinary use.

## Update and display

The delegate owns the authoritative scene on Houdini's update thread. Each finished edit batch advances the desired revision. Keep one scene update in flight until it reaches its first rough picture and one pending indication of a newer desired state. The pending indication covers all edits since the in-flight revision, including assignments, deletions and restored defaults. Form its delta only when the previous update has been accepted. Send a full authoritative scene on reconnect. Credits and control messages remain a separate kind of work in the same serialized transport.

A frame carries a session identifier and scene revision through the worker, decoder and viewport buffer. Show every image from the active session that advances the displayed revision, even if a newer edit is already waiting. Same-revision snapshots refine that image. Keep the last picture through an edit or reconnect. Reject packets that would take the viewport backwards, and still return their credit. Preserve STARTED and FINISHED as distinct events, including renders which finish before the first snapshot.

## Lifecycle

The delegate update thread owns scene edits and image delivery. The local lifecycle worker owns SDK startup, sends, pause, restart and teardown. It publishes session state and failures for the delegate to observe. Teardown runs outside the scene and framebuffer locks. Resume schedules any pending edit. Restart and close retire the session, cancel pending transport work, and reap the child. Late callbacks from an old session cannot overwrite a new image.

A worker exit or watchdog timeout sets a readable viewport status. Reap the failed child, reconnect with bounded retry/backoff, and send the full current scene. Keep pause, clean close and manual restart distinct from failures. Set the watchdog from measured progress, with separate allowances for startup, render preparation and active rendering.

## Acceptance

Test update ordering, credits, coalescing, pause with a pending edit, restart, closure, malformed scene data and stale worker events independently. In the actual Houdini pane, exercise 200 seeded edits per mode and ten deliberate worker exits in total, inspecting current frames and child lifetimes. Include both panel directions in the scene compatibility check. Keep any host or plugin limitations visible in the report.
