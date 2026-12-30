#!/usr/bin/env python3
"""Summarize visible trials without emitting paths, identifiers or raw logs."""
import csv
import re
import sys
from pathlib import Path

CHECKS = frozenset("""
material_edit material_reset undo redo undo-redo pause_hold pause_scene_reset resume_catches_up delegate_switch_away delegate_switch_back arras_worker_shutdown timeout driver camera_focal_length camera_focal_length_reset
texture_path texture_path_reset displacement displacement_reset geometry_create
geometry_edit geometry_delete light_filter_create light_filter_edit light_filter_delete
sculpt_remove sculpt_restore viewport_frame_all viewport_camera_restore
""".split())


def read(path):
    try:
        return path.read_text(errors="replace")
    except OSError:
        return ""


def number(value):
    return value if re.fullmatch(r"\d+(?:\.\d+)?", value) else "NA"


def summarize(directory):
    rows = list(csv.reader(read(directory / "result.tsv").splitlines(), delimiter="\t"))
    events = [r for r in rows if len(r) >= 3 and re.fullmatch(r"\d+(?:\.\d+)?", r[0])]
    def detail(check, status=None):
        return next((r[3] if len(r) > 3 else "" for r in reversed(events)
                     if r[2] == check and (status is None or r[1] == status)), "")
    def field(s, pattern):
        m = re.search(pattern, s)
        return number(m.group(1)) if m else "NA"
    log = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", read(directory / "console.log"))
    staged = detail("staged-delegate", "PASS")
    if "Moonray (Direct)" in staged:
        delegate = "Moonray (Direct)"
    elif re.search(r"\bMoonray\b", staged):
        delegate = "Moonray"
    else:
        delegate = "NA"
    baseline = detail("visible-baseline")
    worker = re.search(r"workers=\[([^\]]*)\]", baseline)
    if worker:
        worker_status = "present" if re.search(r"\d", worker.group(1)) else "none"
    else:
        worker_status = "NA"
    if detail("arras-worker", "PASS"):
        worker_status = "present"
    success = sorted({r[2] for r in events if r[1] == "PASS" and r[2] in CHECKS})
    blocked = sorted({r[2] for r in events if r[1] == "BLOCKED" and r[2] in CHECKS})
    failed = sorted({r[2] if r[2] in CHECKS else "other" for r in events if r[1] in ("FAIL", "ERROR")})
    gaps = re.findall(r"ui_gap=(\d+(?:\.\d+)?)s", "\n".join("\t".join(r[3:]) for r in events))
    exit_text = read(directory / "exit.txt").strip()
    exit_match = re.match(r"EXIT\s+(-?\d+)", exit_text)
    post = re.search(r"POSTFLIGHT\s+(-?\d+)", exit_text)
    return [
        events[-1][0] if events else "NA",
        exit_match.group(1) if exit_match else "NA",
        post.group(1) if post else "NA",
        str(len(re.findall(r"Native Metal pass complete:", log))),
        str(len(re.findall(r"Native Metal finished in", log))),
        str(len(re.findall(r"Native Metal (?:cannot draw|stopped)", log))),
        delegate, worker_status,
        next((r[1] for r in reversed(events) if r[2] == "pause_hold"
              and r[1] in ("PASS", "BLOCKED", "FAIL", "ERROR")), "NA"),
        ",".join(success) or "none", ",".join(blocked) or "none",
        ",".join(failed) or "none",
        "seen" if "Rendering with native Metal," in log or "Native Metal pass complete:" in log else "not seen",
        field(baseline, r"change=(\d+(?:\.\d+)?)"),
        field(baseline, r"first=(\d+(?:\.\d+)?)s"),
        str(max(map(float, gaps))) if gaps else "NA",
        field(detail("delegate_switch_away"), r"call=(\d+(?:\.\d+)?)s"),
        next((r[1] for r in reversed(events) if r[2] == "delegate_switch_back"
              and r[1] in ("PASS", "BLOCKED", "FAIL", "ERROR")), "NA"),
    ]


def main():
    if len(sys.argv) < 2:
        print("Usage: ui_table.py SESSION_DIR ...", file=sys.stderr)
        return 2
    writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    writer.writerow("trial requested elapsed_s exit_code postflight native_pass native_finished fallback delegate worker pause edit_pass blocked fail activation baseline_change baseline_first_s max_ui_gap_s away_call_s back".split())
    for trial, directory in enumerate(map(Path, sys.argv[1:]), 1):
        spec = directory.name.split(".")[0]
        if not re.fullmatch(r"(direct|arras)-(scalar|vectorized|xpu|metal)", spec):
            spec = "unknown"
        writer.writerow([trial, spec, *summarize(directory)])
    return 0


if __name__ == "__main__":
    sys.exit(main())
