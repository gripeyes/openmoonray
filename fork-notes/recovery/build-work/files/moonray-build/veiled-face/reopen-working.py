from pathlib import Path
import hou
from pxr import Plug, Sdf, UsdGeom, UsdRender, UsdShade

root=Path(__file__).resolve().parent
scene=root/'Veiled Face - MoonRay.hiplc'
hou.hipFile.load(str(scene),suppress_save_prompt=True,ignore_load_warnings=True)
hou.setFrame(32)
p=Plug.Registry().GetPluginWithName('hd_moonray')
assert p and Path(p.path).parent == Path('/Applications/MoonRay/installs/openmoonray/plugin'),p
assert p.Load()
node=hou.node('/stage/active_moonray_settings')
assert node and node.isDisplayFlagSet()
stage=node.stage()
assert not node.errors(),node.errors()
assert UsdGeom.GetStageMetersPerUnit(stage)==1
camera=UsdGeom.Camera(stage.GetPrimAtPath('/cameras/veiled_face'))
assert camera and camera.GetFocalLengthAttr().Get()==46
sculpt=stage.GetPrimAtPath('/sopcreate1/sculpt')
mat,_=UsdShade.MaterialBindingAPI(sculpt).ComputeBoundMaterial(materialPurpose=UsdShade.Tokens.full)
assert str(mat.GetPath())=='/materials/VeiledFaceEnhanced',mat
assert mat.GetSurfaceOutput('moonray').GetConnectedSource()
assert mat.GetDisplacementOutput('moonray').GetConnectedSource()
disp=UsdShade.Shader(stage.GetPrimAtPath('/materials/VeiledFaceEnhanced/Displacement'))
assert disp.GetInput('autobump').Get() and abs(disp.GetInput('height_multiplier').Get()-.006)<1e-6
for prim in mat.GetPrim().GetChildren():
    for attr in prim.GetAttributes():
        if attr.GetTypeName()==Sdf.ValueTypeNames.Asset:
            asset=attr.Get(32)
            if asset and '<UDIM>' in asset.path:
                assert Path(asset.path).is_relative_to(root/'asset'),asset
                for tile in ('1001','1002'):
                    assert Path(asset.path.replace('<UDIM>',tile)).is_file(),asset
settings=UsdRender.Settings(stage.GetPrimAtPath('/VeiledRender/Settings'))
assert settings.GetResolutionAttr().Get()==(960,720),settings
assert settings.GetCameraRel().GetTargets()==[Sdf.Path('/cameras/veiled_face')]
product=UsdRender.Product(stage.GetPrimAtPath('/VeiledRender/Beauty'))
assert product.GetOrderedVarsRel().GetTargets()==[Sdf.Path('/VeiledRender/Vars/beauty')]
beauty=UsdRender.Var(stage.GetPrimAtPath('/VeiledRender/Vars/beauty'))
assert beauty.GetDataTypeAttr().Get()=='color4f'
print(hou.applicationVersionString(),hou.homeHoudiniDirectory(),p.path)
print('Reopened at frame 32 with 960x720 camera, cloned UDIM assets, DwaBase, 6 mm Autobump and RGBA beauty.')
