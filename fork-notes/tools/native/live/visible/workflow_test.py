"""An artist session in a visible Houdini: load the showcase, edit looks and fog, use every light filter,
convert textures, render to disk, save and quit. Started by workflow.sh through uiready.py."""
import os
from pathlib import Path
import time
import traceback

import hou
import numpy as np
from PySide6 import QtCore, QtGui, QtWidgets

RUN = Path(os.environ['WORKFLOW_RUN'])
LIMIT = float(os.environ.get('WORKFLOW_MAX', 300))
START = time.monotonic()
LOG = (RUN / 'result.tsv').open('w', buffering=1)
STEP, NEXT = None, 0.0


def record(status, check, *details):
    LOG.write('%.1f\t%s\t%s\t%s\n' % (time.monotonic() - START, status, check,
                                      ' '.join(map(str, details)).replace('\n', ' | ')))


def grab(viewer, name=None):
    window, pane = viewer.qtParentWindow(), viewer.qtScreenGeometry()
    inner = pane.adjusted(round(pane.width() * .16), round(pane.height() * .2),
                          -round(pane.width() * .16), -round(pane.height() * .24))
    rect = QtCore.QRect(window.mapFromGlobal(inner.topLeft()), inner.size())
    picture = window.windowHandle().screen().grabWindow(int(window.winId()), *rect.getRect()).toImage()
    if name:
        picture.save(str(RUN / (name + '.jpg')), 'JPEG', 90)
    image = picture.scaled(160, 90, QtCore.Qt.AspectRatioMode.IgnoreAspectRatio,
                           QtCore.Qt.TransformationMode.SmoothTransformation)
    image = image.convertToFormat(QtGui.QImage.Format.Format_RGB888)
    data = np.frombuffer(image.constBits(), dtype=np.uint8).reshape(90, image.bytesPerLine())
    return data[:, :480].reshape(9, 10, 16, 10, 3).mean(axis=(1, 3))


def delta(a, b):
    return float(np.abs(a - b).max(axis=2).mean())


def settle(viewer, seconds=20):
    """Wait until two pictures in a row look the same."""
    last, until = grab(viewer), time.monotonic() + seconds
    yield 1.5
    while time.monotonic() < until:
        now = grab(viewer)
        if delta(last, now) < .6:
            break
        last = now
        yield 1.0


def covered(viewer):
    """macOS stops drawing a window that others cover, and then no picture means anything."""
    return not viewer.qtParentWindow().window().windowHandle().isExposed()


def change(viewer, name, action, smallest=.25, expected=None, extra=0):
    before = grab(viewer)
    try:
        start = time.monotonic()
        action()
        took = time.monotonic() - start
        yield 1.0
        yield from settle(viewer)
        yield extra
        after = grab(viewer, name)
        if covered(viewer):
            return record('FAIL', name, 'other windows cover Houdini, not judged')
        if expected is None:
            good, text = delta(before, after) >= smallest, 'change %.2f' % delta(before, after)
        else:
            good, text = delta(expected, after) < 2.0, 'difference to the start %.2f' % delta(expected, after)
        record('PASS' if good else 'FAIL', name, text, 'call %.2f s' % took)
    except Exception as error:
        record('FAIL', name, type(error).__name__, error)


