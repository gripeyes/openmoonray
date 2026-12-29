"""Estimate speed at equal green-channel noise from verified MoonRay CLI renders."""

import argparse
import array
import math
from pathlib import Path
import subprocess
import sys
import tempfile

from provenance import product, verify


SAMPLE_CONTROLS = {
    "sampling_mode", "pixel_samples", "min_adaptive_samples", "max_adaptive_samples", "target_adaptive_error",
}


def load_green(image):
    with tempfile.TemporaryDirectory() as directory:
        pfm = Path(directory) / "image.pfm"
        subprocess.run(["oiiotool", str(image), "--ch", "R,G,B", "-d", "float", "-o", str(pfm)], check=True)
        with pfm.open("rb") as stream:
            if stream.readline().strip() != b"PF":
                raise ValueError(f"{image}: expected an RGB PFM from oiiotool")
            width, height = map(int, stream.readline().split())
            scale = float(stream.readline())
            if width <= 0 or height <= 0 or not math.isfinite(scale) or scale == 0:
                raise ValueError(f"{image}: invalid PFM header")
            pixels = array.array("f")
            pixels.frombytes(stream.read())
    if len(pixels) != width * height * 3:
        raise ValueError(f"{image}: incomplete or oversized PFM pixel data")
    if (scale < 0) != (sys.byteorder == "little"):
        pixels.byteswap()
    green = pixels[1::3]
    if abs(scale) != 1:
        green = array.array("f", (value * abs(scale) for value in green))
    if not all(map(math.isfinite, green)):
        raise ValueError(f"{image}: green channel contains nonfinite pixels")
    return (width, height), green


def image_arguments(arguments):
    settings = []
    index = 0
    while index < len(arguments):
        if arguments[index] == "-scene_var" and index + 2 < len(arguments) and arguments[index + 1] in SAMPLE_CONTROLS:
            index += 3
        else:
            settings.append(arguments[index])
            index += 1
    return settings


def compare(reference, stems, allow_different_runtime=False):
    if reference.suffix != ".exr":
        raise ValueError("reference must be a verified .exr from picture.sh")
    ref_stem = reference.with_suffix("")
    ref_request, _ = verify(ref_stem)
    results = [(stem, *verify(stem)) for stem in stems]
    for stem, request, _ in results:
        fields = ("scene", "scene_inputs", "working_directory", "threads")
        if any(request[field] != ref_request[field] for field in fields):
            raise ValueError(f"{stem}: reference and render have different scene inputs, working directory or thread count")
        if image_arguments(request["arguments"]) != image_arguments(ref_request["arguments"]):
            raise ValueError(f"{stem}: reference and render have different arguments beyond sampling controls")
        if not allow_different_runtime and request["runtime"] != ref_request["runtime"]:
            raise ValueError(f"{stem}: reference and render have different MoonRay runtimes")
        if product(stem, ".exr").resolve() == reference.resolve():
            raise ValueError(f"{stem}: cannot compare the reference against itself")

    resolution, target = load_green(reference)
    floor = 0.05 * (math.fsum(target) / len(target))
    if floor <= 0:
        raise ValueError("reference green channel must have a positive mean")
    results_with_error = []
    for stem, _, elapsed in results:
        size, green = load_green(product(stem, ".exr"))
        if size != resolution:
            raise ValueError(f"{stem}: image dimensions {size} differ from the reference {resolution}")
        error = math.fsum(((sample - ref) / (ref + floor)) ** 2 for sample, ref in zip(green, target) if ref + floor > 0)
        error /= len(target)
        if not math.isfinite(error) or error <= 0:
            raise ValueError(f"{stem}: finite, nonzero image error required to estimate equal-quality speed")
        results_with_error.append((stem, elapsed, error))
    _, baseline_time, baseline_error = results_with_error[0]
    for stem, elapsed, error in results_with_error:
        speed = (baseline_time * baseline_error) / (elapsed * error)
        print(f"{str(stem):20s} noise {100 * math.sqrt(error):6.2f}%  total time {elapsed:6.2f} s  "
              f"speed at equal quality {speed:.2f}x")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--allow-different-runtime", action="store_true", help="compare intentional MoonRay build variants")
    parser.add_argument("reference", type=Path)
    parser.add_argument("stems", nargs="+", type=Path, help="render stems, baseline first")
    options = parser.parse_args()
    try:
        compare(options.reference, options.stems, options.allow_different_runtime)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"equal_quality: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
