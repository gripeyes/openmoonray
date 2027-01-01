import hou
from pxr import Usd, UsdGeom, Gf
root='/path/to/local-home/coding/moonray-build/veiled-face'
hou.hipFile.load(root+'/veildface-init3.hiplc',suppress_save_prompt=True,ignore_load_warnings=True)
s=hou.node('/stage')
for n in s.children():
 if 'automated_texture_builder' in n.type().name(): n.bypass(True)
base=hou.node('/stage/domelight1')
print('COOK',flush=True)
stage=base.stage()
print('METERS',UsdGeom.GetStageMetersPerUnit(stage),flush=True)
cache=UsdGeom.BBoxCache(Usd.TimeCode.Default(),[UsdGeom.Tokens.default_],useExtentsHint=True)
for p in stage.Traverse():
 if p.IsA(UsdGeom.Boundable):
  print('BOUND',p.GetPath(),str(cache.ComputeWorldBound(p).ComputeAlignedRange()),flush=True)
print('ROOTBOUND',cache.ComputeWorldBound(stage.GetPseudoRoot()).ComputeAlignedRange(),flush=True)
