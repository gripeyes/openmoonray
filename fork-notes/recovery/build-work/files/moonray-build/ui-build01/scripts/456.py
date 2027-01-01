import hou
if hou.isUIAvailable():
    from pathlib import Path
    import os
    import json
    from PySide6 import QtCore
    root=Path(os.environ['MOONRAY_PANEL_PROBE']).resolve()
    entries=json.loads((root/'panels.json').read_text())
    log=root/'ui-capture.txt'
    def record(text):
        with log.open('a') as f: print(text,file=f)
    def step(i=0):
        if i==len(entries):
            record('Finished')
            return
        path,name=entries[i]
        try:
            pane=hou.ui.curDesktop().paneTabOfType(hou.paneTabType.Parm)
            pane.setCurrentNode(hou.node(path))
            if name == 'metal':
                hou.node(path).parm('show_fuzz').set(1)
                hou.node(path).parm('fuzz_structure').set('threads')

            hou.node(path).setSelected(True, clear_all_selected=True)
            def capture():
                try:
                    hou.ui.setStatusMessage(f'MoonRay — {name.replace(chr(45), chr(32))}')

                    path=root/'pictures'/f'{name}.png'
                    saved=hou.qt.mainWindow().screen().grabWindow(hou.qt.mainWindow().winId()).save(str(path))
                    record(f'{name} {saved}')
                except Exception as e:
                    record(f'{name} {e}')
                QtCore.QTimer.singleShot(100,lambda:step(i+1))
            QtCore.QTimer.singleShot(900,capture)
        except Exception as e:
            record(f'{name} {e}')
            QtCore.QTimer.singleShot(100,lambda:step(i+1))
    QtCore.QTimer.singleShot(1800,step)
