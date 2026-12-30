"""Compare the center of the Batch 53 multi-presence Cryptomatte fixture."""
import argparse
import math
from pathlib import Path
import re
import subprocess
import tempfile


def fragments(source):
    with tempfile.TemporaryDirectory() as work:
        pixel = Path(work) / "center.exr"
        subprocess.run(["oiiotool", source, "--crop", "1x1+48+32", "-o", pixel], check=True)
        dump = subprocess.check_output(
            ["oiiotool", "--info", "-v", "--dumpdata", pixel], text=True)
    channels = re.search(r"channel list: (.+)", dump).group(1).split(", ")
    values = re.search(r"Pixel \(48, 32\): (.+)", dump).group(1).split()
    sample = dict(zip(channels, map(float, values), strict=True))
    records = []
    for index in range(6):
        layer = f"Cryptomatte{index // 2:02d}"
        id_channel, coverage_channel = "BA" if index % 2 else "RG"
        coverage = sample[f"{layer}.{coverage_channel}"]
        if not math.isfinite(coverage) or coverage < 0:
            raise ValueError(f"{source}: invalid coverage {coverage}")
        if coverage == 0:
            continue
        vectors = [tuple(sample[f"Crypto{field}{index:02d}.{axis}"] for axis in "RGB")
                   for field in ("P", "N")]
        record = (sample[f"{layer}.{id_channel}"], coverage, *vectors)
        if not all(math.isfinite(x) for v in vectors for x in v):
            raise ValueError(f"{source}: nonfinite position or normal at fragment {index}")
        records.append(record)
    # Match shared IDs by depth, independent of coverage rank in the EXR.
    return sorted(records, key=lambda r: (r[0], r[2][2]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cpu", type=Path)
    parser.add_argument("metal", type=Path)
    args = parser.parse_args()
    cpu, metal = fragments(args.cpu), fragments(args.metal)
    for name, records in (("CPU", cpu), ("Metal", metal)):
        ids = [row[0] for row in records]
        if ids != [1.25, 1.25, 2.5, 5.0]:
            raise SystemExit(f"{name} center has IDs {ids}; expected two depths for ID 1.25")
    print("id\tcpu_coverage\tmetal_coverage\tposition_distance\tnormal_distance")
    for reference, candidate in zip(cpu, metal):
        print(f"{reference[0]}\t{reference[1]:.6g}\t{candidate[1]:.6g}\t"
              f"{math.dist(reference[2], candidate[2]):.6g}\t"
              f"{math.dist(reference[3], candidate[3]):.6g}")


if __name__ == "__main__":
    main()
