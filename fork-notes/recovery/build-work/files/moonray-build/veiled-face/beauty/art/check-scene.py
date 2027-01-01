from pxr import Usd,UsdGeom,UsdLux
import sys
s=Usd.Stage.Open(sys.argv[1])
m=UsdGeom.Mesh(s.GetPrimAtPath('/sopcreate1/sculpt'))
print('subdivision',m.GetSubdivisionSchemeAttr().Get(),m.GetFaceVaryingLinearInterpolationAttr().Get())
for a in m.GetPrim().GetAttributes():
    if 'resolution' in a.GetName() or ('primvars:' in a.GetName() and ('subdiv' in a.GetName() or a.GetName().endswith(':st'))):
        print(a.GetName(),a.GetTypeName(),str(a.Get(32))[:145])
for uv in UsdGeom.PrimvarsAPI(m).GetPrimvars():
    if uv.GetName() not in ('primvars:st','primvars:uv'): continue
    pts=uv.Get(32)
    print(uv.GetName(),len(pts),tuple((min(x[i] for x in pts),max(x[i] for x in pts)) for i in range(2)))
    out=[(u,v) for u,v in pts if u<0 or v<0 or u>=2 or v>=1]
    print('outside expected UDIM range',len(out),out[:9])
for light in s.GetPrimAtPath('/lights').GetChildren():
    l=UsdLux.LightAPI(light)
    print(light.GetName(),l.GetIntensityAttr().Get(),l.GetExposureAttr().Get(),l.GetNormalizeAttr().Get())
