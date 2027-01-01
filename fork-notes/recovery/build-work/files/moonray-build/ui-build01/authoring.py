import hou
from pxr import Sdf
stage=hou.node('/stage')
src=stage.createNode('sopcreate','fixture')
src.parm('primpath').set('/fixture')
sop=src.node('sopnet/create')
sop.createNode('box').setDisplayFlag(True)
sop.children()[-1].setRenderFlag(True)
def node(kind):
    n=stage.createNode(kind)
    n.setInput(0,src)
    return n
def edit(n, nodepath, name, test_value):
    ctl=n.parm(hou.text.encodeParm(name+'_control'))
    value=n.parm(hou.text.encodeParm(name))
    assert ctl is not None and value is not None, (n.path(),name)
    default=value.eval()
    ctl.set('set')
    value.set(test_value)
    attr=lambda: n.stage().GetPrimAtPath(nodepath).GetAttribute(name)
    result=attr().Get()
    assert abs(result-test_value)<1e-5, (name,result,test_value)
    ctl.set('none')
    assert not attr(),name
    value.revertToDefaults()
    assert value.eval()==default
    print(n.type().name(),name,default,result,'removed and reset')
cam=node('camera'); cam.parm('primpath').set('/camera')
edit(cam,'/camera','moonray:mb_shutter_bias',0.15)
light=node('light'); light.parm('primpath').set('/light')
edit(light,'/light','moonray:normalized',1)
geo=node('rendergeometrysettings'); geo.parm('primpattern').set('/fixture')
print('geometry candidate',[(str(p.GetPath()),p.GetTypeName()) for p in geo.stage().Traverse()])
for name in ['primvars:moonray:adaptive_error','primvars:moonray:resolution']:
    if geo.parm(hou.text.encodeParm(name)):
        edit(geo,'/fixture',name,2)
from pathlib import Path
src.destroy()
