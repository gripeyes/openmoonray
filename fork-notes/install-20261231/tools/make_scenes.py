"""Acceptance scenes made only from the nodes an artist uses. hython make_scenes.py OUT"""
import hou,sys,os,json,traceback
import moonray_tools, moonray_material_builder as mb
OUT=sys.argv[1]; S=hou.node('/stage'); V=hou.vopNodeTypeCategory().nodeTypes(); problems=[]
def P(n,**k):
    for a,b in k.items():
        if a=='intensity' and n.parm('xn__inputsintensity_i0a'): n.parm('xn__inputsintensity_control_jeb').set('set'); a='xn__inputsintensity_i0a'
        p=n.parm(a) or n.parmTuple(a)
        if p is None: problems.append(f'{n.type().name()} has no {a}'); continue
        p.set(b)
    return n
def start():
    for c in S.children(): c.destroy()
def shapes(names,cols=8,kind='sphere',r=0.42):
    prev=None
    for i,n in enumerate(names):
        g=S.createNode(kind,'g%d'%i); g.parm('primpath').set('/geo/'+n)
        P(g,tx=(i%cols)-(cols-1)/2,ty=-(i//cols)+((len(names)-1)//cols)/2)
        if g.parm('radius'): g.parm('radius').set(r)
        if g.parm('size') and kind=='cube': g.parm('size').set(2*r)
        if prev: g.setInput(0,prev)
        prev=g
    return prev
def cam(prev,z=11,cols=8):
    c=S.createNode('camera'); c.setInput(0,prev); P(c,primpath='/cameras/camera1',tz=z); return c
def light(prev,typ='dome',**k):
    if typ=='dome': l=S.createNode('domelight::3.0' if hou.lopNodeTypeCategory().nodeType('domelight::3.0') else 'domelight')
    else:
        l=S.createNode('light::2.0'); P(l,lighttype=typ)
    l.setInput(0,prev); 
    for a,b in k.items(): P(l,**{a:b})
    return l
def finish(prev,name,**k):
    m=S.createNode('DW_MOONRAY::moonray::1','mr'); m.setInput(0,prev)
    m.parmTuple('resolution').set((400,260)); P(m,pixel_samples=3,camera='/cameras/camera1',picture='$HIP/x.exr',**k)
    e=[(n.name(),n.errors()) for n in S.children() if n.errors()]
    if e: problems.append((name,e))
    m.stage().Export(f'{OUT}/{name}.usda'); print('scene',name,flush=True)
def library(prev,items,make):
    lib=S.createNode('materiallibrary'); lib.setInput(0,prev); lib.parm('materials').set(len(items))
    for i,n in enumerate(items,1):
        sub=lib.createNode('subnet','m_'+n); 
        try: make(sub,n)
        except Exception as x: problems.append((n,repr(x)[:300]))
        P(lib,**{'matnode%d'%i:sub.name(),'matpath%d'%i:'/mats/'+n,'assign%d'%i:1,'geopath%d'%i:'/geo/'+n})
    return lib
vis=[k for k,t in V.items() if k.startswith('Vop::DW_MOONRAY::') and not t.hidden()]
hid=[k for k in vis if len(V[k].parmTemplateGroup().entries())==0]; vis=[k for k in vis if k not in hid]
short=lambda k:'_'.join(k.split('::')[2:])
mats={short(k):k for k in vis if 'Material' in k}
filt=[k for k in vis if 'LightFilter' in k]; disp=[k for k in vis if 'DisplayFilter' in k]; vol=[k for k in vis if 'Volume' in k and 'Material' not in k]
dis={short(k):k for k in vis if 'Displacement' in k}
maps={short(k):k for k in vis if k not in mats.values() and k not in filt+disp+vol and k not in dis.values()}
def assets(m):
    for q in m.parms():
        t=q.parmTemplate()
        if t.type()==hou.parmTemplateType.String and t.stringType()==hou.stringParmType.FileReference or 'texture' in q.name() and t.type()==hou.parmTemplateType.String and not t.menuItems():
            q.set(BASE+('/smoke.vdb' if 'Vdb' in m.type().name() else '/chk.<UDIM>.exr' if 'Udim' in m.type().name() else '/chk.exr'))
BASE=os.path.dirname(os.path.abspath(OUT))
def smokefile():
    o=hou.node('/obj').createNode('geo'); sp=o.createNode('sphere'); P(sp,scale=1.1,type='polymesh',tz=1.4); v=o.createNode('vdbfrompolygons'); v.setInput(0,sp); P(v,voxelsize=.06,builddistance=0,buildfog=1); v.geometry().saveToFile(BASE+'/smoke.vdb')
smokefile()
which=sys.argv[2:]
if not which or 'materials' in which: json.dump(dict(mats=list(mats),maps=list(maps),disp=list(dis),filters=filt,display=disp,vol=vol,hidden=hid),open(OUT+'/index.json','w'),indent=1)
def mat(sub,n):
    mb.setup_moonray_material_builder(sub); d=sub.node('dwa_base'); s=sub.createNode(mats[n],'shader'); so=sub.node('suboutput1')
    names=[x for x in s.inputNames()]
    for i,nm in enumerate(names):   # wrappers need a material underneath
        if ('material' in nm.lower()) and i<8: s.setInput(i,d,0)
    so.setInput(0,s,0)
def mapp(sub,n):
    mb.setup_moonray_material_builder(sub); d=sub.node('dwa_base'); m=sub.createNode(maps[n],'map'); assets(m); t=m.outputDataTypes()
    names=list(d.inputNames())
    tgt='input_normal' if 'Normal' in n and 'ToRgb' not in n and 'Variance' not in n else 'albedo'
    if tgt not in names: tgt=next(x for x in names if 'normal' in x)
    d.setInput(names.index(tgt),m,0)
def dmap(sub,n):
    mb.setup_moonray_material_builder(sub); sub.node('suboutput1').setInput(1,sub.createNode(dis[n],'disp'),0)
which=sys.argv[2:] 
def want(x): return not which or x in which
if want('materials'):
    start(); L=list(mats); finish(light(cam(library(shapes(L),L,mat))),'materials')
if want('displacement'):
    start(); L=list(dis); finish(light(cam(library(shapes(L),L,dmap))),'displacement')
if want('maps'):
    start(); L=list(maps); g=shapes(L,cols=12); finish(light(cam(library(g,L,mapp),z=17)),'maps')
def floor():
    g=S.createNode('cube','floor'); P(g,primpath='/geo/floor',ty=-1.2,sx=8,sy=.1,sz=8); a=S.createNode('sphere','ball'); a.setInput(0,g); P(a,primpath='/geo/ball',radius=.6); return a
if want('volume'):
    for tag in ('volume','novolume'):
        start(); b=light(cam(floor(),z=8),'sphere' if 0 else 'dome')
        if tag=='volume':
            lib=moonray_tools.create_volume_box({})[1]; bx=S.node('volume_box'); bx.setInput(0,b); P(bx,tz=1.6); b=lib
        finish(b,tag)
if want('filters'):
    t=S.createNode('DW_MOONRAY::moonraylightfilter::1'); kinds=t.parm('filter').menuItems()
    for k in ('none',)+tuple(kinds):
        start(); b=cam(floor(),z=8); b=light(b,'UsdLuxRectLight',primpath='/lights/key',ty=3,rx=-90,intensity=30)
        if k!='none':
            f=S.createNode('DW_MOONRAY::moonraylightfilter::1'); f.setInput(0,b); P(f,filter=k,lights='/lights/key'); f.parmTuple('t').set((0,.4,0) if k!='BarnDoorLightFilter' else (0,1.2,0)); f.parmTuple('s').set((1.5,1.5,1.5)) if 'Rod' in k or 'Vdb' in k else None; k=='IntensityLightFilter' and P(f,IntensityLightFilter_intensity=.25); k=='VdbLightFilter' and P(f,VdbLightFilter_vdb_map=BASE+'/smoke.vdb'); k.startswith('Cookie') and P(f,CookieLightFilter_v2_texture=BASE+'/chk.exr'); b=f
            print(k,f.errors(),f.warnings())
        finish(b,'filter_'+k)
if want('lights'):
    lt=S.createNode('light::2.0').parm('lighttype').menuItems(); print('light types',lt)
    for k in lt:
        start(); b=cam(floor(),z=8); b=light(b,k,primpath='/lights/key',ty=3,rx=-90,intensity=30000 if 'istant' in k else 30); finish(b,'light_'+k.replace('UsdLux',''))
if want('hair'):
    start(); b=floor(); s=S.createNode('sopcreate','hair'); s.setInput(0,b); P(s,primpath='/geo/hair'); o=s.node('sopnet/create'); 
    w=o.createNode('attribwrangle'); w.parm('class').set(0)
    w.parm('snippet').set('for(int i=0;i<600;i++){vector p=set(rand(i)*3-1.5,-1.1,rand(i+.5)*1.5);int pr=addprim(0,"polyline");for(int j=0;j<8;j++){float u=j/7.;int pt=addpoint(0,p+set(.25*u*u,1.6*u,.2*sin(u*3+i)));setpointattrib(0,"width",pt,.02*(1.1-u));addvertex(0,pr,pt);}}')
    w.setDisplayFlag(True); w.setRenderFlag(True) if hasattr(w,'setRenderFlag') else None
    def hm(sub,n):
        mb.setup_moonray_material_builder(sub); sub.node('suboutput1').setInput(0,sub.createNode('Vop::DW_MOONRAY::HairMaterial::3','h'),0)
    lib=S.createNode('materiallibrary'); lib.setInput(0,s); sub=lib.createNode('subnet','hm'); hm(sub,0); P(lib,materials=1,matnode1='hm',matpath1='/mats/hair',assign1=1,geopath1='/geo/hair'); finish(light(cam(lib,z=8)),'hair')
if want('vdb'):
    start(); b=floor(); v=S.createNode('volume','smoke'); v.setInput(0,b); P(v,primpath='/geo/smoke',filepath1=BASE+'/smoke.vdb') if v.parm('filepath1') else P(v,filepath=BASE+'/smoke.vdb')
    print([ (q.name(),q.eval()) for q in v.parms() if 'file' in q.name() or 'field' in q.name() or 'primpath' in q.name()][:14])
    lib=S.createNode('materiallibrary'); lib.setInput(0,v); sub=lib.createNode('subnet','vm'); mb.setup_moonray_volume_builder(sub).parm('attenuation_intensity').set(2); P(lib,materials=1,matnode1='vm',matpath1='/mats/smoke',assign1=1,geopath1='/geo/smoke'); finish(light(cam(lib,z=8)),'vdb')
print('PROBLEMS',len(problems)); [print('  ',p) for p in problems]
