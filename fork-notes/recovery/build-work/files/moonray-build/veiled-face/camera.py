import hou
from pxr import Usd,UsdGeom,UsdShade,Sdf,Gf,UsdRender
from pathlib import Path
r=Path('/path/to/local-home/coding/moonray-build/veiled-face')
hou.hipFile.load(str(r/'veildface-init3.hiplc'),suppress_save_prompt=True,ignore_load_warnings=True)
for n in hou.node('/stage').children():
 if 'automated_texture_builder' in n.type().name(): n.bypass(True)
hou.node('/stage/sopcreate1/sopnet/create/file3').parm('file').set(str(r/'asset/veiledface-lp-final.obj'))
old='/path/to/local-home/houdini-projects/veiled-face/'
for n in hou.node('/').allSubChildren():
 for p in n.parms():
  if p.parmTemplate().type()!=hou.parmTemplateType.String: continue
  try:
   v=p.unexpandedString()
   if old in v:
    print('REMAP',p.path(),flush=True)
    p.set(v.replace(old,str(r)+'/'))
  except hou.Error: pass
base=hou.node('/stage/domelight1')
cam=hou.node('/stage').createNode('camera', 'stress_camera')
cam.setInput(0,base)
print('CAM PARMS',[(p.name(),p.eval()) for p in cam.parms() if p.name() in ('tx','ty','tz','rx','ry','rz','focal','aperture','xord','rord')],flush=True)
mat=Gf.Matrix4d().SetLookAt(Gf.Vec3d(-1.39,.51,.48),Gf.Vec3d(-1.39,.51,-.62),Gf.Vec3d(0,1,0)).GetInverse()
hm=hou.Matrix4(tuple(float(mat[i][j]) for i in range(4) for j in range(4)))
for names, vals in [(('tx','ty','tz'),hm.extractTranslates()),(('rx','ry','rz'),hm.extractRotates())]:
 for name,val in zip(names,vals): cam.parm(name).set(val)
cam.setDisplayFlag(True)
hou.setFrame(32)
hou.hipFile.save(str(r/'stress-camera.hiplc'))
stage=cam.stage()
for p in stage.Traverse():
 if p.IsA(UsdGeom.Mesh):
  m,rel=UsdShade.MaterialBindingAPI(p).ComputeBoundMaterial()
  print('BIND',p.GetPath(),m.GetPath() if m else None,flush=True)
for p in stage.Traverse():
 for a in p.GetAttributes():
  if a.GetTypeName()==Sdf.ValueTypeNames.Asset:
   v=a.Get(32)
   if v and v.path: print('ASSET',p.GetPath(),a.GetName(),v.path,v.resolvedPath,flush=True)
flat=stage.Flatten()
flat.Export(str(r/'stress.usdc'))
print('EXPORTED',flush=True)
