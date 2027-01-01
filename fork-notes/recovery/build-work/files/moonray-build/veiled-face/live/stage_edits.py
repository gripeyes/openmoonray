from pathlib import Path
from pxr import Sdf, UsdLux, UsdRender, UsdShade
import hou

node=hou.pwd()
state=node.evalParm('probe_edit')
stage=node.editableStage()
sculpt=stage.GetPrimAtPath('/sopcreate1/sculpt')
material,_=UsdShade.MaterialBindingAPI(sculpt).ComputeBoundMaterial()
assert material
if state==1:
    candidates=[attr for prim in material.GetPrim().GetChildren()
                if any(word in prim.GetName().lower() for word in ('albedo','basecolor','base_color'))
                for attr in prim.GetAttributes() if attr.GetTypeName()==Sdf.ValueTypeNames.Asset]
    assert candidates, 'No native albedo texture in the bound sculpture material'
    target=candidates[0]
    old=target.Get()
    assert old and old.path
    txroot=Path(old.path).parent
    target.Set(Sdf.AssetPath(str(next(txroot.glob('*Normal*1001.tx')))))
elif state==2:
    displacements=[prim for prim in material.GetPrim().GetChildren()
                   if UsdShade.Shader(prim) and UsdShade.Shader(prim).GetIdAttr().Get()=='NormalDisplacement']
    assert displacements, 'The bound sculpture material has no native displacement shader'
    shader=UsdShade.Shader(displacements[0])
    amount=next((x for x in ('scale','amount','displacement_scale') if shader.GetInput(x)),None)
    assert amount, 'No height amplitude control on the native displacement shader'
    amp=shader.GetInput(amount)
    amp.Set(amp.Get()*2.5)
elif state==3:
    attenuation=UsdLux.LightFilter.Define(stage,'/ProbeLightFilter')
    prim=attenuation.GetPrim()
    prim.CreateAttribute('moonray:class',Sdf.ValueTypeNames.Token).Set('IntensityLightFilter')
    prim.CreateAttribute('moonray:intensity',Sdf.ValueTypeNames.Float).Set(0.18)
    lights=[prim for prim in stage.GetPrimAtPath('/lights').GetChildren() if prim.HasAPI(UsdLux.LightAPI)]
    assert lights
    for light in lights:
        UsdLux.LightAPI(light).CreateFiltersRel().AddTarget(attenuation.GetPath())
elif state==4:
    root=stage.GetPrimAtPath('/VeiledRender/Settings')
    assert root
    root.CreateAttribute('moonray:sceneVariable:pixel_samples',Sdf.ValueTypeNames.Int).Set(2)
elif state==5:
    depth=UsdRender.Var.Define(stage,'/VeiledRender/Vars/live_depth')
    depth.CreateDataTypeAttr('float')
    depth.CreateSourceNameAttr('depth')
    depth.CreateSourceTypeAttr('raw')
    depth.GetPrim().CreateAttribute('driver:parameters:aov:husk:name',Sdf.ValueTypeNames.String).Set('depth')
    depth.GetPrim().CreateAttribute('driver:parameters:aov:husk:format',Sdf.ValueTypeNames.Token).Set('float')
    product=UsdRender.Product(stage.GetPrimAtPath('/VeiledRender/Beauty'))
    assert product
    product.GetOrderedVarsRel().AddTarget(depth.GetPath())
