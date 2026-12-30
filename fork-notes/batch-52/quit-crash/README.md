# The Batch 52 Houdini crash (signal 11, exit 139)

Status on 30 December 2026: **open, parked by the owner. Not reproduced, not fixed.** There is a likely cause outside MoonRay, found by reading logs and Houdini's compiled code. Nothing here was measured in a running renderer. Keep Batch 46 installed.

## In short

- Houdini crashed while it was **quitting**, not while MoonRay was rendering.
- The likely cause is our own test script. It called `quit -f` from inside a Qt timer, and Houdini can then delete its Qt event handler while still using it.
- One of 14 such quits crashed. Why the other 13 survived is not explained.
- The present test driver already quits another way. Its four quits were clean, which is too few to prove anything.
- If this cause is right, normal quitting by hand is probably not affected, because it does not use that script. That is not tested.

## What happened

Visible trial 16, Direct Metal, staged MoonRay 4625c52, Houdini Indie 22.0.508. Times from the files of that run.

| Time | Event |
| --- | --- |
| 12:39:42.3 | Resume after pause: the picture did not change enough, check failed |
| about 12:39:45 | Three checks fail because the viewport is no longer exposed. Why it was hidden is unknown |
| 12:39:45.61 | Driver logs `FINISHED quit` and asks Houdini to quit |
| 12:39:45.80 | Last line of the Hydra log: MoonRay's render buffers are finalized, in the same order as in the clean exits compared |
| 12:39:47.86 | Last console output, with Houdini's segmentation fault message |

The earlier report only said that the stack ended in Qt during event dispatch. It did not notice that quit had been requested before.

[stack.txt](stack.txt) is the full crashing thread, the main one. It has no MoonRay frame. Houdini's own log in `/tmp/houdini_temp` is gone and macOS wrote no report, so the stack was recovered from the saved transcript of the session that ran the test. Registers and the other threads are lost.

## Reading the stack

Houdini's handler does not print the faulting instruction. The first frame after `_sigtramp` is the link register. [unwind-test.c](unwind-test.c) shows this with a small program.

- `processEvents_ + 88` is the return from `QCoreApplication::sendEvent`. Houdini sends an event to its own `ui_QtEventFilter`.
- `notifyInternal2 + 124` is the return address of the call to `QInternal::activateCallbacks`. The next memory it reads is the receiver of the event.
- A fault inside a called function that has its own stack frame prints the caller twice, as the windowless runs below show. Here it is printed once. The fault is therefore most likely in `notifyInternal2` itself, reading the receiver.
- No other library searched, PySide included, refers to `QInternal::registerCallback`, so a broken Qt callback is unlikely.

## Likely cause

Followed in the disassembly of Houdini 22.0.508:

1. A Qt timer fires inside `UI_QtGeneratorThread::processEvents_`.
2. `quit -f` calls `UI_Manager::terminate`, which calls `UI_Queue::haltGenerators`.
3. That calls `UI_QtEventGenerator::terminate`, which deletes the `UI_QtGeneratorThread`. Its destructor deletes the `ui_QtEventFilter` and clears the pointer.
4. Control returns to `processEvents_`, which reads the pointer from the deleted object and sends the event to it.

Step 4 is where the stack points. The step from `quit -f` to `terminate` was read from the branch for the option flag, not watched in a debugger.

## Ruled out, and not ruled out

| Question | Answer |
| --- | --- |
| Crash during a render, edit or renderer switch | Ruled out. Quit had been requested and the buffers were already finalized |
| MoonRay code on the crashing thread | None in the stack |
| hdMoonray or native Metal calling Qt | None found by a search of the plugin, native Metal and Metal ray tracing sources |
| Direct shutdown leaving threads behind | Nothing found by reading only. `RndrRenderer` waits for its denoiser and `DirectEngine::close` joins its thread |
| Buffer lifetime | Nothing found by reading `renderBuffer.cc` and `RndrRenderer.cc` only |
| MoonRay damaging memory earlier in the session | **Not ruled out** |
| The hidden viewport as a condition | Not enough alone: trial 5 also lost its viewport and quit cleanly. As part of the cause **not ruled out** |
| Why 13 other timer quits were clean | **Not explained.** By the reading above they should be at risk too |

## Attempts

See [trials.tsv](trials.tsv). Reproduction attempts that reached quit: **none**.

Two runs without a window and without MoonRay, using Qt's offscreen platform and no access to the window server, crashed after 6 to 7 seconds in `REmbsdCreateGLContext`. That is a different fault, at startup. Do not repeat this: the test needs a real window. A debugger was not used because developer mode is off on this Mac.

## Continue here

Every step opens a visible Houdini. The owner's yes is needed, the Mac cannot be used meanwhile, and SpektraSynthetic must be idle or the gate gives no turn. Start each run through `fork-notes/tools/one_at_a_time.py heavy`.

1. **Houdini alone.** `WORK=/path/to/scratch quit-test/run.sh timer`, about 14 times or until it crashes, then `posted`. The script was only checked for syntax in this form. A crash with the same stack proves that MoonRay is not needed for it.
2. **Staged Batch 52, Direct Metal**, with the present driver as in [TESTING](../../TESTING.md), section Batch 52. Set `HOUDINI_TEMP_DIR` to the run folder first, otherwise the crash log goes to `/tmp` and can be lost.
3. If step 1 stays clean, repeat trial 16 with the old driver, with the viewport hidden before it quits.

| Result | Meaning |
| --- | --- |
| `timer` crashes with the same stack without MoonRay | Cause confirmed. It is a test script fault, already avoided by the present driver. The hold for this crash can be lifted by the owner |
| `posted` or a normal quit crashes too | A Houdini fault at quit, or MoonRay if it happens only with it loaded. Keep the hold |
| Nothing crashes | Not reproduced. Record the number of runs |

If the true rate is 1 in 14, 14 runs show a crash with a chance of only 65%. About 41 clean runs are needed before the rate can be called lower with 95% confidence.

No MoonRay source was changed, so there is no fix branch. The driver change that avoids the likely cause was already part of 76c6e82.
