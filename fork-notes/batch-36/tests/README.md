# Local Arras viewport regression

The command-line test links the production hdMoonRay ArrasRenderer, loads the small Build 01 RDL fixture and starts a real local execComp. Houdini does not run. The same renderer methods that submit edits and deliver viewport pixels are called directly.

Build with the objects from the exact tested hdMoonRay revision. The script reuses the configured build's read-only flags and unchanged objects and links its outputs to scratch. Run with only the required scratch scene and worker libraries in the process-local overlay.

```sh
python3 build-local-arras.py "$objects_for_tested_revision" "$scratch"
bash run-local-arras.sh "$scratch/LocalArrasViewport" "$scratch_runtime_libraries" smoke
```

The `burst`, `continuous`, `lifecycle`, `recovery` and `hang` scenarios add 200 edits, ten seconds of continuous edits, pause and restart, ten worker exits and an unresponsive worker respectively. The recovery scenarios only signal the test client's own execComp. Check the completed beauty against the expected final light state and ensure retired worker PIDs are reaped. The default `smoke` check leaves the production install and Houdini untouched.
