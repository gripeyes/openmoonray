"""Run visible operations on a scratch copy of the real Veiled Face working HIP."""
import os
from pathlib import Path
import subprocess
import time
import traceback

import hou
import numpy as np
from pxr import Plug, Sdf, UsdGeom, UsdShade
from PySide6 import QtCore, QtGui, QtWidgets

RUN = Path(os.environ['VIS52_RUN'])
DRIVER = Path(os.environ['VIS52_DRIVER'])
IS_ARRAS = os.environ['VIS52_SURFACE'] == 'arras'
MODE = os.environ['VIS52_EXEC']
LIMIT = float(os.environ['VIS52_MAX'])
START = time.monotonic()
CAMERA = '/cameras/veiled_face'
MIN_SCENE_CONTRAST = 4
MATERIAL = '/materials/VeiledFaceEnhanced'
SCULPT = '/sopcreate1/sculpt'
FILTER = '/lights/VisibleTestIntensity'
SPHERE = '/VisibleTestSphere'
CONTROLS = ('material', 'zoom', 'relief', 'texture', 'filter', 'geometry', 'hide')
LOG = (RUN / 'result.tsv').open('w', buffering=1)
LOG.write('seconds\tstatus\tcheck\tdetails\n')
STEP = None
NEXT = 0.0
LAST_TICK = START
GAP = 0.0


def record(status, check, *details):
    outcome = ' '.join(map(str, details)).replace('\t', ' ').replace('\n', ' | ')
    LOG.write(f'{time.monotonic() - START:.2f}\t{status}\t{check}\t{outcome}\n')


def workers():
    result = subprocess.run(
        ['pgrep', '-P', str(os.getpid()), '-x', 'execComp'],
        capture_output=True, text=True, timeout=2
    )
    if result.returncode not in (0, 1):
        raise RuntimeError(f'Cannot query Arras children, pgrep exited {result.returncode}')
    return {int(line) for line in result.stdout.splitlines() if line.isdigit()}


def surviving_workers(pids):
    # A worker may have been reparented while shutting down.
    live = set()
    for pid in pids:
        result = subprocess.run(['ps', '-p', str(pid), '-o', 'comm='],
                                capture_output=True, text=True, timeout=2)
        if result.returncode == 1 and not result.stdout.strip() and not result.stderr.strip():
            continue
        if result.returncode != 0:
            raise RuntimeError(f'Cannot verify worker {pid}')
        if Path(result.stdout.strip()).name == 'execComp':
            live.add(pid)
    return live


def capture(viewer, name=None):
    """Capture the interior of the isolated camera viewport in Qt logical coordinates."""
    window = viewer.qtParentWindow()
    viewport = viewer.curViewport()
    handle = window.windowHandle()
    if not (window.isVisible() and handle and handle.isExposed() and viewport.isVisible()):
        raise RuntimeError('The Houdini viewport is not exposed')
    if viewer.viewportLayout() != hou.geometryViewportLayout.Single:
        raise RuntimeError('The Scene Viewer must show one viewport')
    if QtWidgets.QApplication.applicationState() != QtCore.Qt.ApplicationState.ApplicationActive:
        if name:
            record('INFO', 'exposed-window-in-background', name)
    pane = viewer.qtScreenGeometry()
    # Trim HUDs, camera bars, guides and pane edges in screen coordinates.
    horizontal = round(pane.width() * .16)
    interior = pane.adjusted(horizontal, round(pane.height() * .20),
                             -horizontal, -round(pane.height() * .24))
    if interior.width() < 240 or interior.height() < 180:
        raise RuntimeError(f'No visible Scene Viewer interior in {pane}')
    display = handle.screen()
    rect = QtCore.QRect(window.mapFromGlobal(interior.topLeft()), interior.size())
    if not display.geometry().contains(interior) or not window.rect().contains(rect):
        raise RuntimeError(f'Viewport interior is partly outside the window or screen: {interior}')
    # QScreen expects logical units here and handles device-pixel scaling itself.
    picture = display.grabWindow(int(window.winId()), *rect.getRect()).toImage()
    if picture.isNull():
        raise RuntimeError(f'Empty viewport capture for {rect}')
    if name and not picture.save(str(RUN / f'{name}.jpg'), 'JPEG', 88):
        raise RuntimeError(f'Could not save viewport capture {name}')
    image = picture.scaled(160, 120, QtCore.Qt.AspectRatioMode.IgnoreAspectRatio,
                           QtCore.Qt.TransformationMode.SmoothTransformation)
    image = image.convertToFormat(QtGui.QImage.Format.Format_RGB888)
    rgb = np.frombuffer(image.constBits(), dtype=np.uint8).reshape(image.height(), image.bytesPerLine())
    return rgb[:, :image.width() * 3].reshape(120, 160, 3).astype(np.int16)


