from pxr import UsdShade,UsdLux,UsdGeom,Gf,Sdf
n=hou.pwd(); s=n.editableStage(); p=lambda k:n.evalParm(k)
if not s.GetPrimAtPath('/shotcam'):
    c=UsdGeom.Camera.Define(s,'/shotcam')
    c.AddTransformOp().Set(Gf.Matrix4d().SetLookAt(Gf.Vec3d(-1.55,0.62,1.35),Gf.Vec3d(-1.39,0.50,-0.62),Gf.Vec3d(0,1,0)).GetInverse())
    c.CreateFocalLengthAttr(50); c.CreateHorizontalApertureAttr(30); c.CreateVerticalApertureAttr(24); c.CreateClippingRangeAttr(Gf.Vec2f(0.01,100))
s.GetPrimAtPath('/sopcreate1/cloth').SetActive(False)
M='/materials/VeiledFace_DwaBase_Start/'
g=p('gain'); UsdShade.Shader(s.GetPrimAtPath(M+'basecolor')).CreateInput('gain',Sdf.ValueTypeNames.Color3f).Set(Gf.Vec3f(g,g*p('tint'),g*p('tint')))
b=UsdShade.Shader(s.GetPrimAtPath(M+'dwa_base'))
if p('metal'):
    for k,v in (('metallic',1.0),('roughness',0.15)):
        i=b.GetInput(k); i.DisconnectSource(); i.Set(v)
UsdShade.Shader(s.GetPrimAtPath(M+'normal_displacement')).GetInput('height_multiplier').Set(p('height'))
l=UsdLux.RectLight.Define(s,'/lights/front'); l.CreateIntensityAttr(p('light')); l.CreateWidthAttr(.7); l.CreateHeightAttr(.7)
if not l.GetOrderedXformOps(): l.AddTransformOp().Set(Gf.Matrix4d().SetLookAt(Gf.Vec3d(-2.1,1.1,0.5),Gf.Vec3d(-1.39,0.50,-0.62),Gf.Vec3d(0,1,0)).GetInverse())
UsdShade.MaterialBindingAPI(s.GetPrimAtPath('/sopcreate1/sculpt')).Bind(UsdShade.Material(s.GetPrimAtPath('/materials/mtlxmaterial' if p('other') else M[:-1])))
