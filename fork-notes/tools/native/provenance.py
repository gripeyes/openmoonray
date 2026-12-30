"""Run MoonRay CLI fixtures and verify the files left by a successful run.

Set NATIVE_INPUTS to a newline-separated list of additional scene dependencies.
RDLA file literals for common assets are discovered automatically. Declare assets
in binary scenes, computed paths and other indirect inputs through NATIVE_INPUTS.
"""

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import tempfile


SCHEMA = 1
THREADS = 4
NATIVE_FALLBACK = re.compile(
    r"(?:Native Metal (?:cannot draw|stopped|fall(?:s|ing)? back)|"
    r"GPU Accelerator not initialized, falling back to CPU).*", re.IGNORECASE
)
NATIVE_FINISH = re.compile(r"\bNative Metal finished in \S+ s\b")
TOTAL_TIME = re.compile(r"\bTotal time\s*=\s*(\d+):([0-5]\d):([0-5]\d(?:\.\d+)?)\s*$", re.MULTILINE)
INPUT_FILE = re.compile(r'''["']([^"'\n]+\.(?:rdla|rdlb|exr|tx|tif|tiff|png|jpg|jpeg|ppm|vdb|ies|abc|obj|osl|oso))["']''', re.IGNORECASE)
CONTROLLED_FLAGS = {"-in", "-out", "-exec_mode", "-threads", "-info"}
RUNTIME_ENV = ("DYLD_", "MOONRAY_", "RDL2_", "REZ_MOONRAY_ROOT", "OIIO_", "OCIO")
MODE_LOG = {
    "scalar": "Executing a scalar render since execution mode was set to scalar.",
    "vectorized": "Executing a vectorized render since execution mode was set to vector.",
    "xpu": "Executing an xpu render since execution mode was set to xpu.",
    "auto": "render since execution mode was set to auto.",
}


def product(stem, suffix):
    return Path(f"{stem}{suffix}")


def digest(path):
    result = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(chunk)
    return result.hexdigest()


def file_record(path):
    if not path.is_file() or path.stat().st_size == 0:
        raise ValueError(f"missing or empty file {path}")
    return {"path": str(path.resolve()), "sha256": digest(path)}


def scene_inputs(scene):
    pending = [Path(value).expanduser().resolve() for value in os.environ.get("NATIVE_INPUTS", "").splitlines() if value]
    pending.append(scene)
    visited = set()
    while pending:
        path = pending.pop()
        if path in visited:
            continue
        visited.add(path)
        if path.suffix.lower() != ".rdla":
            continue
        # RenderOutput file_name literals are destinations. Treating them as
        # assets would invalidate every successful multi-output render.
        source = re.sub(r"""\[\s*["']file_name["']\s*\]\s*=\s*["'][^"'\n]*["']""", "", path.read_text())
        for name in INPUT_FILE.findall(source):
            name = Path(name.replace("<UDIM>", "[0-9][0-9][0-9][0-9]"))
            for root in {Path.cwd(), path.parent}:
                pattern = root / name
                pending.extend(match.resolve() for match in pattern.parent.glob(pattern.name) if match.is_file())
    return [file_record(path) for path in sorted(visited - {scene})]


def runtime_record(executable, arguments):
    root = executable.parent.parent
    folders = {root / "lib", root / "rdl2dso", root / "shaders"}
    folders.update((root / "lib").glob("oidn-*/lib"))
    search_paths = [os.environ.get(var, "") for var in ("RDL2_DSO_PATH", "DYLD_LIBRARY_PATH", "DYLD_FALLBACK_LIBRARY_PATH")]
    search_paths.extend(value for flag, value in zip(arguments, arguments[1:]) if flag == "-dso_path")
    for search_path in search_paths:
        folders.update(Path(path).resolve() for path in search_path.split(os.pathsep) if path)
    # Detect ordinary staged rebuilds without reading all DSOs on every benchmark.
    inventory = []
    for folder in sorted(folders):
        if not folder.is_dir():
            continue
        for path in sorted(folder.iterdir()):
            if path.is_file():
                stat = path.stat()
                inventory.append((str(path), stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns))
    return {
        "executable": file_record(executable),
        "library_inventory": hashlib.sha256(json.dumps(inventory).encode()).hexdigest(),
        "environment": {key: value for key, value in os.environ.items() if key.startswith(RUNTIME_ENV)},
    }


def request(scene, mode, executable, arguments):
    if CONTROLLED_FLAGS.intersection(arguments):
        raise ValueError("extra arguments may not override the input, output, execution mode, threads or logging")
    scene = scene.resolve()
    return {
        "scene": file_record(scene),
        "scene_inputs": scene_inputs(scene),
        "working_directory": str(Path.cwd()),
        "mode": "vectorized" if mode == "vector" else mode,
        "threads": THREADS,
        "arguments": arguments,
        "runtime": runtime_record(executable.resolve(), arguments),
    }


