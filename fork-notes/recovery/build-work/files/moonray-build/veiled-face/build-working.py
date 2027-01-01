"""Save an editable Veiled Face scene from the independent exported copy."""
from pathlib import Path
import sys
import hou
from pxr import Sdf, UsdGeom, UsdRender, UsdShade

root=Path(__file__).resolve().parent
helper=Path(sys.argv[1]).read_text().split('\nif __name__ ==',1)[0]
studio=(root/'beauty/art/studio.py').read_text().split('\nif __name__ ==',1)[0]
hou.hipFile.load(str(root/'stress-camera.hiplc'),suppress_save_prompt=True,ignore_load_warnings=True)
stage=hou.node('/stage')
source=stage.node('domelight1')
assert source
hou.setFrame(32)

def step(name,parent,source_code):
    node=stage.createNode('pythonscript',name)
    node.setInput(0,parent)
    node.parm('python').set(source_code)
    return node

def number(node,name,label,default,help_text):
    node.addSpareParmTuple(hou.FloatParmTemplate(name,label,1,default_value=(default,),help=help_text))

camera=step('veiled_portrait_camera',source,'''from pxr import Gf, UsdGeom
node=hou.pwd()
stage=node.editableStage()
camera=UsdGeom.Camera.Define(stage,'/cameras/veiled_face')
position=Gf.Vec3d(*node.parmTuple('position').eval())
target=Gf.Vec3d(*node.parmTuple('target').eval())
view=Gf.Matrix4d().SetLookAt(position,target,Gf.Vec3d(0,1,0)).GetInverse()
camera.AddTransformOp().Set(view)
camera.CreateFocalLengthAttr(node.evalParm('focal_mm'))
camera.CreateHorizontalApertureAttr(36)
camera.CreateVerticalApertureAttr(27)
camera.CreateClippingRangeAttr(Gf.Vec2f(.01,100))
camera.CreateShutterOpenAttr(0)
camera.CreateShutterCloseAttr(0)''')
camera.addSpareParmTuple(hou.FloatParmTemplate('position','Camera Position (m)',3,default_value=(-1.30,.65,.93)))
camera.addSpareParmTuple(hou.FloatParmTemplate('target','Look At (m)',3,default_value=(-1.395,.49,-.62)))
number(camera,'focal_mm','Focal Length (mm)',46,'The portrait uses a 36 mm film width.')

look=step('veiled_face_dwa_look',camera,helper+'\n'+studio+'''
p=hou.pwd()
stage=p.editableStage()
CAMERA=Sdf.Path('/cameras/veiled_face')
textures=Path(hou.expandString('$HIP'))/'asset/tx/Untitled_textures'
author_enhanced(stage,textures,displacement_meters=0.001*p.evalParm('height_mm'),
                normal_strength=p.evalParm('normal_strength'),patina=bool(p.evalParm('wax')),
                shape_rig=bool(p.evalParm('shape_original_lights')))
finish_veiled_look(stage,p.evalParm('key_strength'),p.evalParm('fill_strength'))
''')
number(look,'height_mm','Height Displacement (mm)',6,'Peak-to-peak height from the cloned UDIM tiles. Autobump retains the fine relief.')
number(look,'normal_strength','Normal Strength',.75,'Strength of the OpenGL tangent-space normal map.')
look.addSpareParmTuple(hou.ToggleParmTemplate('wax','Soft Wax Coat',default_value=True,
                                             help='Add a low-weight rough coat over the textured sculpture.'))
look.addSpareParmTuple(hou.ToggleParmTemplate('shape_original_lights','Shape Original Lights',default_value=True,
                                             help='Apply warm-key and cool-fill spread, focus and tint to the existing rectangles.'))
number(look,'key_strength','Soft Key Intensity',12,'Normalized intensity of the added left area light.')
number(look,'fill_strength','Bounce Intensity',4,'Normalized intensity of the broad fill.')

output=step('moonray_beauty_output',look,'''from pathlib import Path
from pxr import Gf,Sdf,UsdRender
node=hou.pwd()
stage=node.editableStage()
var=UsdRender.Var.Define(stage,'/VeiledRender/Vars/beauty')
var.CreateDataTypeAttr('color4f')
var.CreateSourceNameAttr('color')
var.CreateSourceTypeAttr('raw')
var.GetPrim().CreateAttribute('driver:parameters:aov:husk:name',Sdf.ValueTypeNames.String).Set('C')
var.GetPrim().CreateAttribute('driver:parameters:aov:husk:format',Sdf.ValueTypeNames.Token).Set('color4f')
product=UsdRender.Product.Define(stage,'/VeiledRender/Beauty')
product.CreateProductTypeAttr('raster')
product.CreateProductNameAttr(str(Path(hou.expandString('$HIP'))/'renders/Veiled Face - Enhanced.exr'))
product.CreateOrderedVarsRel().SetTargets([var.GetPath()])
settings=UsdRender.Settings.Define(stage,'/VeiledRender/Settings')
settings.CreateCameraRel().SetTargets(['/cameras/veiled_face'])
settings.CreateProductsRel().SetTargets([product.GetPath()])
settings.CreateResolutionAttr(Gf.Vec2i(*node.parmTuple('resolution').eval()))
for name,value in [('pixel_samples',node.evalParm('pixel_root')),('light_samples',2),('bsdf_samples',2),('max_depth',6)]:
    settings.GetPrim().CreateAttribute('moonray:sceneVariable:'+name,Sdf.ValueTypeNames.Int).Set(value)
settings.GetPrim().CreateAttribute('moonray:sceneVariable:lock_frame_noise',Sdf.ValueTypeNames.Bool).Set(True)
''')
output.addSpareParmTuple(hou.IntParmTemplate('resolution','Resolution',2,default_value=(960,720)))
output.addSpareParmTuple(hou.IntParmTemplate('pixel_root','Pixel Samples (Square Root)',1,default_value=(6,)))
active=stage.createNode('configurelayer','active_moonray_settings')
active.setInput(0,output)
active.parm('setrendersettings').set(1)
active.parm('rendersettings').set('/VeiledRender/Settings')
active.setDisplayFlag(True)
stage.layoutChildren((camera,look,output,active))
(root/'renders').mkdir(exist_ok=True)
path=root/'Veiled Face - MoonRay.hiplc'
hou.hipFile.save(str(path))
result=active.stage()
for node in (camera,look,output,active):
    assert not node.errors(),(node.path(),node.errors())
material,_=UsdShade.MaterialBindingAPI(result.GetPrimAtPath('/sopcreate1/sculpt')).ComputeBoundMaterial(materialPurpose=UsdShade.Tokens.full)
assert str(material.GetPath())=='/materials/VeiledFaceEnhanced',material
assert UsdGeom.GetStageMetersPerUnit(result)==1
assert UsdRender.Settings(result.GetPrimAtPath('/VeiledRender/Settings')).GetResolutionAttr().Get()==(960,720)
assert result.Flatten().Export(str(root/'renders/enhanced-working.usdc'))
print(path)
