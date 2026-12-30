#!/usr/bin/env python3
"""One gate for everybody who compiles, so that many helpers cannot overload the 16 GB Mac.
  one_at_a_time.py small CMD...   a single-file or shader compile, at most two at once
  one_at_a_time.py heavy CMD...   a build, link or render, alone: waits for both small places, and new small jobs wait for it
While SpektraSynthetic runs, a heavy job does not start and a small one lets it go first for up to five minutes.
Waits for its turn and for 25% free memory, up to MOONRAY_GATE_WAIT seconds (default 1800).
Returns the exit code of CMD, 97 if the turn never came. The locks end with the process, nothing is left to clean up."""
import fcntl, os, subprocess, sys, time

if len(sys.argv) < 3 or sys.argv[1] not in ("small", "heavy"):
    sys.exit(__doc__)
kind, cmd = sys.argv[1], sys.argv[2:]
gate = os.environ.get("MOONRAY_GATE_DIR", f"/tmp/moonray-gate-{os.getuid()}")
os.makedirs(gate, exist_ok=True)
end = time.time() + float(os.environ.get("MOONRAY_GATE_WAIT", 1800))
files = {n: open(os.path.join(gate, n), "a") for n in ("heavy", "small1", "small2")}

def take(name):
    try:
        fcntl.flock(files[name], fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except BlockingIOError:
        return False

def give(name):
    fcntl.flock(files[name], fcntl.LOCK_UN)

def memory():
    out = subprocess.run(["memory_pressure", "-Q"], capture_output=True, text=True).stdout
    try:
        return int(out.rsplit(":", 1)[1].strip().rstrip("%"))
    except (IndexError, ValueError):
        return 100

def spektra():
    return subprocess.run(["pgrep", "-f", "[S]pektraSynthetic.app/Contents/MacOS/Spektra"],
                          stdout=subprocess.DEVNULL).returncode == 0

polite = time.time() + float(os.environ.get("MOONRAY_GATE_POLITE", 300))
held = set()
while time.time() < end:
    if spektra() and (kind == "heavy" or time.time() < polite):
        for name in list(held):
            give(name)
            held.discard(name)
        time.sleep(2)
        continue
    if kind == "heavy":
        # Keep what is held already, so that small jobs cannot overtake for ever.
        for name in ("heavy", "small1", "small2"):
            if name not in held and (name == "heavy" or "heavy" in held) and take(name):
                held.add(name)
        ready = len(held) == 3
    else:
        ready = False
        if take("heavy"):                       # nobody heavy runs or waits
            for name in ("small1", "small2"):
                if take(name):
                    held.add(name)
                    ready = True
                    break
            give("heavy")
    if ready and memory() >= int(os.environ.get("MOONRAY_GATE_FREE", 25)):
        sys.exit(subprocess.run(cmd).returncode)
    if ready and kind == "small":
        for name in list(held):
            give(name)
            held.discard(name)
    time.sleep(0.5)
print("GATE: no turn within the limit", file=sys.stderr)
sys.exit(97)
