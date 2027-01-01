"""Generate small render products and shutter samples from the smoke scene."""
from pxr import Usd, UsdGeom, UsdRender, Gf, Sdf
from pathlib import Path
import sys
src, out = sys.argv[1:]
out = Path(out)
stage = Usd.Stage.Open(src)
stage.GetRootLayer().Reload()
stage.SetEditTarget(stage.GetSessionLayer())
camera = UsdGeom.Camera(stage.GetPrimAtPath("/shot_cam"))
assert camera
camera.GetShutterOpenAttr().Set(-0.25)
camera.GetShutterCloseAttr().Set(0.25)
sphere = next((p for p in stage.Traverse() if p.IsA(UsdGeom.Sphere)), None)
if sphere:
    op = UsdGeom.Xformable(sphere).AddTranslateOp(opSuffix="probeMotion")
    op.Set(Gf.Vec3d(-0.3, 0, 0), 0.75)
    op.Set(Gf.Vec3d(0.3, 0, 0), 1.25)
settings = UsdRender.Settings.Define(stage, "/Render/Settings")
settings.CreateCameraRel().SetTargets([camera.GetPath()])
settings.CreateResolutionAttr().Set(Gf.Vec2i(128,128))
product = UsdRender.Product.Define(stage, "/Render/Product")
product.CreateProductNameAttr().Set("probe.exr")
product.CreateProductTypeAttr().Set("raster")
color = UsdRender.Var.Define(stage, "/Render/Vars/color")
color.CreateDataTypeAttr().Set("color4f")
color.CreateSourceNameAttr().Set("color")
color.CreateSourceTypeAttr().Set("raw")
depth = UsdRender.Var.Define(stage, "/Render/Vars/depth")
depth.CreateDataTypeAttr().Set("float")
depth.CreateSourceNameAttr().Set("depth")
depth.CreateSourceTypeAttr().Set("raw")
color.GetPrim().CreateAttribute("driver:parameters:aov:husk:name", Sdf.ValueTypeNames.String).Set("C")
depth.GetPrim().CreateAttribute("driver:parameters:aov:husk:name", Sdf.ValueTypeNames.String).Set("depth")
color.GetPrim().CreateAttribute("driver:parameters:aov:husk:format", Sdf.ValueTypeNames.Token).Set("color4f")
depth.GetPrim().CreateAttribute("driver:parameters:aov:husk:format", Sdf.ValueTypeNames.Token).Set("float")
depth.GetPrim().CreateAttribute("driver:parameters:aov:husk:channel_prefix", Sdf.ValueTypeNames.String).Set("z")
for name, vars in [("beauty", [color]), ("aov", [color, depth])]:
    product.CreateOrderedVarsRel().SetTargets([v.GetPath() for v in vars])
    settings.CreateProductsRel().SetTargets([product.GetPath()])
    stage.Flatten().Export(str(out / (name + ".usda")))
