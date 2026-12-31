"""hython fog_handles_test.py : drives the handles of MoonRay Atmosphere with a stand-in for the mouse, on the real node."""
import hou, sys, types
from unittest import mock
n=hou.node('/stage').createNode('DW_MOONRAY::moonrayatmosphere::1')
code=n.type().definition().sections()['ViewerStateModule'].contents()
Any=lambda *a,**k: mock.MagicMock()
fake=types.ModuleType('resourceutils'); fake.CursorLabel=Any; sys.modules['resourceutils']=fake
for name in ('Handle','GeometryDrawable','ViewerStateDragger','drawableGeometryType'): setattr(hou,name,Any())
hou.uiEventReason=types.SimpleNamespace(Start=1,Active=2,Changed=3,Picked=4,Located=5)
m={'__name__':'s'}; exec(compile(code,'s','exec'),m)
st=m['State'](scene_viewer=Any(),state_name='x',state_gadgets=Any(),state_context=Any())
n.parmTuple('t').set((1,5,2)); n.parmTuple('r').set((0,30,0)); n.parm('noise').set(1)
def drag(g,delta):
    st.state_context.gadget=lambda: g
    pos,d=m['handles'](n)[g]; f=m['frame'](n); world=(pos+d*delta)*f
    st.dragger=Any(); st.dragger.drag=lambda e: {'position':world}
    for r in (1,2,3):
        ev=Any(); ev.reason=lambda r=r:r; assert st.onMouseEvent({'node':n,'ui_event':ev})
    assert st.dragged is None
    return m['handles'](n)[g][0]*m['frame'](n)-world
names = ('sx', 'sy', 'sz', 'visibility', 'noisesize')
wanted = {'side0': 'sx', 'side1': 'sx', 'side3': 'sy', 'side5': 'sz', 'visibility': 'visibility', 'noisesize': 'noisesize'}
bad = 0
for g, parm in wanted.items():
    before = [n.evalParm(p) for p in names]
    off = drag(g, 2.0).length()
    moved = [p for p, b in zip(names, before) if abs(n.evalParm(p) - b) > 1e-6]
    good = off < 1e-6 and moved == [parm]
    bad += not good
    print('PASS' if good else 'FAIL', g, 'dot off by %.1e' % off, 'changed', moved)
sys.exit(bad)
