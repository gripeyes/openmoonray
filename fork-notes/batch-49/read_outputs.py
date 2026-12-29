"""Nuke terminal check in the native test output directory, without saving a script."""
import math
import os
import nuke

def read_product(kind, name):
    node = nuke.createNode(kind, inpanel=False)
    node["file"].fromUserText(os.path.abspath(name))
    print(kind, name, node.width(), node.height(), node.channels(), flush=True)
    assert (node.width(), node.height()) == (384, 96)
    return node

def maximum(node, channel, x0=0, x1=384):
    values = [node.sample(channel, x + .5, y + .5) for x in range(x0, x1, 8) for y in range(8, 96, 8)]
    assert all(map(math.isfinite, values))
    return max(values)

flat = read_product("Read", "cr-metal.exr")
assert maximum(flat, "rgba.alpha") > .9
assert any("cryptomatte00" in name for name in flat.channels())
assert any("manifest" in key and "/b0" in str(value) for key, value in flat.metadata().items())
deep = read_product("DeepRead", "deep.exr")
image = nuke.nodes.DeepToImage(inputs=[deep])
assert maximum(image, "rgba.alpha") > .9
print("DeepToImage alpha and flat manifest passed", flush=True)
matte = nuke.createNode("Cryptomatte", inpanel=False)
matte.setInput(0, flat)
matte["matteList"].setValue("/b0")
left = maximum(matte, "rgba.alpha", 0, 96)
right = maximum(matte, "rgba.alpha", 288, 384)
print("Matte /b0 left and right", left, right, flush=True)
assert left > .9 and right < .01
print("Nuke read checks passed", flush=True)
