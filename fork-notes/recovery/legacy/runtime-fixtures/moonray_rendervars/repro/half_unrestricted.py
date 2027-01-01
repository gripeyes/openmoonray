from pathlib import Path
from pxr import Usd, UsdRender
root=Path(__file__).resolve().parent
stage=Usd.Stage.Open(str(root.parent/'combined.usda'))
formats={'float':'half','float2':'half2','float3':'half3','color3f':'color3h','normal3f':'normal3h','point3f':'point3h'}
for prim in stage.Traverse():
    if not prim.IsA(UsdRender.Var) or prim.GetName() in ('beauty','cryptomatte'): continue
    dtype=prim.GetAttribute('dataType').Get()
    prim.GetAttribute('driver:parameters:aov:format').Set(formats[dtype])
    prim.GetAttribute('parameters:moonray:channel_format').Set('half')
UsdRender.Product(stage.GetPrimAtPath('/Render/Product')).CreateProductNameAttr().Set(str(root/'combined_half_unrestricted.exr'))
stage.GetRootLayer().Export(str(root/'combined_half_unrestricted.usda'))
print(root/'combined_half_unrestricted.usda')
