"""Summarize linear RGB differences and make display previews."""
from pathlib import Path
from statistics import mean
import math
import OpenImageIO as oi

oi.attribute("threads", 1)
root = Path(__file__).parent / "results"
baseline = None
for name in ("old-scalar", "new-scalar", "new-vectorized", "new-xpu"):
    b = oi.ImageBuf(str(root / f"{name}.exr"))
    if not b.read():
        print(name, "unreadable", b.geterror())
        continue
    w, h = b.spec().width, b.spec().height
    values = tuple(v for y in range(h) for x in range(w) for v in b.getpixel(x, y)[:3])
    if not values or not all(math.isfinite(v) for v in values) or max(values) <= 0:
        print(name, "empty, black or nonfinite")
        continue
    if baseline is None:
        baseline = values
    diff = tuple(a - b for a,b in zip(values, baseline, strict=True))
    print(name, "mean", mean(values), "RMS vs old", math.sqrt(mean(d*d for d in diff)), "max abs", max(map(abs,diff)))
    preview = oi.ImageBuf(oi.ImageSpec(w,h,3,oi.UINT8))
    def srgb(c):
        return min(1., max(0., 12.92*c if c<=.0031308 else 1.055*c**(1/2.4)-.055))
    for y in range(h):
        for x in range(w):
            i=(x+y*w)*3
            preview.setpixel(x,y,tuple(srgb(v) for v in values[i:i+3]))
    assert preview.write(str(root / f"{name}.png")), preview.geterror()
