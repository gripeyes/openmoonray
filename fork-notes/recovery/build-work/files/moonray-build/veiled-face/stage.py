import hou
from pxr import Usd,UsdGeom,Gf
r='/path/to/local-home/coding/moonray-build/veiled-face'
hou.hipFile.load(r+'/veildface-init3.hiplc',suppress_save_prompt=True,ignore_load_warnings=True)
for n in hou.node('/stage').children():
 if 'automated_texture_builder' in n.type().name(): n.bypass(True)
hou.node('/stage/sopcreate1/sopnet/create/file3').parm('file').set(r+'/asset/veiledface-lp-final.obj')
base=hou.node('/stage/domelight1')
stage=base.stage()
xc=UsdGeom.XformCache(32); print('FRAME',hou.frame(),flush=True)
for p in stage.TraverseAll():
 if p.GetTypeName() in ('Mesh','Points','PointInstancer','BasisCurves','Camera'):
  print('PRIM',p.GetPath(),p.GetTypeName(),'active',p.IsActive(),'defined',p.IsDefined(),flush=True)
  if p.IsA(UsdGeom.Mesh):
   a=UsdGeom.Mesh(p).GetPointsAttr(); print('TIMES',a.GetTimeSamples()[:12],flush=True); pts=a.Get(32); print('RANGE',[(min(v[i] for v in pts),max(v[i] for v in pts)) for i in range(3)],'VIS',UsdGeom.Imageable(p).ComputeVisibility(32),'PURPOSE',UsdGeom.Imageable(p).ComputePurpose(),flush=True)
   print('PTS',len(pts or []),'matrix',xc.GetLocalToWorldTransform(p),flush=True)
