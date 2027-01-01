from pxr import Usd,UsdGeom,Gf
s=Usd.Stage.Open('veiled.usdc'); c=UsdGeom.BBoxCache(32,['default','render','proxy'])
for p in ('/sopcreate1/sculpt','/sopcreate1/cloth'): b=c.ComputeWorldBound(s.GetPrimAtPath(p)).ComputeAlignedRange(); print(p,b.GetMin(),b.GetMax())
for q in s.Traverse():
    if 'RectLight' in q.GetTypeName(): m=UsdGeom.Xformable(q).ComputeLocalToWorldTransform(32); print(q.GetName(),m.ExtractTranslation(),m.TransformDir(Gf.Vec3d(0,0,-1)))
