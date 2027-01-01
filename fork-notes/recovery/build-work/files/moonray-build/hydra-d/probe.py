"""One persistent UsdImagingGL engine; not a Houdini viewport."""
import sys, time
from pathlib import Path
from pxr import Plug, Usd, UsdGeom, UsdLux, UsdImagingGL
from PySide6 import QtGui
app = QtGui.QGuiApplication.instance() or QtGui.QGuiApplication([])
ctx = QtGui.QOpenGLContext()
assert ctx.create()
surface = QtGui.QOffscreenSurface()
surface.setFormat(ctx.format())
surface.create()
assert ctx.makeCurrent(surface)
plugin = Plug.Registry().GetPluginWithName("hd_moonray")
assert plugin and Path(plugin.path).resolve().is_relative_to(Path(sys.argv[1]).resolve()), plugin
assert plugin.Load()
stage = Usd.Stage.Open(sys.argv[2])
assert stage
cam = stage.GetPrimAtPath("/shot_cam")
assert cam
engine = UsdImagingGL.Engine()
assert engine.SetRendererPlugin("HdMoonrayRendererPlugin")
assert engine.GetCurrentRendererId() == "HdMoonrayRendererPlugin"
engine.SetCameraPath(cam.GetPath())
engine.SetRenderViewport((0, 0, 128, 128))
params = UsdImagingGL.RenderParams()
params.enableSceneLights = True
params.enableSceneMaterials = True
params.colorCorrectionMode = "disabled"
root = stage.GetPseudoRoot()
def render(label):
    deadline = time.monotonic() + 40
    while time.monotonic() < deadline:
        engine.Render(root, params)
        app.processEvents()
        if engine.IsConverged():
            print(label, "converged", flush=True)
            return
        time.sleep(.05)
    raise RuntimeError(label + " timed out")
engine.Render(root, params)
if engine.IsStopRendererSupported():
    engine.StopRenderer()
    print("stop during render requested", flush=True)
render("create")
for key, value in [("enableOIDN", True), ("enableDenoise", True),
                   ("enableMotionBlur", True), ("enableDenoise", False)]:
    engine.SetRendererSetting(key, value)
    print("setting", key, engine.GetRendererSetting(key), flush=True)
    render("setting " + key)
lights = [p for p in stage.Traverse() if p.HasAPI(UsdLux.LightAPI)]
meshes = [p for p in stage.Traverse() if p.IsA(UsdGeom.Mesh) or p.IsA(UsdGeom.Sphere)]
assert meshes, "no geometry"
if lights:
    light = UsdLux.LightAPI(lights[0])
    attr = light.GetIntensityAttr()
    value = attr.Get() or 1.0
    attr.Set(value * 1.2)
render("edit")
if lights:
    path = lights[0].GetPath()
    stage.RemovePrim(path)
    render("remove light")
    stage.GetRootLayer().Reload()
    render("reset")
print("stop supported", engine.IsStopRendererSupported(), flush=True)
if engine.IsStopRendererSupported():
    engine.StopRenderer()
    render("restart after stop")
del engine
ctx.doneCurrent()
