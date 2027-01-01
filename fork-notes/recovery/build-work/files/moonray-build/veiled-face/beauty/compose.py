from pathlib import Path
import argparse
import os
from pxr import Gf, Sdf, Usd, UsdGeom, UsdRender

CAMERAS = {
    'front': (-1.30, .65, .93),
    'back': (-1.58, .69, -2.17),
    'left': (-2.82, .72, -.05),
    'right': (-.06, .68, -.99),
    'high': (-.72, 1.49, .43),
}

def compose(source, output, camera_name, width, height, samples):
    if output.exists():
        output.unlink()
    root = Sdf.Layer.CreateNew(str(output))
    root.subLayerPaths = [os.path.relpath(source, output.parent)]
    stage = Usd.Stage.Open(root)
    UsdGeom.SetStageMetersPerUnit(stage, 1.0)

    camera = UsdGeom.Camera.Define(stage, '/cameras/veiled_face')
    pose = Gf.Matrix4d().SetLookAt(Gf.Vec3d(*CAMERAS[camera_name]),
                                 Gf.Vec3d(-1.395, .49, -.62),
                                 Gf.Vec3d(0, 1, 0)).GetInverse()
    camera.AddTransformOp().Set(pose)
    camera.CreateFocalLengthAttr(46)
    camera.CreateHorizontalApertureAttr(36)
    camera.CreateVerticalApertureAttr(36*height/width)
    camera.CreateClippingRangeAttr(Gf.Vec2f(.01, 100))
    camera.CreateShutterOpenAttr(0)
    camera.CreateShutterCloseAttr(0)

    beauty = UsdRender.Var.Define(stage, '/VeiledRender/Vars/beauty')
    beauty.CreateDataTypeAttr('color4f')
    beauty.CreateSourceNameAttr('color')
    beauty.CreateSourceTypeAttr('raw')
    beauty.GetPrim().CreateAttribute('driver:parameters:aov:husk:name',
                                     Sdf.ValueTypeNames.String).Set('C')
    beauty.GetPrim().CreateAttribute('driver:parameters:aov:husk:format',
                                     Sdf.ValueTypeNames.Token).Set('color4f')
    product = UsdRender.Product.Define(stage, '/VeiledRender/Beauty')
    product.CreateProductTypeAttr('raster')
    product.CreateProductNameAttr(str(output.with_suffix('.exr')))
    product.CreateOrderedVarsRel().SetTargets([beauty.GetPath()])
    settings = UsdRender.Settings.Define(stage, '/VeiledRender/Settings')
    settings.CreateResolutionAttr(Gf.Vec2i(width, height))
    settings.CreateProductsRel().SetTargets([product.GetPath()])
    settings.CreateCameraRel().SetTargets([camera.GetPath()])
    for name,value in [('pixel_samples',samples),('light_samples',2),('bsdf_samples',2),('max_depth',6)]:
        settings.GetPrim().CreateAttribute('moonray:sceneVariable:'+name,
                                           Sdf.ValueTypeNames.Int).Set(value)
    settings.GetPrim().CreateAttribute('moonray:sceneVariable:lock_frame_noise',
                                       Sdf.ValueTypeNames.Bool).Set(True)
    stage.SetMetadata('renderSettingsPrimPath', str(settings.GetPath()))
    stage.GetRootLayer().Save()
    assert len(stage.GetUsedLayers()) > 1
    print(output.name, camera_name, width, height, samples, flush=True)

if __name__ == '__main__':
    args=argparse.ArgumentParser()
    args.add_argument('source',type=Path)
    args.add_argument('dest',type=Path)
    args.add_argument('--camera',choices=list(CAMERAS)+['all'],required=True)
    args.add_argument('--width',type=int,default=960)
    args.add_argument('--height',type=int,default=720)
    args.add_argument('--samples',type=int,default=9)
    options=args.parse_args()
    if options.camera=='all':
        for name in CAMERAS:
            compose(options.source.resolve(),options.dest.resolve()/f'view-{name}.usda',
                    name,options.width,options.height,options.samples)
    else:
        compose(options.source.resolve(),options.dest.resolve(),
                options.camera,options.width,options.height,options.samples)
