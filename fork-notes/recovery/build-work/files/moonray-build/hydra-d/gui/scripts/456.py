import hou
if hou.isUIAvailable():
    import os, time, hashlib, traceback
    from pathlib import Path
    from PySide6 import QtCore
    root = Path(os.environ["MOONRAY_HYDRA_D"])
    def log(msg):
        with (root / "gui.log").open("a") as f:
            print(f"{time.monotonic():.3f} {msg}", file=f, flush=True)
    state = {}
    def guarded(fn):
        def run():
            try:
                fn()
            except Exception:
                log(traceback.format_exc())
        return run
    def later(ms, fn):
        QtCore.QTimer.singleShot(ms, guarded(fn))
    def picture(name):
        window = hou.qt.mainWindow()
        pix = window.screen().grabWindow(window.winId())
        pix.save(str(root / (name + ".png")))
        image = pix.toImage()
        w, h = image.width(), image.height()
        image = image.copy(int(w*.10), int(h*.20), int(w*.52), int(h*.60))
        return hashlib.sha256(bytes(image.constBits())).hexdigest()
    def setup():
        stage = hou.node("/stage")
        source = stage.createNode("sublayer", "probe_source")
        parm = source.parm("filepath1") or source.parm("filepath") or source.parm("file")
        parm.set(os.environ["MOONRAY_HYDRA_SCENE"])
        light = stage.createNode("light", "probe_light")
        light.setInput(0, source)
        light.setDisplayFlag(True)
        intensity = next(p for p in light.parms() if p.name().startswith("xn__inputsintensity_") and not p.name().endswith("control_jeb"))
        intensity.set(1000)
        viewer = hou.ui.paneTabOfType(hou.paneTabType.SceneViewer)
        viewer.setPwd(stage)
        viewer.setHydraRenderer("Moonray")
        log("renderer " + viewer.currentHydraRenderer())
        state.update(viewer=viewer, intensity=intensity)
        later(8000, baseline)
    def baseline():
        state["baseline"] = picture("gui-before")
        state["start"] = time.monotonic()
        state["intensity"].set(4000)
        log("LOP intensity edited")
        later(100, observe)
    def observe():
        digest = picture("gui-after")
        elapsed = time.monotonic() - state["start"]
        if digest != state["baseline"]:
            log(f"first changed central pixels after {elapsed:.3f}s (may include progressive rendering)")
            viewer = state["viewer"]
            old = viewer.currentHydraRenderer()
            viewer.setHydraRenderer("Houdini GL")
            log("switched away " + viewer.currentHydraRenderer())
            later(2000, lambda: switch_back(old))
        elif elapsed < 30:
            later(100, observe)
        else:
            log("no pixel change within 30 seconds")
    def switch_back(old):
        state["viewer"].setHydraRenderer(old)
        log("switched back " + state["viewer"].currentHydraRenderer())
        later(5000, lambda: picture("gui-return"))
    later(2500, setup)
