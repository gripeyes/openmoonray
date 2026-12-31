"""The MoonRay node pressed as an artist would, with the user's normal packages."""
import hou,os,time,sys
OUT=os.environ['HOME']+'/coding/moonray-dev/final/out/node'; os.makedirs(OUT,exist_ok=True)
import moonray_tools; print(moonray_tools.__file__)
print('OCIO',os.environ.get('OCIO'), hou.getenv('OCIO')); S=hou.node('/stage')
box,lib=moonray_tools.create_volume_box({}); ball=S.createNode('sphere'); ball.parm('primpath').set('/geo/ball'); ball.parm('radius').set(.6); box.setInput(0,ball)
# live SOP smoke, not a file
s=S.createNode('sopcreate','smoke'); s.setInput(0,lib); o=s.node('sopnet/create'); sp=o.createNode('sphere'); sp.parm('type').set('polymesh'); sp.parm('scale').set(.5); sp.parm('ty').set(.9); v=o.createNode('vdbfrompolygons'); v.setInput(0,sp); v.parm('voxelsize').set(.05); v.parm('builddistance').set(0); v.parm('buildfog').set(1); v.setDisplayFlag(True)
d=S.createNode('domelight::3.0'); d.setInput(0,s); c=S.createNode('camera'); c.setInput(0,d); c.parm('primpath').set('/cameras/camera1'); c.parm('tz').set(8)
hou.hipFile.save(OUT+'/node.hiplc')
for ren,mode,extra in (('direct','vectorized',0),('direct','metal',1),('arras','vectorized',0)):
    n=S.createNode('DW_MOONRAY::moonray::1'); r=S.createNode('DW_MOONRAY::moonrayrendervars::1'); r.setInput(0,c)
    if extra and r.parm('enable_cryptomatte'): r.parm('enable_cryptomatte').set(1); n.parm('extravars').set('/Render/Vars/cryptomatte*')
    n.setInput(0,r); n.parmTuple('resolution').set((400,260)); n.parm('pixel_samples').set(3); n.parm('renderer').set(ren); n.parm('execution_mode').set(mode); n.parm('denoise').set(1); n.parm('plane_N').set(1); n.parm('plane_diffuse_direct').set(1)
    f=f'{OUT}/{ren}-{mode}.exr'; n.parm('picture').set(f); n.parm('wait').set(1); t=time.time()
    try: n.parm('execute').pressButton()
    except hou.Error as e: print('ERR',e.instanceMessage()[:600])
    print(ren,mode,'%.1fs'%(time.time()-t),os.path.exists(f),n.node('render').errors())