def difference(a, b):
    # Compare block means so that progressive grain alone cannot pass.
    def blocks(image):
        return image[:,20:140].reshape(20,6,20,6,3).mean(axis=(1,3))
    delta = np.abs(blocks(a) - blocks(b))
    return float(delta.mean())


def content(image):
    # Broad luminance structure rejects flat black or white frames and isolated HUD pixels.
    luma = image @ np.array([.2126, .7152, .0722])
    tiles = luma[:,20:140].reshape(12, 10, 12, 10).mean(axis=(1, 3))
    return float(np.percentile(tiles, 90) - np.percentile(tiles, 10))


def wait_picture(viewer, until, ref=None, expected=None, threshold=1.2,
                 *, settle=None):
    """Wait for qualifying frames, optionally requiring successive low-drift captures."""
    streak = 0
    previous = None
    while time.monotonic() < until:
        yield .85 if settle is not None else .45
        if MODE == 'metal' and settle is not None and ref is not None:
            output = (RUN / 'console.log').read_text(errors='replace')
            if 'Native Metal cannot draw' in output:
                raise RuntimeError('Renderer rejected Metal')
            if not IS_ARRAS and 'Native Metal pass complete:' not in output:
                continue
        # macOS may temporarily obscure the new window during desktop transitions.
        handle = viewer.qtParentWindow().windowHandle()
        if not (handle and handle.isExposed() and viewer.curViewport().isVisible()):
            previous, streak = None, 0
            continue
        latest = capture(viewer)
        enough = content(latest) >= MIN_SCENE_CONTRAST
        if ref is not None:
            enough &= difference(ref, latest) >= threshold
        if expected is not None:
            enough &= difference(expected, latest) <= threshold
        if settle is not None:
            enough &= previous is not None and difference(previous, latest) <= settle
        previous = latest
        streak = streak + 1 if enough else 0
        if streak >= (3 if settle is not None else 2):
            return True
    return False


def stage_assertion(node, parm, value):
    stage = node.stage()
    if node.errors():
        raise RuntimeError(node.errors())
    camera = UsdGeom.Camera(stage.GetPrimAtPath(CAMERA))
    surface = UsdShade.Shader(stage.GetPrimAtPath(MATERIAL + '/DwaBase'))
    image = UsdShade.Shader(stage.GetPrimAtPath(MATERIAL + '/Albedo'))
    displacement = UsdShade.Shader(stage.GetPrimAtPath(MATERIAL + '/Displacement'))
    if parm == 'material':
        cloth = stage.GetPrimAtPath('/sopcreate1/cloth')
        mat, _ = UsdShade.MaterialBindingAPI(cloth).ComputeBoundMaterial(materialPurpose=UsdShade.Tokens.full)
        diagnostic = bool(mat) and str(mat.GetPath()) == '/materials/Batch52Diagnostic'
        return diagnostic == bool(value) and surface.GetInput('albedo').HasConnectedSource() == (value == 0)
    if parm == 'zoom':
        return camera.GetFocalLengthAttr().Get() == (60 if value else 46)
    if parm == 'relief':
        return abs(displacement.GetInput('height_multiplier').Get() - (.024 if value else .006)) < 1e-6
    if parm == 'texture':
        authored = image.GetInput('texture').Get().path
        return authored == os.environ['VIS52_TEXTURE'] if value else '<UDIM>' in authored
    if parm == 'filter':
        prim = stage.GetPrimAtPath(FILTER)
        return bool(prim) and prim.GetAttribute('inputs:exposure').Get() == (-8 if value == 1 else 2) if value else not prim
    if parm == 'geometry':
        prim = stage.GetPrimAtPath(SPHERE)
        return bool(prim) and prim.GetAttribute('test:offset').Get() == (-.115 if value == 1 else .115) if value else not prim
    if parm == 'hide':
        return stage.GetPrimAtPath(SCULPT).IsActive() == (value == 0)
    raise ValueError(parm)


