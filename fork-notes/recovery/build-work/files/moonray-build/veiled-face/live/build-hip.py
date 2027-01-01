from pathlib import Path
import sys
import hou

root=Path(__file__).parent
stage=hou.node('/stage')
src=stage.createNode('sublayer','veiled_face')
src.parm('filepath1').set(str(Path(sys.argv[1]).resolve()))
edit=stage.createNode('pythonscript','viewport_edit')
edit.setInput(0,src)
edit.addSpareParmTuple(hou.IntParmTemplate('probe_edit','Probe Edit',1))
edit.parm('python').set((root/'stage_edits.py').read_text())
edit.setDisplayFlag(True)
hou.setFrame(32)
for i in range(6):
    edit.parm('probe_edit').set(i)
    print(i, bool(edit.stage().GetPrimAtPath('/sopcreate1/sculpt')), edit.errors())
edit.parm('probe_edit').set(0)
hou.hipFile.save(str(root/'veiled-live.hip'))
