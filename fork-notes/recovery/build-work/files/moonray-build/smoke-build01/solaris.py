"""Cook a real Solaris File LOP and render its stage with the staged delegate."""
from pathlib import Path
import os
import sys

import hou
from pxr import Plug, Usd, UsdAppUtils, UsdGeom

scene, image = sys.argv[1:]
prefix = Path(os.environ["MOONRAY_INSTALL_DIR"]).resolve()
print("Houdini", hou.applicationVersionString(), "license", hou.licenseCategory(), flush=True)
plugin = Plug.Registry().GetPluginWithName("hd_moonray")
if not plugin or not Path(plugin.path).resolve().is_relative_to(prefix):
    raise RuntimeError(f"Expected staged hd_moonray under {prefix}, got {plugin and plugin.path}")
print("Loaded from", plugin.path, flush=True)
if not plugin.Load():
    raise RuntimeError("Houdini failed to load staged hd_moonray")
stage_context = hou.node("/stage")
if not stage_context:
    raise RuntimeError("No Solaris stage context")
node = stage_context.createNode("sublayer", "moonray_smoke")
parm = node.parm("filepath1") or node.parm("filepath") or node.parm("file")
if not parm:
    raise RuntimeError(f"Sublayer LOP parameters: {[p.name() for p in node.parms()]}")
parm.set(scene)
stage = node.stage()
camera = UsdGeom.Camera(stage.GetPrimAtPath("/shot_cam"))
if not camera:
    raise RuntimeError("Cooked Solaris stage has no /shot_cam")
renderer = "HdMoonrayRendererPlugin"
recorder = UsdAppUtils.FrameRecorder(renderer, False)
if recorder.GetCurrentRendererId() != renderer:
    raise RuntimeError("FrameRecorder selected another delegate")
recorder.SetImageWidth(256)
recorder.SetCameraLightEnabled(False)
recorder.SetColorCorrectionMode("disabled")
if not recorder.Record(stage, camera, Usd.TimeCode.Default(), image) or not Path(image).stat().st_size:
    raise RuntimeError("Solaris stage render failed")
print("Solaris render", image, flush=True)