def session():
    # A dialog would stop the test, so write it down instead
    hou.ui.displayMessage = lambda text, *a, **k: record('INFO', 'dialog', text) or 0
    hou.hipFile.load(os.environ['WORKFLOW_HIP'], suppress_save_prompt=True, ignore_load_warnings=True)
    stage = hou.node('/stage')
    sheet, hall = stage.node('RENDER_MATERIALS'), stage.node('RENDER_ATMOSPHERE')
    errors = [(node.path(), node.errors()) for node in stage.children() if node.errors()]
    record('FAIL' if errors else 'PASS', 'load', errors or hou.applicationVersionString())
    viewer = hou.ui.paneTabOfType(hou.paneTabType.SceneViewer)
    for widget in QtWidgets.QApplication.topLevelWidgets():
        if widget.isVisible() and 'Start Here' in widget.windowTitle():
            widget.close()
    viewer.setIsCurrentTab()
    viewer.setPwd(stage)
    viewer.setViewportLayout(hou.geometryViewportLayout.Single)
    viewer.qtParentWindow().window().raise_()
    viewer.qtParentWindow().window().activateWindow()
    for node in (sheet, hall):
        node.parm('execution_mode').set(os.environ['WORKFLOW_MODE'])
    sheet.setDisplayFlag(True)
    yield 1.0
    viewer.curViewport().setCamera('/cameras/materials')
    names = viewer.hydraRenderers()
    record('PASS' if 'Moonray (Direct)' in names else 'FAIL', 'renderers', names)
    yield 3.0
    stock = grab(viewer, 'before')
    asked = time.monotonic()
    viewer.setHydraRenderer('Moonray (Direct)')
    returned = time.monotonic() - asked
    # MoonRay writes this when it hands over a picture
    log = Path(os.environ['HDM_LOG_FILE'])
    while not (log.is_file() and 'EndResolve' in log.read_text()) and time.monotonic() - asked < 60:
        yield .25
    waited = time.monotonic() - asked
    record('PASS' if waited < 60 else 'FAIL', 'first picture', 'after %.1f s, call %.1f s' % (waited, returned))
    yield from settle(viewer, 40)
    first = grab(viewer, 'materials')
    record('PASS' if delta(stock, first) > 2 else 'FAIL', 'direct', 'change %.1f' % delta(stock, first))

    if os.environ.get('WORKFLOW_ONLY') == 'start':
        return record('FINISHED', 'start only')

    library = stage.node('new_materials')
    control = library.node('graphite/texture_controls')

    def look(key):
        control.parm('look_material').set(key)
        control.parm('look_material').pressButton()

    yield from change(viewer, 'look_candy', lambda: look('candy_layers'))
    yield from change(viewer, 'layer_absorption',
                      lambda: control.parmTuple('moonray_layer_1_absorption').set((1e-6, 1e-6, .3)))
    yield from change(viewer, 'look_back', lambda: look('graphite'), expected=first)

    viewer.setCurrentNode(hall)
    yield from change(viewer, 'atmosphere', lambda: (
        hall.setDisplayFlag(True), viewer.curViewport().setCamera('/cameras/hall')), smallest=2, extra=8)
    fog, doors = stage.node('atmosphere'), stage.node('barn_doors')
    yield 8.0
    base = grab(viewer, 'atmosphere_done')
    yield from change(viewer, 'fog_thicker', lambda: fog.parm('visibility').set(8), smallest=1)
    yield from change(viewer, 'fog_noise', lambda: (fog.parm('visibility').set(15), fog.parm('noise').set(1)))
    yield from change(viewer, 'fog_restored', lambda: (fog.parm('visibility').set(40), fog.parm('noise').set(0)),
                      expected=base, extra=6)
    for node, state in ((fog, 'moonray_lop_atmosphere'), (doors, 'moonray_lop_lightfilter')):
        node.setCurrent(True, True)
        viewer.enterCurrentNodeState()
        yield 1.0
        record('PASS' if viewer.currentState() == state else 'FAIL', 'handles', viewer.currentState())
        if node == fog:
            fog.parm('noise').set(1)
            yield 1.5
            grab(viewer, 'fog_handles')
            fog.parm('noise').set(0)
    viewer.enterViewState()
    yield from change(viewer, 'fog_box', lambda: fog.parm('sz').set(6))
    fog.parm('sz').set(34)

    for key in doors.parm('filter').menuItems():
        doors.parm('filter').set(key)
        yield .8
        record('FAIL' if doors.errors() or hall.errors() else 'PASS', 'filter ' + key, doors.errors())
    yield from change(viewer, 'filter_barn_doors', lambda: doors.parm('filter').set('BarnDoorLightFilter'), smallest=0)

    tools = [tool.label() for tool in hou.shelves.tools().values() if 'moonray' in (tool.name() + tool.label()).lower()]
    record('PASS' if 'MoonRay Atmosphere' in tools else 'FAIL', 'tab menu', len(tools), 'MoonRay tools',
           sorted({name for name in tools if 'Light Filter' in name}))

    builder = stage.createNode('automated_texture_builder')
    builder.parm('texture_workflow').set('generate_tx')
    builder.parm('texture_folder').set(os.environ['WORKFLOW_TEXTURES'])
    builder.parm('builder_profile').set('moonray')
    builder.parm('run_all').pressButton()
    made = []
    for _ in range(40):
        yield 1.0
        made = [node for node in hou.node('/stage').allSubChildren()
                if node.name() == 'texture_controls' and 'new_materials' not in node.path()]
        if made:
            break
    textures = sorted(path.name for path in Path(os.environ['WORKFLOW_TEXTURES']).glob('tx/*.tx'))
    offered = made and 'car_paint_flakes' in made[0].parm('look_material').menuItems()
    record('PASS' if made and textures and offered else 'FAIL', 'texture builder',
           [node.path() for node in made], textures, 'new looks', offered)

    viewer.setHydraRenderer('Houdini VK')
    yield 1.0
    sheet.parm('picture').set(str(RUN / 'disk.exr'))
    sheet.parmTuple('resolution').set((480, 270))
    sheet.parm('pixel_samples').set(2)
    sheet.parm('wait').set(1)
    sheet.parm('execute').pressButton()
    record('PASS' if (RUN / 'disk.exr').is_file() else 'FAIL', 'render to disk', sheet.node('render').errors())
    hou.hipFile.save(str(RUN / 'saved.hip'))
    viewer.setHydraRenderer('Moonray (Direct)')
    yield 4.0
    record('FINISHED', 'quit with Direct open')


def tick():
    global NEXT
    if time.monotonic() < NEXT:
        return
    hou.ui.removeEventLoopCallback(tick)
    try:
        if time.monotonic() - START > LIMIT:
            record('FAIL', 'time limit')
        else:
            NEXT = time.monotonic() + next(STEP)
            hou.ui.addEventLoopCallback(tick)
            return
    except StopIteration:
        pass
    except Exception:
        record('FAIL', 'driver', traceback.format_exc())
    hou.ui.postEventCallback(lambda: hou.exit(suppress_save_prompt=True))


def start():
    global STEP
    STEP = session()
    hou.ui.addEventLoopCallback(tick)
