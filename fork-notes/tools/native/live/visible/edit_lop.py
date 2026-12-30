"""Opinions authored by the visible Veiled Face qualification LOP."""
import os
from pxr import Gf, Sdf, UsdGeom, UsdLux, UsdShade

node = hou.pwd()
stage = node.editableStage()
material = stage.GetPrimAtPath('/materials/VeiledFaceEnhanced')
sculpt = stage.GetPrimAtPath('/sopcreate1/sculpt')
camera = UsdGeom.Camera(stage.GetPrimAtPath('/cameras/veiled_face'))
assert material and sculpt and camera, 'Expected the authored Veiled Face working scene'
settings = stage.GetPrimAtPath('/VeiledRender/Settings')
assert settings, 'Expected the Veiled Face RenderSettings prim'
settings.CreateAttribute('moonray:execution_mode', Sdf.ValueTypeNames.Token).Set(os.environ['VIS52_EXEC'])
if node.evalParm('material'):
    surface = UsdShade.Shader(material.GetChild('DwaBase'))
    value = surface.GetInput('albedo')
    value.DisconnectSource()
    value.Set(Gf.Vec3f(0.06, 0.74, 0.14))
    # The camera crop can be entirely covered by the veil. Exercise switching
    # its actual binding too, without displacing it with the sculpture graph.
    cloth = stage.GetPrimAtPath('/sopcreate1/cloth')
    assert cloth
    diagnostic = UsdShade.Material.Define(stage, '/materials/Batch52Diagnostic')
    shader = UsdShade.Shader.Define(stage, '/materials/Batch52Diagnostic/Surface')
    shader.CreateIdAttr('DwaBaseMaterial')
    shader.CreateInput('albedo', Sdf.ValueTypeNames.Color3f).Set(Gf.Vec3f(.02, .75, .04))
    shader.CreateInput('specular', Sdf.ValueTypeNames.Float).Set(0.)
    diagnostic.CreateSurfaceOutput('moonray').ConnectToSource(
        shader.CreateOutput('out', Sdf.ValueTypeNames.Token))
    binding = UsdShade.MaterialBindingAPI.Apply(cloth)
    for purpose in (UsdShade.Tokens.allPurpose, UsdShade.Tokens.full):
        binding.Bind(diagnostic, UsdShade.Tokens.strongerThanDescendants, purpose)
if node.evalParm('zoom'):
    camera.GetFocalLengthAttr().Set(60)
if node.evalParm('relief'):
    displacement = UsdShade.Shader(material.GetChild('Displacement'))
    displacement.GetInput('height_multiplier').Set(.024)
if node.evalParm('texture'):
    image = UsdShade.Shader(material.GetChild('Albedo'))
    image.GetInput('texture').Set(Sdf.AssetPath(os.environ['VIS52_TEXTURE']))
if node.evalParm('filter'):
    types = Sdf.ValueTypeNames
    light_filter = UsdLux.LightFilter.Define(stage, '/lights/VisibleTestIntensity')
    light_filter.CreateShaderIdAttr('IntensityLightFilter')
    light_filter.GetPrim().CreateAttribute('moonray:class', types.Token).Set('IntensityLightFilter')
    level = -8.0 if node.evalParm('filter') == 1 else 2.0
    UsdShade.ConnectableAPI(light_filter).CreateInput('exposure', types.Float).Set(level)
    for name in ('VeiledFaceSoftKey', 'VeiledFaceBounce'):
        light = UsdLux.LightAPI(stage.GetPrimAtPath('/lights/' + name))
        assert light, name
        light.GetFiltersRel().AddTarget(light_filter.GetPath())
if node.evalParm('geometry'):
    marker = UsdGeom.Sphere.Define(stage, '/VisibleTestSphere')
    # Put the marker just past the near plane, in front of the visible veil.
    time = hou.frame()
    near = camera.GetClippingRangeAttr().Get(time)[0]
    distance = max(.01, 2 * near)
    width = distance * camera.GetHorizontalApertureAttr().Get(time) / camera.GetFocalLengthAttr().Get(time)
    offset = -.115 if node.evalParm('geometry') == 1 else .115
    center = camera.ComputeLocalToWorldTransform(time).Transform(Gf.Vec3d(offset * width, 0, -distance))
    marker.CreateRadiusAttr(.085 * width)
    marker.AddTranslateOp().Set(center)
    marker.GetPrim().CreateAttribute('test:offset', Sdf.ValueTypeNames.Double).Set(offset)
    red = UsdShade.Material.Define(stage, '/materials/Batch52Marker')
    shader = UsdShade.Shader.Define(stage, '/materials/Batch52Marker/Surface')
    shader.CreateIdAttr('DwaBaseMaterial')
    shader.CreateInput('albedo', Sdf.ValueTypeNames.Color3f).Set(Gf.Vec3f(.8, .01, .01))
    shader.CreateInput('show_emission', Sdf.ValueTypeNames.Bool).Set(True)
    shader.CreateInput('emission', Sdf.ValueTypeNames.Color3f).Set(Gf.Vec3f(.8, 0., 0.))
    red.CreateSurfaceOutput('moonray').ConnectToSource(shader.CreateOutput('out', Sdf.ValueTypeNames.Token))
    UsdShade.MaterialBindingAPI.Apply(marker.GetPrim()).Bind(red)
if node.evalParm('hide'):
    sculpt.SetActive(False)
