"""Small gallery rig for the enhanced, metre-scale Veiled Face scene."""
from pxr import Gf, Sdf, UsdLux, UsdShade


def finish_veiled_look(stage, key=12.0, fill=4.0):
    subject = Gf.Vec3d(-1.395, .49, -.62)
    for name, position, intensity, size, color, spread in (
        ('VeiledFaceSoftKey', (-2.28, 1.41, .18), key, (1.20, 1.55), (1.0, .91, .80), .86),
        ('VeiledFaceBounce', (-.48, .74, .82), fill, (1.45, 1.10), (.84, .93, 1.0), .96),
    ):
        light = UsdLux.RectLight.Define(stage, '/lights/'+name)
        light.AddTransformOp().Set(
            Gf.Matrix4d().SetLookAt(Gf.Vec3d(*position), subject, Gf.Vec3d(0, 1, 0)).GetInverse())
        light.CreateWidthAttr(size[0])
        light.CreateHeightAttr(size[1])
        light.CreateNormalizeAttr(True)
        light.CreateIntensityAttr(intensity)
        light.CreateColorAttr(Gf.Vec3f(*color))
        light.GetPrim().CreateAttribute('moonray:spread', Sdf.ValueTypeNames.Float).Set(spread)
    height = UsdShade.Shader(stage.GetPrimAtPath('/materials/VeiledFaceEnhanced/Height'))
    assert height, 'The MoonRay height image node is missing'
    # Samples just outside the available UDIM tiles must add zero height.
    height.CreateInput('use_default_color_when_missing', Sdf.ValueTypeNames.Int).Set(1)
    height.CreateInput('default_color', Sdf.ValueTypeNames.Color3f).Set(Gf.Vec3f(.5, .5, .5))

    # Near degenerate UV edges the finite-difference height samples can step
    # a fraction of a tile outside the two-tile atlas. Preserve all in-range UVs.
    types=Sdf.ValueTypeNames
    root='/materials/VeiledFaceEnhanced/'
    uv=UsdShade.Shader.Define(stage,root+'HeightUV')
    uv.CreateIdAttr('ND_texcoord_vector2')
    uv.CreateInput('index',types.Int).Set(0)
    uv_out=uv.CreateOutput('out',types.Float2)
    clamp=UsdShade.Shader.Define(stage,root+'HeightAtlasBounds')
    clamp.CreateIdAttr('ND_clamp_vector2')
    clamp.CreateInput('in',types.Float2).ConnectToSource(uv_out)
    clamp.CreateInput('low',types.Float2).Set(Gf.Vec2f(0,0))
    clamp.CreateInput('high',types.Float2).Set(Gf.Vec2f(1.999999,.999999))
    bounded=clamp.CreateOutput('out',types.Float2)
    vector=UsdShade.Shader.Define(stage,root+'HeightCoordinates')
    vector.CreateIdAttr('ND_convert_vector2_vector3')
    vector.CreateInput('in',types.Float2).ConnectToSource(bounded)
    height.CreateInput('texture_coordinates',types.Int).Set(2)
    height.CreateInput('input_texture_coordinates',types.Float3).ConnectToSource(
        vector.CreateOutput('out',types.Float3))


if __name__ == '__main__':
    import os
    from pathlib import Path
    import sys
    from pxr import Usd, UsdRender
    source, output = (Path(arg).resolve() for arg in sys.argv[1:3])
    source_stage = Usd.Stage.Open(str(source))
    layer = Sdf.Layer.CreateNew(str(output))
    layer.subLayerPaths = [os.path.relpath(source, output.parent)]
    stage = Usd.Stage.Open(layer)
    for name,value in source_stage.GetPseudoRoot().GetAllAuthoredMetadata().items():
        if name != 'documentation':
            stage.SetMetadata(name,value)
    finish_veiled_look(stage)
    product = UsdRender.Product(stage.GetPrimAtPath('/VeiledRender/Beauty'))
    assert product
    product.CreateProductNameAttr(str(output.with_suffix('.exr')))
    layer.Save()