def operation(viewer, name, apply, *, ref=None, expected=None, threshold=1.2, timeout=12,
              verify=None):
    global GAP
    GAP = 0
    start = time.monotonic()
    record('BEGIN', name)
    try:
        if ref is None:
            ref = capture(viewer)
        t = time.monotonic()
        apply()
        hou.ui.triggerUpdate()
        viewer.curViewport().draw()
        call = time.monotonic() - t
        stable = yield from wait_picture(viewer, start + timeout, ref=ref if expected is None else None,
                                         expected=expected, threshold=threshold,
                                         settle=1.0 if name in ('material_edit', 'redo', 'resume_catches_up', 'geometry_create', 'geometry_edit') else None)
        latest = capture(viewer, name)
        distance = difference(ref, latest) if expected is None else difference(expected, latest)
        if expected is not None and difference(expected, ref) < threshold:
            record('BLOCKED', name, 'no distinct preceding image')
            return None
        picture_ok = stable and content(latest) >= MIN_SCENE_CONTRAST and (
            distance >= threshold if expected is None else distance <= threshold
        )
        state_ok = verify is None or bool(verify())
        record('PASS' if picture_ok and state_ok else 'FAIL', name,
               f'visual={picture_ok} stage={state_ok} delta={distance:.2f}',
               f'threshold={threshold:.2f} {time.monotonic()-start:.2f}s',
               f'call={call:.3f}s ui_gap={GAP:.3f}s')
        return latest if picture_ok and state_ok else None
    except Exception as exc:
        record('FAIL', name, type(exc).__name__, exc)
        return None


def set_control(node, name, value, undo_label=None):
    if undo_label:
        with hou.undos.group(undo_label):
            node.parm(name).set(value)
    else:
        node.parm(name).set(value)


