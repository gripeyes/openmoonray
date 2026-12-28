import hou,sys
try: hou.hipFile.load(sys.argv[1],suppress_save_prompt=True,ignore_load_warnings=True)
except hou.LoadWarning: pass
from pxr import UsdShade,Usd
hou.setFrame(32); c=hou.node('/stage/MOONRAY_CONTROLS'); c.parm('sculpture_material').set(1); c.parm('test_light').set(1)
s=c.stage(); f=s.Flatten(); f.Export(sys.argv[2]); s=Usd.Stage.Open(sys.argv[2])
for p in s.Traverse():
    if 'Light' in p.GetTypeName(): print(p.GetPath(),p.GetTypeName(),p.GetAttribute('inputs:intensity').Get(),p.GetAttribute('inputs:exposure').Get())
for q in ('/sopcreate1/sculpt','/sopcreate1/cloth'):
    m=UsdShade.MaterialBindingAPI(s.GetPrimAtPath(q)).ComputeBoundMaterial()[0]; print(q,m.GetPath())
print([str(p.GetPath()) for p in s.Traverse() if p.IsA(UsdShade.Material)])
m=UsdShade.MaterialBindingAPI(s.GetPrimAtPath('/sopcreate1/sculpt')).ComputeBoundMaterial()[0]
for p in Usd.PrimRange(m.GetPrim()):
    sh=UsdShade.Shader(p)
    if sh: print(p.GetPath(),sh.GetIdAttr().Get(),[(i.GetBaseName(),i.Get() if not i.HasConnectedSource() else '->'+str(i.GetConnectedSource()[0].GetPath().name)) for i in sh.GetInputs()][:60])