def log_elapsed(log, mode, image):
    contents = log.read_text(errors="replace")
    fallback = NATIVE_FALLBACK.search(contents)
    if fallback:
        raise ValueError(f"renderer fell back ({fallback[0]})")
    native = bool(NATIVE_FINISH.search(contents))
    if (mode == "metal" and not native) or (mode != "metal" and (native or MODE_LOG.get(mode, "\0") not in contents)):
        raise ValueError(f"render log does not confirm the requested {mode} mode")
    if re.search(r"Failed to write (?:out|output images)\b", contents, re.IGNORECASE):
        raise ValueError("renderer reported an image write failure")
    if f"Wrote {image.resolve()}" not in contents.splitlines():
        raise ValueError(f"render log does not confirm writing {image}")
    times = TOTAL_TIME.findall(contents)
    if len(times) != 1:
        raise ValueError("expected one renderer Total time")
    hours, minutes, seconds = map(float, times[0])
    elapsed = hours * 3600 + minutes * 60 + seconds
    if not math.isfinite(elapsed) or elapsed <= 0:
        raise ValueError("renderer Total time must be positive and finite")
    return elapsed


def verify(stem, expected=None):
    manifest = product(stem, ".provenance.json")
    try:
        record = json.loads(manifest.read_text())
        if record["schema"] != SCHEMA:
            raise ValueError("unsupported provenance version")
        if expected is not None and record["request"] != expected:
            raise ValueError("scene, mode, arguments or runtime changed")
        image = product(stem, ".exr")
        log = product(stem, ".log")
        if record["image"] != file_record(image) or record["log"] != file_record(log):
            raise ValueError("image or log changed since the render completed")
        elapsed = log_elapsed(log, record["request"]["mode"], image)
    except (OSError, KeyError, TypeError, ValueError) as error:
        raise ValueError(f"{stem}: unverified render: {error}") from error
    return record["request"], elapsed


def render(stem, scene, mode, executable, arguments, timeout, usage):
    existing = (".provenance.json", ".exr", ".log", ".use")
    for suffix in existing:
        product(stem, suffix).unlink(missing_ok=True)
    expected = request(scene, mode, executable, arguments)
    image = product(stem, ".exr")
    log = product(stem, ".log")
    command = [str(executable.resolve()), "-info", "-in", str(scene), "-out", str(image.resolve()),
               "-threads", str(THREADS), "-exec_mode", mode, *arguments]
    if usage:
        command = ["/usr/bin/time", "-l", "-o", str(product(stem, ".use")), *command]
    try:
        with log.open("wb") as stream, subprocess.Popen(
            command, stdout=stream, stderr=subprocess.STDOUT, start_new_session=True
        ) as process:
            try:
                status = process.wait(timeout=timeout)
            except (subprocess.TimeoutExpired, KeyboardInterrupt):
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                raise
        if status != 0:
            raise ValueError(f"renderer exited with status {status}")
        log_elapsed(log, expected["mode"], image)
        if request(scene, mode, executable, arguments) != expected:
            raise ValueError("scene or runtime changed during render")
        record = {"schema": SCHEMA, "request": expected, "image": file_record(image), "log": file_record(log)}
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", dir=stem.parent, delete=False) as stream:
                temporary = Path(stream.name)
                json.dump(record, stream, indent=2)
            temporary.replace(product(stem, ".provenance.json"))
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
    except (OSError, ValueError, subprocess.TimeoutExpired, KeyboardInterrupt):
        image.unlink(missing_ok=True)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="action", required=True)
    check = subparsers.add_parser("check", help="verify cached render inputs and outputs")
    run = subparsers.add_parser("run", help="run a render and record its inputs and outputs")
    run.add_argument("--timeout", type=int, required=True)
    run.add_argument("--usage", action="store_true", help="collect macOS /usr/bin/time -l resource usage")
    for subparser in (check, run):
        subparser.add_argument("stem", type=Path)
        subparser.add_argument("scene", type=Path)
        subparser.add_argument("mode", choices=("scalar", "vector", "vectorized", "xpu", "metal", "auto"))
        subparser.add_argument("executable", type=Path)
        subparser.add_argument("arguments", nargs=argparse.REMAINDER)
    options = parser.parse_args()
    inputs = (options.scene, options.mode, options.executable, options.arguments)
    try:
        if options.action == "check":
            verify(options.stem, request(*inputs))
        else:
            if options.timeout <= 0:
                raise ValueError("timeout must be positive")
            render(options.stem, *inputs, options.timeout, options.usage)
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        print(f"{options.action}: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
