"""Assemble the paired PPM previews using the installed OpenImageIO CLI."""
from pathlib import Path
import subprocess
import sys

source = Path(__file__).resolve().parent
output = Path(sys.argv[1]) if len(sys.argv) > 1 else source
output.mkdir(parents=True, exist_ok=True)
font = "/System/Library/Fonts/Supplemental/Arial.ttf"
bold = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
ink = ".94,.92,.89"
muted = ".65,.66,.68"
background = ".083,.088,.096"
rule = ".21,.22,.24"
tile_width, tile_height = 356, 216


def fill(args, x, y, w, h, color):
    args.extend([f"--fill:color={color}", f"{w}x{h}+{x}+{y}"])


def label(args, x, y, size, words, color=ink, strong=False):
    face = bold if strong else font
    args.extend([f"--text:x={x}:y={y}:size={size}:color={color}:font={face}", words])


def sheet(filename, title, subtitle, columns, rows, endnote):
    width, height = 932, 166 + len(rows) * 234
    args = ["oiiotool", "--threads", "1", "--create", f"{width}x{height}", "3"]
    fill(args, 0, 0, width, height, background)
    label(args, 26, 47, 33, title, strong=True)
    label(args, 28, 73, 14, subtitle, muted)
    for x, name in zip((176, 550), columns):
        label(args, x, 111, 16, name, strong=True)
    for index, (name, note, swatch, files) in enumerate(rows):
        y = 124 + index * 234
        fill(args, 28, y, 35, 3, swatch)
        label(args, 28, y + 31, 18, name, strong=True)
        label(args, 29, y + 51, 13, note, muted)
        for x, file in zip((176, 550), files):
            fill(args, x - 1, y - 1, tile_width + 2, tile_height + 2, rule)
            args.extend([str(source / file), "--swap", "--paste", f"+{x}+{y}"])
    label(args, 28, height - 19, 13, endnote, muted)
    args.extend(["--attrib", "oiio:ColorSpace", "sRGB", "-d", "uint8",
                 "-o", str(output / filename)])
    subprocess.run(args, check=True)


if __name__ == "__main__":
    rows = [
        ("Chalk", "Diffuse 0.92", ".81,.77,.68", "chalk"),
        ("Terracotta", "Diffuse 0.86", ".73,.38,.28", "terracotta"),
        ("Velvet", "Sheen 0.85", ".43,.45,.65", "velvet"),
        ("Dusty dark", "Sheen 0.44", ".53,.37,.31", "dusty"),
    ]
    sheet("rough-diffuse-and-velvet.png", "Rough diffuse & velvet",
          "Harness • MoonRay scalar lobes under two fixed lights", ("Legacy", "EON + LTC sheen"),
          [(n, a, c, [f"{m}-{slug}.ppm" for m in ("old", "new")]) for n, a, c, slug in rows],
          "Sphere and draped mesh   /   Two area lights, one indirect bounce   /   Fixed exposure")
    sheet("porous-diffuse.png", "Very porous diffuse",
          "Harness • Same microscopic RGB albedo at roughness 1.0", ("EON diffuse", "vMF diffuse"),
          [("Porous", "Roughness 1.0", ".72,.66,.55", ["eon-porous.ppm", "vmf-porous.ppm"])],
          "Sphere and draped mesh   /   Two area lights, one indirect bounce   /   Fixed exposure")
