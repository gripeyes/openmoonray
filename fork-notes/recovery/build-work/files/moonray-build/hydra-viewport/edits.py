from pxr import Gf, Sdf, UsdGeom, UsdLux, UsdRender, UsdShade
import hou

node = hou.pwd()
step = node.evalParm('edit_step')
stage = node.editableStage()
sphere = stage.GetPrimAtPath('/sphere')
light = UsdLux.DistantLight(stage.GetPrimAtPath('/d_light'))
light.GetIntensityAttr().Set(0.8 if step == 1 else 2.8)
map_ = UsdShade.Shader(stage.GetPrimAtPath('/checkerboard/checkerboardMap'))
map_.GetInput('color_A').Set(Gf.Vec3f(0.8, 0.1, 0.07) if step == 2 else Gf.Vec3f(0.1, 0.55, 0.24))
map_.GetInput('color_B').Set(Gf.Vec3f(0.07, 0.12, 0.82))
if step == 3:
    UsdGeom.Camera(stage.GetPrimAtPath('/shot_cam')).GetFocalLengthAttr().Set(68)
if step == 4:
    UsdGeom.Sphere(sphere).GetRadiusAttr().Set(1.45)
if step == 5:
    UsdGeom.Imageable(sphere).MakeInvisible()
if step in (6, 7):
    extra = UsdGeom.Sphere.Define(stage, '/probe_add')
    extra.CreateRadiusAttr(0.45)
    extra.AddTranslateOp().Set(Gf.Vec3d(1.5, 0, 0))
    UsdShade.MaterialBindingAPI.Apply(extra.GetPrim()).Bind(UsdShade.Material(stage.GetPrimAtPath('/checkerboard')))
    extra.GetPrim().SetActive(step == 6)
if step == 8:
    instance = UsdGeom.Xform.Define(stage, '/probe_instance')
    instance.GetPrim().GetReferences().AddInternalReference('/sphere')
    instance.GetPrim().SetInstanceable(True)
    instance.AddTranslateOp().Set(Gf.Vec3d(-1.6, 0, 0))
if step == 9:
    op = UsdGeom.Xformable(sphere).AddTranslateOp()
    op.Set(Gf.Vec3d(-0.45, 0, 0), 1)
    op.Set(Gf.Vec3d(0.55, 0, 0), 2)
