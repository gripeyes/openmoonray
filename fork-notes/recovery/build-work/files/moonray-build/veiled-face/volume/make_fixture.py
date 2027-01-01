"""Generate a small fog VDB and two USD render variants in this directory."""
from array import array
from pathlib import Path
import math
import hou
from pxr import Gf, Sdf, Usd, UsdGeom, UsdLux, UsdShade, UsdVol, Vt

root = Path(__file__).resolve().parent
for name in ("fog.vdb", "fog.bgeo.sc", "base.usda", "on.usda", "off.usda"):
    if (root / name).exists():
        raise RuntimeError("Output exists: " + name)

# Dense Houdini volume converted to OpenVDB through the native SOP.
geo = hou.Geometry()
geo.addAttrib(hou.attribType.Prim, "name", "")
n = 40
vol = geo.createVolume(n, n, n, hou.BoundingBox(-1, -1, -1, 1, 1, 1))
vol.setAttribValue("name", "density")
values = array("f")
for k in range(n):
    z = (k + 0.5) * 2 / n - 1
    for j in range(n):
        y = (j + 0.5) * 2 / n - 1
        for i in range(n):
            x = (i + 0.5) * 2 / n - 1
            r2 = x*x + y*y + z*z
            fade = max(0.0, 1.0-r2)**2
            billow = 0.65 + 0.35*math.cos(7*x + 2*z)*math.cos(6*y - 3*z)
            values.append(fade * billow)
vol.setAllVoxelsFromString(values)
geo.saveToFile(str(root / "fog.bgeo.sc"))
container = hou.node("/obj").createNode("geo", "fog_fixture", run_init_scripts=False)
reader = container.createNode("file")
reader.parm("file").set(str(root / "fog.bgeo.sc"))
convert = container.createNode("convertvdb")
convert.setInput(0, reader)
# Some Houdini versions expose the output type as a menu.
for parm in convert.parms():
    try:
        labels = parm.menuLabels()
        items = parm.menuItems()
    except hou.Error:
        continue
    for item, label in zip(items, labels):
        if label.strip().lower() in ("vdb", "convert to vdb", "openvdb"):
            parm.set(item)
            break
result = convert.geometry()
if not result.prims():
    raise RuntimeError("No converted primitives")
result.saveToFile(str(root / "fog.vdb"))
container.destroy()

stage = Usd.Stage.CreateNew(str(root / "base.usda"))
UsdGeom.SetStageMetersPerUnit(stage, 1.0)
UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.y)
volume = UsdVol.Volume.Define(stage, "/Fog")
volume.CreateExtentAttr(Vt.Vec3fArray([Gf.Vec3f(-1), Gf.Vec3f(1)]))
field = stage.DefinePrim("/Fog/Field", "OpenVDBAsset")
field.CreateAttribute("fieldName", Sdf.ValueTypeNames.Token).Set("density")
field.CreateAttribute("filePath", Sdf.ValueTypeNames.Asset).Set(Sdf.AssetPath("./fog.vdb"))
volume.GetPrim().CreateRelationship("field:density").SetTargets([field.GetPath()])
mat = UsdShade.Material.Define(stage, "/FogMaterial")
shader = UsdShade.Shader.Define(stage, "/FogMaterial/shader")
shader.CreateIdAttr("VdbVolume")
shader.CreateInput("color_mult", Sdf.ValueTypeNames.Color3f).Set(Gf.Vec3f(0.8))
shader.CreateInput("opacity_gain_mult", Sdf.ValueTypeNames.Color3f).Set(Gf.Vec3f(2))
shader.CreateOutput("volume", Sdf.ValueTypeNames.Color4f)
mat.GetPrim().CreateAttribute("outputs:moonray:volume", Sdf.ValueTypeNames.Color4f).SetConnections(
    [shader.GetPath().AppendProperty("outputs:volume")])
UsdShade.MaterialBindingAPI.Apply(volume.GetPrim()).Bind(mat)
cam = UsdGeom.Camera.Define(stage, "/Camera")
cam.AddTranslateOp().Set(Gf.Vec3d(0, 0, 5))
cam.CreateFocalLengthAttr(50)
cam.CreateHorizontalApertureAttr(36)
cam.CreateVerticalApertureAttr(36)
cam.CreateClippingRangeAttr(Gf.Vec2f(0.1, 100))
light = UsdLux.SphereLight.Define(stage, "/Key")
UsdGeom.Xformable(light).AddTranslateOp().Set(Gf.Vec3d(-2, 3, 3))
light.CreateIntensityAttr(500)
light.CreateRadiusAttr(0.5)
stage.GetRootLayer().Save()
for state, gain, color in (("on", 2, 0.8), ("off", 0, 0)):
    layer = Usd.Stage.CreateNew(str(root / (state + ".usda")))
    layer.GetRootLayer().subLayerPaths = ["./base.usda"]
    s = UsdShade.Shader.Get(layer, "/FogMaterial/shader")
    s.GetInput("opacity_gain_mult").Set(Gf.Vec3f(gain))
    s.GetInput("color_mult").Set(Gf.Vec3f(color))
    layer.GetRootLayer().Save()
print("Created fog.vdb and on/off USD stages")
