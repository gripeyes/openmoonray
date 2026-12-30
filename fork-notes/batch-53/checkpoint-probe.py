"""Check the capped checkpoint and the final resumed/uninterrupted pair for one backend."""
import argparse
import math

import OpenImageIO as oiio


def load(path):
    image = oiio.ImageBuf(path)
    if not image.read(0, 0, True):
        raise ValueError(f"{path}: {image.geterror()}")
    if image.spec().deep:
        raise ValueError(f"{path}: expected flat render outputs")
    return image


def window(spec):
    return spec.x, spec.y, spec.width, spec.height


def compare(checkpoint, resumed, control, native, capped_samples, target_samples, tolerance):
    partial, result, baseline = map(load, (checkpoint, resumed, control))
    early, final, ref = (image.spec() for image in (partial, result, baseline))
    if window(early) != window(ref) or window(final) != window(ref):
        raise ValueError("the three EXR data windows differ")
    marker = early.get_int_attribute("moonrayNativeSamplingVersion", 0)
    if marker != int(native):
        raise ValueError(f"checkpoint sampler version {marker}, expected {int(native)}")
    if early.get_int_attribute("progressCheckpointTileSamples", -1) <= 0:
        raise ValueError("checkpoint has no positive tile sample count")
    names = list(ref.channelnames)
    if set(names) != set(final.channelnames) or "weight" not in early.channelnames or "weight" not in names:
        raise ValueError("missing weight or inconsistent final channel names")
    expected = {"alpha", "alphaAux", "weight"}
    expected.update(f"{name}.{channel}" for name in ("beauty", "beautyAux") for channel in "RGB")
    if not expected.issubset(names) or not expected.issubset(early.channelnames):
        raise ValueError("expected beauty, alpha, weight and both auxiliary outputs")
    order = [list(final.channelnames).index(name) for name in names]
    early_weight = list(early.channelnames).index("weight")
    final_weight = names.index("weight")
    worst = [0.] * len(names)
    for y in range(ref.y, ref.y + ref.height):
        for x in range(ref.x, ref.x + ref.width):
            wp = partial.getpixel(x, y)[early_weight]
            a, b = result.getpixel(x, y), baseline.getpixel(x, y)
            if (wp, a[order[final_weight]], b[final_weight]) != (capped_samples, target_samples, target_samples):
                raise ValueError(f"unexpected sample weights at ({x},{y}): {wp}, {a[order[final_weight]]}, {b[final_weight]}")
            for i, j in enumerate(order):
                error = abs(a[j] - b[i])
                if not math.isfinite(error):
                    raise ValueError(f"nonfinite difference in {names[i]} at ({x},{y})")
                worst[i] = max(worst[i], error)
    for name, error in zip(names, worst):
        print(f"{name}\t{error:.8g}")
    return max(worst) <= tolerance


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkpoint")
    parser.add_argument("resumed")
    parser.add_argument("control")
    parser.add_argument("--backend", choices=("native", "cpu"), required=True)
    parser.add_argument("--capped-samples", type=int, default=4)
    parser.add_argument("--target-samples", type=int, default=64)
    parser.add_argument("--absolute-tolerance", type=float, required=True)
    args = parser.parse_args()
    passed = compare(args.checkpoint, args.resumed, args.control, args.backend == "native",
                     args.capped_samples, args.target_samples, args.absolute_tolerance)
    raise SystemExit(0 if passed else 1)
