# sc.py <out> <kind> [res] [spp]  scenes: mesh (dense sculpture on a floor), prims (points+curves+spheres+boxes), inst (instances), motion
import sys,math,random
fn,kind=sys.argv[1:3];res=int(sys.argv[3]) if len(sys.argv)>3 else 256;spp=int(sys.argv[4]) if len(sys.argv)>4 else 4
random.seed(3)
def V(P): return ','.join('Vec3(%.6g,%.6g,%.6g)'%tuple(p) for p in P)
def sph(name,nu,nv,c=(0,0,0),r=1,bump=0,extra='',vel=None):
  P=[];ix=[]
  for j in range(nv+1):
    for i in range(nu):
      t=math.pi*min(max(j/nv,1e-3),1-1e-3);p=2*math.pi*i/nu
      q=r*(1+bump*math.sin(9*p)*math.sin(11*t)+bump*.3*math.sin(41*p)*math.sin(37*t))
      P.append((c[0]+q*math.sin(t)*math.cos(p),c[1]-q*math.cos(t),c[2]-q*math.sin(t)*math.sin(p)))
  for j in range(nv):
    for i in range(nu): ix+=[j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i]
  m='' if vel is None else ',vertex_list_1={'+V([(p[0]+vel[0],p[1]+vel[1],p[2]+vel[2]) for p in P])+'}'
  return f'RdlMeshGeometry("{name}"){{vertex_list_0={{{V(P)}}}{m},face_vertex_count={{{",".join(["4"]*(nu*nv))}}},vertices_by_index={{{",".join(map(str,ix))}}},smooth_normal=true,is_subd=false,mesh_resolution=1{extra}}}'
floor='RdlMeshGeometry("fl"){vertex_list_0={Vec3(-6,-1.02,6),Vec3(6,-1.02,6),Vec3(6,-1.02,-6),Vec3(-6,-1.02,-6)},face_vertex_count={4},vertices_by_index={0,1,2,3},is_subd=false}'
G=[floor];extraSV='';names=['g0'];pre=''
if kind=='mesh': G.append(sph('s',700,350,bump=.08))
elif kind=='dense': G.append(sph('s',2000,1000,bump=.08))
elif kind=='small': G.append(sph('s',60,30,bump=.08))
elif kind=='prims':
  pts=[(random.uniform(-1.6,-.4),random.uniform(-1,.6),random.uniform(-.6,.6)) for _ in range(4000)]
  G.append(f'RdlPointGeometry("pts"){{vertex_list_0={{{V(pts)}}},radius_list={{{",".join(["0.03"]*len(pts))}}}}}')
  pts2=[(random.uniform(-.3,.3),random.uniform(-1,.8),random.uniform(-.6,.6)) for _ in range(1500)]
  G.append(f'RdlPointGeometry("pts2"){{vertex_list_0={{{V(pts2)}}},radius_list={{{",".join(["0.04"]*len(pts2))}}}}}')
  c=[];n=3000
  for _ in range(n):
    x,z=random.uniform(.5,1.7),random.uniform(-.6,.6)
    c+=[(x,-1,z),(x+.03,-.5,z),(x+.12,-.1,z+.03),(x+.3,.2,z+.05)]
  G.append(f'RdlCurveGeometry("crv"){{vertex_list_0={{{V(c)}}},curves_vertex_count={{{",".join(["4"]*n)}}},radius_list={{{",".join(["0.006"]*len(c))}}},curve_type=0,curves_subtype=1}}')
  G.append('SphereGeometry("sp"){radius=.35,node_xform=translate(-1.2,1.1,0)}')
  G.append('BoxGeometry("bx"){size=Vec3(.5,.5,.5),node_xform=rotate(30,0,1,0)*translate(1,1.1,0)}')
elif kind=='inst':
  pre=sph('proto',90,45,r=.18,bump=.08)+'\n'
  xf=[];n=400
  for i in range(n):
    a=random.uniform(0,6.28);s=random.uniform(.6,1.4);x,y,z=random.uniform(-1.8,1.8),random.uniform(-.8,1.2),random.uniform(-1.5,.8);k,l=s*math.cos(a),s*math.sin(a)
    xf.append(f'Mat4({k:.5f},0,{-l:.5f},0,0,{s:.5f},0,0,{l:.5f},0,{k:.5f},0,{x:.5f},{y:.5f},{z:.5f},1)')
  G.append(f'RdlInstancerGeometry("ins"){{references={{RdlMeshGeometry("proto")}},method=2,xform_list={{{",".join(xf)}}},ref_indices={{{",".join(["0"]*n)}}}}}')
elif kind in('nest','minst'):
  pre=sph('proto',90,45,r=.18,bump=.08)+'\n'
  def M(x,y,z,s=1,a=0): k,l=s*math.cos(a),s*math.sin(a);return f'Mat4({k:.5f},0,{-l:.5f},0,0,{s:.5f},0,0,{l:.5f},0,{k:.5f},0,{x:.5f},{y:.5f},{z:.5f},1)'
  if kind=='nest':
    pre+='RdlInstancerGeometry("mid"){references={RdlMeshGeometry("proto")},method=2,instance_level=1,xform_list={'+','.join(M(.3*i-.3,.25*j,0,.8) for i in range(3) for j in range(3))+'},ref_indices={'+','.join(['0']*9)+'}}\n'
    G.append('RdlInstancerGeometry("ins"){references={RdlInstancerGeometry("mid")},method=2,xform_list={'+','.join(M(random.uniform(-1.8,1.8),random.uniform(-.8,.8),random.uniform(-1.5,.8),1,random.uniform(0,6)) for _ in range(30))+'},ref_indices={'+','.join(['0']*30)+'}}')
  else:
    G.append('RdlInstancerGeometry("ins"){references={RdlMeshGeometry("proto")},method=2,xform_list={'+','.join(M(random.uniform(-1.8,1.8),random.uniform(-.8,1.2),random.uniform(-1.5,.8)) for _ in range(100))+'},ref_indices={'+','.join(['0']*100)+'},velocities={'+','.join(['Vec3(12,2,0)']*100)+'}}');extraSV=',motion_steps={-1,0},enable_motion_blur=true'
