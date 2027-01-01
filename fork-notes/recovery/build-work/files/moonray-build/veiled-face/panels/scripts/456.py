import hou
if hou.isUIAvailable():
    from pathlib import Path
    from PySide6 import QtCore
    import os
    import traceback
    root=Path(os.environ['MOONRAY_PANEL_PROBE'])

    def log(s):
        with (root/'capture.txt').open('a') as f:
            print(s,file=f,flush=True)

    def later(ms,fn):
        def run():
            try:
                fn()
            except Exception:
                log(traceback.format_exc())
        QtCore.QTimer.singleShot(ms,run)

    def select_tab(node,label):
        for parm in node.parmTuples():
            template=parm.parmTemplate()
            if isinstance(template,hou.FolderSetParmTemplate) and label in template.folderNames():
                parm.set((template.folderNames().index(label),))
                return True
        return False

    def setup():
        nodes=[]
        light=hou.node('/stage').createNode('light','veiled_area_light')
        light.parm('primpath').set('/PreviewAreaLight')
        assert any(light.parmTemplateGroup().findFolder((name,'Properties','Beam')) for name in ('Moonray','MoonRay'))
        kind=light.parm('lighttype')
        kind.set(kind.menuItems()[kind.menuLabels().index('Rectangle')])
        for key,value in [('moonray:spread',.78),('inputs:moonray:use_shaping',1),
                          ('inputs:moonray:emission_focus',1.25),('inputs:moonray:use_ies',1)]:
            control=light.parm(hou.text.encodeParm(key+'_control'))
            p=light.parm(hou.text.encodeParm(key))
            if p is not None and control is not None:
                control.set('set')
                p.set(value)
        nodes.append((light,'area-light','Moonray'))
        pane=hou.ui.curDesktop().paneTabOfType(hou.paneTabType.Parm)
        def step(i=0):
            if i>=len(nodes):
                log('Finished')
                return
            node,name,tab=nodes[i]
            node.setSelected(True,clear_all_selected=True)
            pane.setCurrentNode(node)
            chosen=select_tab(node,tab)
            if name=='layers':
                p=node.parm('physical_layers')
                if p: p.set(1)
            def capture():
                window=hou.qt.mainWindow()
                for section in ('_ui_beam','_ui_ies_profile'):
                    parm=light.parm(section)
                    if parm is not None:
                        parm.set(1)
                success=window.screen().grabWindow(window.winId()).save(str(root/'pictures'/f'{name}-properties.png'))
                log(f'{name} {tab} tab={chosen} captured={success}')
                later(120,lambda:step(i+1))
            later(950,capture)
        step()

    later(1600,setup)
