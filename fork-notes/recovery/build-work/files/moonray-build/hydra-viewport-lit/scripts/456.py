import hou
if hou.isUIAvailable():
    from pathlib import Path
    from PySide6 import QtCore
    import os
    import time
    import traceback

    root = Path(os.environ["MOONRAY_PANEL_PROBE"])
    labels = ('baseline', 'light', 'material', 'instance')
    state = {}

    def record(text):
        with (root / 'viewport.txt').open('a') as f:
            print(text, file=f, flush=True)

    def after(ms, callback):
        def run():
            try:
                callback()
            except Exception:
                record(traceback.format_exc())
        QtCore.QTimer.singleShot(ms, run)

    def snapshot(name=None):
        window = hou.qt.mainWindow()
        pix = window.screen().grabWindow(window.winId())
        if name:
            pix.scaledToWidth(1350, QtCore.Qt.TransformationMode.SmoothTransformation).save(str(root / f'{name}.jpg'), quality=85)
        img = pix.toImage()
        view = img.copy(img.width()//10, img.height()//5, img.width()//2, img.height()//2).scaled(60, 45)
        return tuple(v for y in range(view.height()) for x in range(view.width())
                     for v in view.pixelColor(x, y).getRgb()[:3])

    def distance(a, b):
        return sum(abs(x-y) for x,y in zip(a,b)) / (255*len(a))

    def apply(i):
        if i >= len(labels):
            hou.undos.performUndo()
            record('undo command applied')
            after(2000, pause)
            return
        before = snapshot()
        start = time.monotonic()
        with hou.undos.group('Hydra '+labels[i]):
            state['edit'].parm('edit_step').set(i)
            if i == 9:
                hou.setFrame(2)
        def observe():
            error = distance(before, snapshot())
            elapsed = time.monotonic()-start
            if error >= 0.008 or elapsed > 7:
                record(f'{labels[i]}\t{elapsed:.3f}s\tdisplay delta {error:.5f}\t{state["viewer"].currentHydraRenderer()}')
                after(1350, lambda: save_and_advance(i))
            else:
                after(120, observe)
        after(180, observe)

    def save_and_advance(i):
        snapshot(labels[i])
        apply(i+1)

    def pause():
        viewer = state['viewer']
        viewer.setRendererPaused(True)
        after(650, check_pause)

    def check_pause():
        record('paused '+str(state['viewer'].isRendererPaused()))
        resume()

    def resume():
        viewer = state['viewer']
        viewer.setRendererPaused(False)
        after(650, check_resume)

    def check_resume():
        viewer=state['viewer']
        record('resumed '+str(not viewer.isRendererPaused()))
        viewer.restartRenderer()
        record('restart invoked')
        after(1600, switch)

    def switch():
        viewer = state['viewer']
        viewport = viewer.curViewport()
        record('viewport APIs '+str([x for x in dir(viewer) if 'pause' in x.lower() or 'render' in x.lower()]))
        snapshot('undo')
        viewer.setHydraRenderer(state['fallback'])
        record('switched away '+viewer.currentHydraRenderer())
        after(600, restore)

    def restore():
        viewer = state['viewer']
        viewer.setHydraRenderer(state['moonray'])
        record('switched back '+viewer.currentHydraRenderer())
        after(2500, finish)

    def finish():
        snapshot('renderer-restored')
        record('finished')

    def setup():
        from pxr import Plug
        plugin = Plug.Registry().GetPluginWithName('hd_moonray')
        assert plugin and '/moonray-build/install/' in plugin.path, plugin
        scene = hou.node('/stage')
        source = scene.createNode('sublayer','viewport_fixture')
        source.parm('filepath1').set(str(root.parent/'src/testdata/sphere.usd'))
        edit = scene.createNode('pythonscript','live_edits')
        edit.setInput(0,source)
        edit.addSpareParmTuple(hou.IntParmTemplate('edit_step','Edit Step',1))
        edit.parm('python').set((root/'edits.py').read_text())
        edit.setDisplayFlag(True)
        assert not edit.errors(), edit.errors()
        viewer = hou.ui.paneTabOfType(hou.paneTabType.SceneViewer)
        viewer.setPwd(scene)
        available = viewer.hydraRenderers()
        record('available '+str(available))
        moonray = next(n for n in available if n.casefold() == 'moonray')
        fallback = viewer.currentHydraRenderer()
        if fallback == moonray:
            fallback = next(n for n in available if n.startswith('Houdini'))
        viewer.setHydraRenderer(moonray)
        assert viewer.currentHydraRenderer() == moonray, viewer.currentHydraRenderer()
        record('selected '+moonray+' from '+plugin.path)
        viewport = viewer.curViewport()
        try:
            viewport.setCamera('/shot_cam')
        except TypeError as error:
            record('camera path switch '+str(error))
            viewport.homeAll()
        state.update(edit=edit,viewer=viewer,moonray=moonray,fallback=fallback)
        def baseline():
            snapshot('baseline')
            apply(1)
        after(14500,baseline)

    after(1800,setup)
