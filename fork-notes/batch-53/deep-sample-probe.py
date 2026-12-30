"""Inspect Z, ZBack and alpha at the three interior probes of the deep fixture."""
import argparse
import math

import OpenImageIO as oiio


def load(path):
    reader = oiio.ImageInput.open(path)
    if reader is None:
        raise ValueError(f"{path}: {oiio.geterror()}")
    try:
        spec = reader.spec()
        if not spec.deep:
            raise ValueError(f"{path}: expected a deep image")
        channels = {name.lower(): i for i, name in enumerate(spec.channelnames)}
        layout = [channels[key] for key in ("z", "zback", "a")]
        data = reader.read_native_deep_image(0, 0)
        if data is None:
            raise ValueError(f"{path}: {reader.geterror()}")
        probes = {}
        for label, x, y in (("foreground", 32, 36), ("medium", 48, 36), ("back", 65, 36)):
            if not (spec.x <= x < spec.x + spec.width and spec.y <= y < spec.y + spec.height):
                raise ValueError(f"{path}: probe ({x},{y}) is outside the data window")
            pixel = (y - spec.y) * spec.width + x - spec.x
            rows = [tuple(data.deep_value(pixel, c, s) for c in layout)
                    for s in range(data.samples(pixel))]
            if not rows:
                raise ValueError(f"{path}: {label} has no samples")
            for z, back, alpha in rows:
                if not all(map(math.isfinite, (z, back, alpha))) or back < z or not 0 <= alpha <= 1:
                    raise ValueError(f"{path}: invalid deep sample {z}, {back}, {alpha}")
            probes[label] = sorted(rows)
        return probes
    finally:
        reader.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cpu")
    parser.add_argument("metal")
    args = parser.parse_args()
    cpu, metal = load(args.cpu), load(args.metal)
    for label in cpu:
        a, b = cpu[label], metal[label]
        print(f"{label}: CPU {len(a)} samples, Metal {len(b)}")
        for mode, rows in (("CPU", a), ("Metal", b)):
            # Full sample tuples distinguish surface hits from volume intervals.
            print(f"  {mode} (Z, ZBack, A): " + " ".join(
                f"({z:.7g}, {back:.7g}, {alpha:.7g})" for z, back, alpha in rows))


if __name__ == "__main__":
    main()