def test():
    try:
        hou.hipFile.load(str(RUN / 'veiled.hiplc'), suppress_save_prompt=True, ignore_load_warnings=True)
    except hou.LoadWarning as warning:
        record('INFO', 'load-warning', warning)
    hou.setFrame(32)
    source = hou.node('/stage/active_moonray_settings')
    if not source:
        raise RuntimeError('Copied HIP does not contain active_moonray_settings')
    stage = source.stage()
    if source.errors() or UsdGeom.GetStageMetersPerUnit(stage) != 1:
        raise RuntimeError(f'Unexpected source scene {source.errors()}')
    material = UsdShade.Material(stage.GetPrimAtPath(MATERIAL))
    if not (material and material.GetSurfaceOutput('moonray').HasConnectedSource()
            and material.GetDisplacementOutput('moonray').HasConnectedSource()):
        raise RuntimeError('Native Veiled Face surface/displacement terminals missing')
    usd_assets = [attr.Get() for prim in material.GetPrim().GetChildren() for attr in prim.GetAttributes()
                  if attr.GetTypeName() == Sdf.ValueTypeNames.Asset and attr.HasAuthoredValueOpinion()]
    udims = [asset.path for asset in usd_assets if asset and '<UDIM>' in asset.path]
    missing = [path for path in udims for tile in ('1001', '1002')
               if not Path(path.replace('<UDIM>', tile)).is_file()]
    if not udims or missing:
        raise RuntimeError(f'Veiled Face UDIMs missing: {missing}')
    record('PASS', 'source-scene', f'{len(udims)} UDIM inputs resolved for both tiles at frame 32')
    if not Path(os.environ['VIS52_TEXTURE']).is_file():
        raise RuntimeError('Missing tiled checker')
    with hou.undos.disabler():
        node = source.parent().createNode('pythonscript', 'batch52_visible')
        node.setInput(0, source)
        for key in CONTROLS:
            node.addSpareParmTuple(hou.IntParmTemplate(key, key.title(), 1))
        node.parm('python').set((DRIVER / 'edit_lop.py').read_text())
        node.setDisplayFlag(True)
        node.stage()
    if node.errors():
        raise RuntimeError(node.errors())
    viewer = hou.ui.paneTabOfType(hou.paneTabType.SceneViewer)
    if viewer is None:
        raise RuntimeError('No Scene Viewer')
    viewer.setIsCurrentTab()
    viewer.setPwd(source.parent())
    viewer.setCurrentNode(node)
    node.setDisplayFlag(True)
    hou.setUpdateMode(hou.updateMode.AutoUpdate)
    record('INFO', 'display', viewer.currentNode().path(), node.isDisplayFlagSet())
    window = viewer.qtParentWindow()
    window.raise_()
    window.activateWindow()
    for widget in QtWidgets.QApplication.topLevelWidgets():
        if widget.isVisible() and 'Start Here' in widget.windowTitle():
            widget.close()
    viewer.setViewportLayout(hou.geometryViewportLayout.Single)
    yield 1.0
    viewport = viewer.curViewport()
    viewport.setCamera(CAMERA)
    if viewport.cameraPath() != CAMERA:
        raise RuntimeError(f'The single viewport did not bind {CAMERA}')
    available = viewer.hydraRenderers()
    selected = 'Moonray' if IS_ARRAS else 'Moonray (Direct)'
    if selected not in available or 'Houdini VK' not in available:
        raise RuntimeError(f'Renderer unavailable: {available}')
    plugin_name = 'hd_moonray' if IS_ARRAS else 'hd_moonray_debug'
    plugin = Plug.Registry().GetPluginWithName(plugin_name)
    install = Path(os.environ['MOONRAY_INSTALL_DIR']).resolve()
    if not plugin or not Path(plugin.path).resolve().is_relative_to(install):
        raise RuntimeError(f'{plugin_name} did not resolve from the staged prefix: {plugin}')
    record('PASS', 'staged-delegate', plugin.path, selected, MODE)
    viewer.setHydraRenderer('Houdini VK')
    viewer.setIsCurrentTab()
    window.raise_()
    window.activateWindow()
    window.windowHandle().requestActivate()
    yield 1
    record('INFO', 'exposure', window.isVisible(), window.windowHandle().isExposed(),
           viewport.isVisible(), viewer.isCurrentTab())
    if not (yield from wait_picture(viewer, time.monotonic() + 30, settle=.8)):
        capture(viewer, 'stock_unready')
        raise RuntimeError('The stock camera viewport did not settle with visible scene content')
    stock = capture(viewer, 'stock_baseline')
    start = time.monotonic()
    viewer.setHydraRenderer(selected)
    if os.environ.get('VIS52_STACK') == '1':
        yield 6
        pids = workers() if IS_ARRAS else {os.getpid()}
        if len(pids) == 1:
            subprocess.Popen(['/usr/bin/sample', str(next(iter(pids))), '1', '10', '-file', str(RUN / 'mode-sample.txt')])
    ready = yield from wait_picture(viewer, start + 75, ref=stock, threshold=4, settle=.8)
    if not ready:
        capture(viewer, 'moonray_unready')
        raise RuntimeError('The selected delegate did not settle with distinct camera scene content')
    if MODE == 'metal':
        log = (RUN / 'console.log').read_text(errors='replace')
        if 'Native Metal cannot draw' in log or 'Native Metal stopped' in log:
            raise RuntimeError('Metal refused the scene during startup')
    reference = capture(viewer, 'moonray_baseline')
    yield .9
    baseline = capture(viewer, 'moonray_stable')
    noise = difference(reference, baseline)
    if (viewer.currentHydraRenderer() != selected or viewer.curViewport().cameraPath() != CAMERA
            or content(baseline) < MIN_SCENE_CONTRAST or difference(stock, baseline) < 4 or noise > 2.5):
        raise RuntimeError(f'The selected delegate lost the stable camera image (drift={noise:.2f})')
    record('PASS', 'visible-baseline', f'change={difference(stock, baseline):.2f} drift={noise:.2f}',
           f'first={time.monotonic()-start:.2f}s workers={sorted(workers())}')
    initial_workers = workers()
    if IS_ARRAS:
        record('PASS' if initial_workers else 'FAIL', 'arras-worker', sorted(initial_workers))
    change_floor = max(1.2, 2.0 * noise)
    reset_ceiling = max(2.2, 2.5 * noise)

    def edit(key, value, title, *, expected=None, threshold=None, undo_label=None):
        return operation(viewer, title, lambda: set_control(node, key, value, undo_label),
                         expected=expected, threshold=threshold or (change_floor if expected is None else reset_ceiling),
                         verify=lambda: stage_assertion(node, key, value))

    modified = yield from edit('material', 1, 'material_edit', threshold=5, undo_label='Batch 52 material color')
    if modified is not None:
        yield from operation(viewer, 'undo', hou.undos.performUndo, expected=baseline, threshold=reset_ceiling,
                             verify=lambda: stage_assertion(node, 'material', 0))
        yield from operation(viewer, 'redo', hou.undos.performRedo, expected=modified, threshold=reset_ceiling,
                             verify=lambda: stage_assertion(node, 'material', 1))
    else:
        record('BLOCKED', 'undo-redo', 'material capture unavailable')
    yield from edit('material', 0, 'material_reset', expected=baseline)
    if os.environ.get('VIS52_SMOKE') == '1':
        record('INFO', 'mode-smoke', 'skip additional scene and viewport edits')
    else:
        for key, title in (('zoom', 'camera_focal_length'), ('texture', 'texture_path'), ('relief', 'displacement')):
            yield from edit(key, 1, title)
            yield from edit(key, 0, title + '_reset', expected=baseline)
        for key, title in (('filter', 'light_filter'), ('geometry', 'geometry')):
            yield from edit(key, 1, title + '_create')
            yield from edit(key, 2, title + '_edit')
            yield from edit(key, 0, title + '_delete', expected=baseline)
        yield from edit('hide', 1, 'sculpt_remove')
        yield from edit('hide', 0, 'sculpt_restore', expected=baseline)

        def alternate_view():
            viewport.setCamera(None)
            viewport.frameAll()

        yield from operation(viewer, 'viewport_frame_all', alternate_view, threshold=change_floor)
        yield from operation(viewer, 'viewport_camera_restore', lambda: viewport.setCamera(CAMERA),
                             expected=baseline, threshold=reset_ceiling)
    if not viewer.qtParentWindow().windowHandle().isExposed():
        raise RuntimeError('Lost the visible viewport before pause')
    viewer.setRendererPaused(True)
    yield 1.0
    paused = capture(viewer, 'paused')
    set_control(node, 'material', 1)
    yield 2.0
    drift = difference(paused, capture(viewer, 'paused_edit'))
    pause_ok = viewer.isRendererPaused() and drift < max(1.2, noise)
    record('PASS' if pause_ok else 'FAIL', 'pause_hold', f'delta={drift:.2f}')
    yield from operation(viewer, 'resume_catches_up', lambda: viewer.setRendererPaused(False),
                         ref=paused, threshold=max(5, change_floor),
                         verify=lambda: not viewer.isRendererPaused() and stage_assertion(node, 'material', 1))
    yield from edit('material', 0, 'pause_scene_reset', expected=baseline)

    active_workers = initial_workers | workers()
    yield from operation(viewer, 'delegate_switch_away', lambda: viewer.setHydraRenderer('Houdini VK'),
                         threshold=4, verify=lambda: viewer.currentHydraRenderer() == 'Houdini VK')
    if active_workers:
        deadline = time.monotonic() + 10
        while surviving_workers(active_workers) and time.monotonic() < deadline:
            yield .3
        leaked = surviving_workers(active_workers)
        record('PASS' if not leaked else 'FAIL', 'arras_worker_shutdown', sorted(leaked))
    yield from operation(viewer, 'delegate_switch_back', lambda: viewer.setHydraRenderer(selected),
                         expected=baseline, threshold=reset_ceiling, timeout=35,
                         verify=lambda: viewer.currentHydraRenderer() == selected)
    current_workers = workers()
    record('INFO', 'worker_before_exit', sorted(current_workers))
    active_workers |= current_workers
    (RUN / 'workers.txt').write_text(''.join(f'{pid}\n' for pid in sorted(active_workers)))
    record('FINISHED', 'quit', 'requesting normal Houdini shutdown')
    return


def tick():
    global LAST_TICK, GAP, NEXT, STEP
    now = time.monotonic()
    GAP = max(GAP, now - LAST_TICK)
    LAST_TICK = now
    if now < NEXT:
        return
    # Yield control before triggering cooks that may pump UI events recursively.
    hou.ui.removeEventLoopCallback(tick)
    try:
        if now - START > LIMIT:
            record('FAIL', 'timeout', LIMIT)
        else:
            delay = next(STEP)
            NEXT = time.monotonic() + delay
            hou.ui.addEventLoopCallback(tick)
            return
    except StopIteration:
        pass
    except Exception:
        record('FAIL', 'driver', traceback.format_exc())
    STEP = None
    hou.ui.postEventCallback(lambda: hou.hscript('quit -f'))


def start():
    global STEP
    STEP = test()
    hou.ui.addEventLoopCallback(tick)
