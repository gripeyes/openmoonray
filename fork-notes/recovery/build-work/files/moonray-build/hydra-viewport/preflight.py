import hou
from pathlib import Path
p=Path(__file__).parent
scene=hou.node('/stage')
print([(n,t.description()) for n,t in hou.lopNodeTypeCategory().nodeTypes().items() if 'python' in n])
source=scene.createNode('sublayer')
source.parm('filepath1').set(str(p.parent/'src/testdata/sphere.usd'))
edit=scene.createNode('pythonscript')
edit.setInput(0,source)
print([(p.name(),p.description()) for p in edit.parms()][:20])
edit.addSpareParmTuple(hou.IntParmTemplate('edit_step','Edit Step',1))
edit.parm('python').set((p/'edits.py').read_text())
for i in range(10):
    edit.parm('edit_step').set(i)
    print(i, bool(edit.stage().GetPrimAtPath('/sphere')), edit.errors())
    assert not edit.errors()