elif kind=='motion':
  G.append(sph('s',200,100,bump=.08,vel=(.35,.1,0)));extraSV=',motion_steps={-1,0},enable_motion_blur=true'
  c=[];n=800
  for _ in range(n):
    x,z=random.uniform(1,1.9),random.uniform(-.6,.6);c+=[(x,-1,z),(x+.03,-.5,z),(x+.12,-.1,z+.03),(x+.3,.2,z+.05)]
  G.append(f'RdlCurveGeometry("crv"){{vertex_list_0={{{V(c)}}},vertex_list_1={{{V([(p[0]-.2,p[1],p[2]) for p in c])}}},curves_vertex_count={{{",".join(["4"]*n)}}},radius_list={{{",".join(["0.008"]*len(c))}}},curve_type=0,curves_subtype=1}}')
elif kind[:2]=='cv': # cv<type><subtype>, m = motion
  c=[];w=[];n=1500
  for _ in range(n):
    x,z=random.uniform(-1.7,1.7),random.uniform(-.6,.8);k=random.uniform(-.4,.4)
    c+=[(x,-1,z),(x+.03+k*.3,-.5,z),(x+.12+k,-.1,z+.03),(x+.3+k*2,.4,z+.25)];w+=[.02,.016,.012,.006]
  mv=',vertex_list_1={'+V([(p[0]-.2,p[1],p[2]) for p in c])+'}' if kind.endswith('m') else ''
  if mv: extraSV=',motion_steps={-1,0},enable_motion_blur=true'
  G.append(f'RdlCurveGeometry("crv"){{vertex_list_0={{{V(c)}}}{mv},curves_vertex_count={{{",".join(["4"]*n)}}},radius_list={{{",".join(map(str,w))}}},curve_type={kind[2]},curves_subtype={kind[3]}}}')
elif kind=='side':
  for i,(e,q) in enumerate((('side_type=1',0),('side_type=1',1),('side_type=1,reverse_normals=true',0),('side_type=1,reverse_normals=true',1),('side_type=0',0))):
    x=-2.4+1.1*i;P=[(x,.3,.5),(x+.9,.3,.5),(x+.9,.3,-.5),(x,.3,-.5)];P=P[::-1] if q else P
    G.append(f'RdlMeshGeometry("q{i}"){{vertex_list_0={{{V(P)}}},face_vertex_count={{4}},vertices_by_index={{0,1,2,3}},is_subd=false,{e}}}')
elif kind in('link','linkrecv','linkcomp'):
  G.append(sph('s',60,30,c=(-.8,0,0),r=.7));G.append(sph('s2',60,30,c=(.9,0,0),r=.7))
L=[f'local g{i}={g}' for i,g in enumerate(G)]
gs=','.join(f'g{i}' for i in range(len(G)))
sh=''
lay=[f'{{g{i},"",{"mf" if i==0 else "m"},ls}}' for i in range(len(G))]
if kind=='link': sh='local sset=ShadowSet("ss"){lights={a}}\n';lay[1]='{g1,"",m,ls,sset}'
if kind in('linkrecv','linkcomp'): sh='local rs=ShadowReceiverSet("rs"){'+('geometries={g0}' if kind=='linkrecv' else 'complement=true')+'}\n';lay[1]='{g1,"",m,ls,rs}'
if kind=='link': lay[1]='{g1,"",m,ls,sset}'
if 'proto' in pre: lay.append('{RdlMeshGeometry("proto"),"",m,ls}')
if '"mid"' in pre: lay.append('{RdlInstancerGeometry("mid"),"",m,ls}')
open(fn,'w').write(f'''SceneVariables {{image_width={res},image_height={res},pixel_samples={spp},light_samples=2,bsdf_samples=2,max_depth=4,max_diffuse_depth=2{extraSV}}}
PerspectiveCamera("cam"){{node_xform=translate(0,.4,6.5),focal=40,film_width_aperture=24}}
{pre}'''+'\n'.join(L)+f'''
GeometrySet("geo"){{{gs}}}
local m=DwaBaseMaterial("m"){{albedo=Rgb(.7,.55,.4),roughness=.4,specular=.6}}
local mf=DwaBaseMaterial("mf"){{albedo=Rgb(.5,.5,.52),show_specular=false}}
local a=RectLight("a"){{color=Rgb(1,.95,.9),intensity=18,width=2,height=2,node_xform=rotate(-50,1,0,0)*rotate(-40,0,1,0)*translate(-4,5,4)}}
local b=RectLight("b"){{color=Rgb(.6,.8,1),intensity=8,width=3,height=3,node_xform=rotate(-20,1,0,0)*rotate(60,0,1,0)*translate(5,2.5,3)}}
local e=EnvLight("e"){{color=Rgb(.4,.45,.5),intensity=.6}}
local ls=LightSet("ls"){{a,b,e}}
{sh}Layer("layer"){{{",".join(lay)}}}
''')
