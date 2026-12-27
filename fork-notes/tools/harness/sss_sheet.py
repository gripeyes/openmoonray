"""Build the finite-geometry SSS contact sheet from the six harness renders."""

from pathlib import Path
import subprocess
import sys


def main():
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    source = Path(sys.argv[2]) if len(sys.argv) > 2 else Path.cwd()
    rows = (
        ("Marble bust", "Broad key light", ".67,.77,.87", "marble"),
        ("Wax wedge", "Warm backlight", ".98,.64,.34", "wax"),
        ("Skin ear", "Key and rim lights", ".87,.52,.45", "skin"),
    )
    columns = ((204, "1 m per scene unit", "m"), (486, "0.01 m per scene unit", "cm"))
    files = [source / f"sss-{slug}-{scale}.ppm"
             for _, _, _, slug in rows for _, _, scale in columns]
    missing = [str(file) for file in files if not file.is_file()]
    if missing:
        raise SystemExit("Missing preview inputs\n" + "\n".join(missing))

    width, height = 778, 738
    tile_width, tile_height = 264, 184
    font_dir = Path("/System/Library/Fonts/Supplemental")
    paper = ".077,.085,.097"
    ink = ".93,.95,.97"
    muted = ".66,.73,.79"
    rule = ".23,.28,.33"
    command = ["/opt/homebrew/bin/oiiotool", "--threads", "1",
               "--create", f"{width}x{height}", "3"]

    def fill(x, y, w, h, color):
        command.extend((f"--fill:color={color}", f"{w}x{h}+{x}+{y}"))

    def label(x, y, size, content, color=ink, bold=False):
        font = font_dir / ("Arial Bold.ttf" if bold else "Arial.ttf")
        command.extend((f"--text:x={x}:y={y}:size={size}:color={color}:font={font}", content))

    fill(0, 0, width, height, paper)
    label(27, 47, 28, "Subsurface scattering across scene scales", bold=True)
    label(28, 73, 14, "Finite-geometry random walks with fixed physical dimensions and seed", muted)
    for x, name, _ in columns:
        label(x, 108, 16, name, bold=True)

    for row, (name, note, swatch, slug) in enumerate(rows):
        y = 124 + row * 197
        fill(28, y, 28, 3, swatch)
        label(27, y + 32, 18, name, bold=True)
        label(28, y + 54, 13, note, muted)
        for x, _, scale in columns:
            fill(x - 1, y - 1, tile_width + 2, tile_height + 2, rule)
            command.extend((str(source / f"sss-{slug}-{scale}.ppm"), "--swap", "--paste", f"+{x}+{y}"))

    destination = output / "sss-preview.png"
    output.mkdir(parents=True, exist_ok=True)
    command.extend(("--attrib", "oiio:ColorSpace", "sRGB", "-d", "uint8", "-o", str(destination)))
    subprocess.run(command, check=True)
    print(destination)


if __name__ == "__main__":
    main()
