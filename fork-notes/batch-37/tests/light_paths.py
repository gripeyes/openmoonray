import subprocess,sys,os,re,pathlib,json
# Reference install, build under test and oiiotool
main=os.environ['OLD_MOONRAY']; new=os.environ['NEW_MOONRAY']; oiio=os.environ.get('OIIOTOOL','oiiotool')
S='''SceneVariables {image_width=96,image_height=96,pixel_samples=8,light_samples=2,bsdf_samples=2,max_depth=3,max_diffuse_depth=2,max_glossy_depth=1,max_subsurface_per_path=1}
PerspectiveCamera("cam"){node_xform=Mat4(1,0,0,0,0,1,0,0,0,0,1,0,0,0,6,1), focal=40,film_width_aperture=24}
local wall=RdlMeshGeometry("wall"){vertex_list_0={Vec3(-5,-5,0),Vec3(5,-5,0),Vec3(5,5,0),Vec3(-5,5,0)},face_vertex_count={4},vertices_by_index={0,1,2,3},is_subd=false}
local ball=SphereGeometry("ball"){radius=0.6,node_xform=translate(1,-0.6,0.5)}
GeometrySet("geo"){wall,ball}
local m=DwaBaseMaterial("m"){%(mat)s}
local s=DwaBaseMaterial("s"){presence=%(pres)s,albedo=Rgb(.8,.5,.4),specular=0,scattering_radius=0.1,scattering_color=Rgb(1,.4,.2),bssrdf=%(bss)s}
%(filter)s
local key=RectLight("key"){node_xform=Mat4(1,0,0,0,0,1,0,0,0,0,1,0,%(pos)s,1),width=.4,height=.4,normalized=false,intensity=6,visible_in_camera=0%(light)s}
local ls=LightSet("ls"){key}
Layer("layer"){{wall,"",m,ls},{ball,"",s,ls}}
'''
diff='albedo=Rgb(.7,.7,.7),specular=0'; gloss='albedo=Rgb(0,0,0),specular=1,roughness=.35'; both='albedo=Rgb(.7,.7,.7),specular=1,roughness=.35'
P=dict(mat=both,bss='0',filter='',pos='-0.3,0.3,1.2',light='',pres='1')
def v(**k): return dict(P,**k)
def near(n,**k): return v(filter='local d=DecayLightFilter("d"){falloff_near=false,falloff_far=false%s}'%(',intensity_near_distance=%g'%n if n is not None else ''),light=',light_filters=LightFilterSet("f"){d}' if 0 else ',light_filters={d}',**k)
C={'base':v(),'d0':v(light=',diffuse_multiplier=0'),'s0':v(light=',specular_multiplier=0'),'d.5s2':v(light=',diffuse_multiplier=.5,specular_multiplier=2'),'d1s1':v(light=',diffuse_multiplier=1,specular_multiplier=1'),
 'sc':v(light=',shadow_color=Rgb(.6,.3,.1)'),'sc1':v(light=',shadow_color=Rgb(1,1,1)'),'nosh':v(light=',max_shadow_distance=0.000001'),
 'pr':v(light=',presence_shadows=true',pres='0.5'),'prsc':v(light=',presence_shadows=true,shadow_color=Rgb(.6,.3,.1)',pres='0.5'),'prsc1':v(light=',presence_shadows=true,shadow_color=Rgb(1,1,1)',pres='0.5'),
 'near_off':near(None),'near0':near(0),'near2':near(2),'near.5':near(.5),'plain2':v()}
def go(name,mode,root,tag=''):
    f=f'{name}.rdla'; open(f,'w').write(S%C[name]); o=f'{tag}{name}_{mode}.exr'; e=dict(os.environ); e['RDL2_DSO_PATH']=root+'/rdl2dso'; e['REL']=root
    r=subprocess.run(['nice','-n','10',root+'/bin/moonray','-threads','3','-exec_mode',mode,'-in',f,'-out',o],env=e,capture_output=True,text=True,timeout=80)
    if r.returncode or not os.path.exists(o): print(name,mode,'FAILED',r.stdout[-400:],r.stderr[-400:])
    return o
def mean(o):
    t=subprocess.run([oiio,'--stats',o],capture_output=True,text=True).stdout; return [round(float(x),5) for x in re.search(r'Stats Avg: (.*?)\(',t)[1].split()[:3]]
def same(a,b):
    t=subprocess.run([oiio,a,b,'--diff'],capture_output=True,text=True).stdout; return re.search(r'Max error\s*=\s*(\S+)',t)[1] if 'Max error' in t else t[-60:]
if __name__=='__main__':
    names=sys.argv[2:]
    for n in names:
        for m in sys.argv[1].split(','): o=go(n,m,new); print(n,m,mean(o),flush=True)
