"""Small scenes that compare the native renderer with the CPU, each with one thing in it.
scenes.py <folder> writes them all as .rdla, with the pictures they use. Needs oiiotool."""
import os,subprocess,sys
os.makedirs(sys.argv[1],exist_ok=True); os.chdir(sys.argv[1])
def picture(name,w,h,*a): subprocess.run(['oiiotool','--create',f'{w}x{h}','3',*a,'-d','half','-otex',name],check=True)
picture('env.exr',64,32,'--fill:top=.3,.4,.6:bottom=.15,.12,.1','64x32','--fill:color=20,16,10','6x4+40+6')
os.makedirs('tx',exist_ok=True)
for n,c in {'A.1001':.8,'A.1002':.1,'B.1001':.1,'B.1002':.8}.items(): picture(f'tx/{n}.exr',64,64,'--fill:color=%g,%g,%g'%(c,c,c),'64x64')
import math
def ball(n,x,z,r=.45,subd=False):
    U,V=48,24; P=[];uv=[];idx=[];
    for j in range(V+1):
        for i in range(U+1):
            a=2*math.pi*i/U; b=math.pi*j/V
            P.append((x+r*math.sin(b)*math.cos(a), r-r*math.cos(b), z+r*math.sin(b)*math.sin(a))); uv.append((i/U,j/V))
    F=[]
    for j in range(V):
        for i in range(U):
            k=j*(U+1)+i; F.append((k,k+U+1,k+U+2,k+1))
    fv=[i for f in F for i in f]
    N=[((p[0]-x)/r,(p[1]-r)/r,(p[2]-z)/r) for p in P]
    v=lambda L:','.join('Vec%d(%s)'%(len(L[0]),','.join('%.5g'%c for c in p)) for p in L)
    return f'RdlMeshGeometry("/{n}"){{["vertex_list_0"]={{{v(P)}}},["vertices_by_index"]={{{",".join(map(str,fv))}}},["face_vertex_count"]={{{",".join(["4"]*len(F))}}},["uv_list"]={{{v([uv[i] for i in fv])}}},["normal_list"]={{{v([N[i] for i in fv])}}},["is_subd"]=false}}\n'
FLOOR='RdlMeshGeometry("/floor"){["vertex_list_0"]={Vec3(-6,0,-6),Vec3(-6,0,6),Vec3(6,0,6),Vec3(6,0,-6)},["vertices_by_index"]={0,1,2,3},["face_vertex_count"]={4},["uv_list"]={Vec2(0,0),Vec2(0,1),Vec2(1,1),Vec2(1,0)},["is_subd"]=false}\n'
OFF='["casts_caustics"]=true'
U=lambda **k:('UsdPreviewSurface',','.join('["%s"]=%s'%i for i in k.items()))
D=lambda **k:('DwaBaseMaterial',','.join([OFF]+['["%s"]=%s'%i for i in k.items()]))
def scene(name,mats,lights,extra='',floor=D(albedo='Rgb(.5,.5,.5)',specular=0),maps=''):
    s='SceneVariables{["image_width"]=320,["image_height"]=160,["pixel_samples"]=8,["bsdf_samples"]=1,["light_samples"]=1,["max_depth"]=5,["max_diffuse_depth"]=5,["max_glossy_depth"]=5,["max_mirror_depth"]=5,["sampling_mode"]=0,["sample_clamping_value"]=0%s}\n'%extra
    s+='PerspectiveCamera("/cam"){["node_xform"]=rotate(-14,1,0,0)*translate(0,1.4,4.2),["focal"]=26}\n'
    s+=maps
    ls=''
    for i,(t,a) in enumerate(lights): s+=f'{t}("/l{i}"){{{a}}}\n'; ls+=f'{t}("/l{i}"),'
    s+='LightSet("/ls"){%s}\n'%ls.rstrip(',')
    s+=FLOOR+'%s("/mf"){%s}\n'%floor; L=['{RdlMeshGeometry("/floor"),"",%s("/mf"),LightSet("/ls"),undef(),undef()}'%floor[0]]; G=['RdlMeshGeometry("/floor")']
    for i,m in enumerate(mats):
        x=(i-(len(mats)-1)/2)*1.05
        s+=ball(f'g{i}',x,0)+'%s("/m%d"){%s}\n'%(m[0],i,m[1]); G.append(f'RdlMeshGeometry("/g{i}")'); L.append('{RdlMeshGeometry("/g%d"),"",%s("/m%d"),LightSet("/ls"),undef(),undef()}'%(i,m[0],i))
    s+='GeometrySet("/geo"){%s}\nLayer("/layer"){%s}\n'%(','.join(G),','.join(L)); open(name+'.rdla','w').write(s)
key=('RectLight','["node_xform"]=rotate(-60,1,0,0)*translate(0,3,1.8),["width"]=1.5,["height"]=1.5,["intensity"]=6')
env=('EnvLight','["intensity"]=.6')
gray=D(albedo='Rgb(.6,.5,.4)',specular=0)
scene('diffuse',[gray,D(albedo='Rgb(.6,.5,.4)',specular=0,use_eon='true',diffuse_roughness=.8),gray,gray],[key,env])
scene('gloss',[D(albedo='Rgb(.6,.2,.1)',roughness=r) for r in(.15,.4,.8)]+[D(albedo='Rgb(.1,.2,.6)',roughness=.5,secondary_specular=.6,secondary_roughness=.2)],[key,env])
scene('metal',[D(metallic=1,metallic_color='Rgb(.9,.6,.3)',metallic_edge_color='Rgb(1,.9,.7)',roughness=r) for r in(.15,.4,.8)]+[D(albedo='Rgb(.6,.2,.1)',metallic=.5,metallic_color='Rgb(.9,.6,.3)',roughness=.3)],[key,env])
scene('usd',[U(diffuseColor='Rgb(.7,.4,.3)',roughness=.6),U(diffuseColor='Rgb(.7,.4,.3)',roughness=.3,metallic=1),U(diffuseColor='Rgb(.2,.4,.7)',roughness=.6,clearcoat=1,clearcoatRoughness=.1),U(diffuseColor='Rgb(.7,.4,.3)',roughness=.4,metallic=.5)],[key,env])
m=[D(albedo='Rgb(.6,.5,.4)',roughness=.3),D(albedo='Rgb(.6,.5,.4)',specular=0),D(metallic=1,roughness=.3)]
x='["node_xform"]=rotate(-50,1,0,0)*translate(.5,2.2,1.8)'
for n,l in dict(rect=('RectLight',x+',["width"]=1,["height"]=2,["intensity"]=5'),disk=('DiskLight',x+',["radius"]=.7,["intensity"]=5'),sphere=('SphereLight',x+',["radius"]=.4,["intensity"]=8'),distant=('DistantLight','["node_xform"]=rotate(-50,1,0,0)*rotate(30,0,1,0),["angular_extent"]=8,["intensity"]=2'),env=env,envmap=('EnvLight','["node_xform"]=rotate(40,0,1,0),["texture"]="env.exr"'),rectmap=('RectLight',x+',["width"]=2,["height"]=1,["intensity"]=5,["texture"]="env.exr"')).items(): scene('l-'+n,m,[l])
# layered materials
g='Rgb(.6,.5,.4)'; t='true'; f='false'
scene('glass',[D(specular=1,transmission=1,roughness=r,albedo=g) for r in(0,.3,.6)]+[D(specular=1,transmission=1,roughness=.3,thin_geometry=t,transmission_color='Rgb(.5,.8,.6)')],[key,env])
scene('glass2',[D(specular=1,transmission=.6,roughness=.4,albedo=g),D(specular=1,transmission=1,roughness=.1,use_independent_transmission_roughness=t,independent_transmission_roughness=.5),D(specular=1,transmission=1,roughness=.3,use_independent_transmission_refractive_index=t,independent_transmission_refractive_index=1.2),D(specular=1,roughness=.5,specular_model=0,albedo=g)],[key,env])
scene('translucent',[D(specular=0,albedo=g,diffuse_transmission_color='Rgb(.2,.5,.3)'),D(specular=1,roughness=.4,albedo=g,diffuse_transmission_color='Rgb(.2,.5,.3)',diffuse_transmission_blending_behavior=0),D(specular=0,albedo='Rgb(0,0,0)',diffuse_transmission_color='Rgb(.8,.8,.8)')],[key,env])
C=dict(albedo=g,show_clearcoat=t,roughness=.4)
scene('coat',[D(clearcoat_bending=f,**C),D(**C),D(clearcoat_thickness=1,clearcoat_attenuation_color='Rgb(.9,.5,.3)',**C),D(metallic=1,metallic_color='Rgb(.9,.6,.3)',clearcoat_roughness=.3,clearcoat_model=0,**C)],[key,env])
F=dict(albedo='Rgb(.2,.1,.1)',show_fuzz=t,specular=0,fuzz_albedo='Rgb(.8,.6,.9)')
scene('fuzz',[D(fuzz_roughness=.25,**F),D(fuzz_roughness=.7,use_absorbing_fuzz_fibers=t,**F),D(use_ltc_sheen=t,fuzz_roughness=.3,**F),D(use_ltc_sheen=t,fuzz_roughness=.8,**F)],[key,env])
S=dict(albedo='Rgb(.8,.5,.35)',bssrdf=2,specular=0)
P=dict(S,walk_input=1)
scene('skin',[D(walk_distance_mm='Rgb(2,.8,.4)',**P),D(walk_distance_mm='Rgb(.2,.08,.04)',**dict(P,specular=1,roughness=.4)),D(walk_distance_mm='Rgb(1,.4,.2)',show_clearcoat=t,**P),D(walk_distance_mm='Rgb(1,.4,.2)',show_fuzz=t,diffuse_transmission_color='Rgb(.2,.1,.1)',**P)],[key,env])
scene('skin2',[D(walk_input=1,walk_distance_mm='Rgb(60,30,15)',**S),D(walk_input=1,walk_distance_mm='Rgb(60,30,15)',walk_anisotropy=.7,walk_exit_ior=1.4,**S),D(walk_input=2,walk_distance_mm='Rgb(60,30,15)',**S)],[key,env])
W=dict(albedo='Rgb(1,1,1)',bssrdf=2,specular=0)
scene('skin-white',[D(scattering_radius=.05,**W),D(scattering_radius=.5,**W),D(walk_input=1,walk_distance_mm='Rgb(60,30,15)',**W),D(walk_input=2,walk_distance_mm='Rgb(60,30,15)',**dict(W,albedo='Rgb(.9,.9,.9)'))],[env],floor=D(albedo='Rgb(0,0,0)',specular=0))
scene('skin-key',[D(scattering_radius=.05,**S),D(scattering_radius=.5,**S),D(walk_input=1,walk_distance_mm='Rgb(60,30,15)',**S),D(walk_input=2,walk_distance_mm='Rgb(60,30,15)',**S)],[key],floor=D(albedo='Rgb(0,0,0)',specular=0))
blk=D(albedo='Rgb(0,0,0)',specular=0); m1=dict(W,walk_input=1)
scene('ref-w',[D(albedo='Rgb(1,1,1)',specular=0),D(**dict(m1,walk_distance_mm='Rgb(.5,.5,.5)')),D(**dict(m1,walk_distance_mm='Rgb(5,5,5)')),D(**dict(m1,walk_distance_mm='Rgb(15,15,15)'))],[env],floor=blk)
scene('ref-l',[D(albedo='Rgb(.8,.5,.35)',specular=0),D(scattering_radius=.002,**S),D(scattering_radius=.01,**S),D(walk_input=1,walk_distance_mm='Rgb(1,1,1)',**S)],[key],floor=blk)
scene('ref-4',[D(albedo='Rgb(1,1,1)',specular=0)]*4,[env],floor=blk)
for i,mm in enumerate((.5,5,15)): scene('one%d'%i,[D(**dict(m1,walk_distance_mm='Rgb(%g,%g,%g)'%(mm,mm,mm)))],[env],floor=blk)
scene('oneL',[D(albedo='Rgb(1,1,1)',specular=0)],[env],floor=blk)
lam=D(albedo='Rgb(1,1,1)',specular=0); w5=D(**dict(m1,walk_distance_mm='Rgb(5,5,5)'))
scene('nb1',[lam,lam,w5,lam],[env],floor=blk)
scene('nb2',[w5,w5,lam,w5],[env],floor=blk)
glow=D(albedo='Rgb(0,0,0)',specular=0,show_emission=t,emission='Rgb(1,1,1)'); dim=('EnvLight','["intensity"]=.0001')
scene('nb3',[glow,w5,lam,glow],[dim],floor=blk)

# batch 48, second round: brushed and measured metal, cutouts, light shaping, spots and filters
B=dict(metallic=1,metallic_color='Rgb(.9,.6,.3)')
scene('brushed',[D(anisotropy=.7,roughness=.5,**B),D(anisotropy=-.8,roughness=.6,shading_tangent='Vec2(.6,.8)',**B),D(anisotropy=.6,roughness=.5,albedo=g),D(metallic=1,metal_optics=2,anisotropy=.5,roughness=.4)],[key,env])
scene('optics',[D(metallic=1,metal_optics=2,roughness=.2),D(metallic=1,metal_optics=4,roughness=.7),D(metallic=1,metal_optics=1,metal_eta='Vec3(.2,.9,1.1)',metal_k='Vec3(3.9,2.45,2.14)',roughness=.4),D(metallic=1,metal_optics=5,film_target=1,film_thickness_nm=300,roughness=.3)],[key,env])
scene('presence',[D(albedo=g,presence=.5),D(albedo=g,presence=.2,specular=0),D(specular=0,albedo=g,presence=0),U(diffuseColor=g,opacity=.4,opacityThreshold=.5)],[key,env])
kp=(key[0],key[1]+',["presence_shadows"]=1')
scene('presence2',[D(albedo=g,presence=.5),D(albedo=g,presence=.2,specular=0),D(specular=0,albedo=g,presence=.8),D(albedo=g)],[kp,env])
top='["node_xform"]=rotate(-70,1,0,0)*translate(0,2.6,.9)'
def light(n,t,a): scene('s-'+n,m,[(t,top+','+a)],floor=D(albedo='Rgb(.5,.5,.5)',specular=0))
light('spread','RectLight','["width"]=1,["height"]=.6,["intensity"]=30,["spread"]=.3')
light('dspread','DiskLight','["radius"]=.6,["intensity"]=30,["spread"]=.3')
light('shape','RectLight','["width"]=1,["height"]=.6,["intensity"]=30,["spread"]=.5,["use_shaping"]=true,["emission_focus"]=3,["focus_tint"]=Rgb(.3,.1,0),["cone_softness"]=.5')
light('ball','SphereLight','["radius"]=.3,["intensity"]=30,["use_shaping"]=true,["emission_focus"]=2,["cone_angle"]=60,["cone_softness"]=.4')
light('spot','SpotLight','["lens_radius"]=.2,["aspect_ratio"]=1.5,["focal_plane_distance"]=2.5,["outer_cone_angle"]=50,["inner_cone_angle"]=30,["intensity"]=60')
light('spot2','SpotLight','["lens_radius"]=.5,["focal_plane_distance"]=6,["outer_cone_angle"]=40,["inner_cone_angle"]=10,["intensity"]=20,["angle_falloff_type"]=4')
light('shadow','RectLight','["width"]=1,["height"]=.6,["intensity"]=10,["min_shadow_distance"]=.5,["max_shadow_distance"]=2')
import re
def filtered(n,decl,names):
    scene('f-'+n,m,[('RectLight',top+',["width"]=1,["height"]=.6,["intensity"]=12'),env])
    s=open(f'f-{n}.rdla').read()
    i=s.index('RectLight("/l0"){')
    s=s[:i]+decl+'\n'+s[i:]
    s=s.replace('["intensity"]=12}','["intensity"]=12,["light_filters"]={%s}}'%','.join(names))
    open(f'f-{n}.rdla','w').write(s)
at='["node_xform"]=translate(-.4,.6,.2)'
filtered('decay','DecayLightFilter("/d"){["falloff_near"]=true,["falloff_far"]=true,["near_start"]=1,["near_end"]=2,["far_start"]=2.3,["far_end"]=4}\nIntensityLightFilter("/i"){["color"]=Rgb(1,.6,.4),["exposure"]=1}',['DecayLightFilter("/d")','IntensityLightFilter("/i")'])
filtered('rod','RodLightFilter("/r"){%s,["width"]=.6,["height"]=.6,["depth"]=.6,["radius"]=.1,["edge"]=.5,["color"]=Rgb(.1,.2,.8)}'%at,['RodLightFilter("/r")'])
filtered('barn','BarnDoorLightFilter("/b"){["use_light_xform"]=true,["projector_focal_distance"]=2,["projector_width"]=.4,["projector_height"]=.3,["edge"]=.3,["radius"]=.2}',['BarnDoorLightFilter("/b")'])
filtered('ramp','ColorRampLightFilter("/c"){["begin_distance"]=1.5,["end_distance"]=3.5,["colors"]={Rgb(1,.2,.1),Rgb(.1,1,.2),Rgb(.2,.3,1)},["distances"]={0,.5,1},["interpolation_types"]={1,4,1}}',['ColorRampLightFilter("/c")'])

# which light causes the brushed metal difference
_b=[D(anisotropy=.7,roughness=.5,**B),D(anisotropy=-.8,roughness=.6,shading_tangent='Vec2(.6,.8)',**B),D(roughness=.5,specular_model=0,**B),D(anisotropy=.01,roughness=.5,**B)]
scene('brK',_b,[key]); scene('brE',_b,[env])
scene('brB',_b,[key,env])

scene('glassk',[D(specular=1,transmission=1,roughness=r,albedo=g) for r in(0,.3,.6)]+[D(specular=1,transmission=1,roughness=.3,thin_geometry=t,transmission_color='Rgb(.5,.8,.6)')],[key])
scene('glasse',[D(specular=1,transmission=1,roughness=r,albedo=g) for r in(0,.3,.6)]+[D(specular=1,transmission=1,roughness=.3,thin_geometry=t,transmission_color='Rgb(.5,.8,.6)')],[env])

# cylinder light, opacity and porous diffuse
g='Rgb(.6,.5,.4)'
top='["node_xform"]=rotate(90,0,0,1)*translate(0,2,1)'
env=('EnvLight','["intensity"]=.4')
key=('RectLight','["node_xform"]=rotate(-50,1,0,0)*translate(0,3,2.5),["width"]=1.5,["height"]=1.5,["intensity"]=8')
m=[D(albedo=g,specular=0),D(albedo=g,roughness=.3),D(albedo=g,roughness=.1),U(diffuseColor=g,roughness=.4)]
scene('l-cyl',m,[('CylinderLight',top+',["radius"]=.15,["height"]=1.6,["intensity"]=12')])
scene('u-opacity',[U(diffuseColor=g,opacity=.3,roughness=.3),U(diffuseColor=g,opacity=0,roughness=.1),U(diffuseColor=g,opacity=.6,roughness=.5,metallic=.4),U(diffuseColor=g,opacity=.5,roughness=.6)],[key,env])
scene('porous',[D(albedo=g,specular=0,use_porous_diffuse='true',diffuse_roughness=1),D(albedo=g,specular=0,use_porous_diffuse='true',diffuse_roughness=.4),D(albedo='Rgb(.9,.4,.1)',roughness=.4,use_porous_diffuse='true',diffuse_roughness=.7),D(albedo=g,use_porous_diffuse='true',diffuse_roughness=.5,show_clearcoat='true',clearcoat=1)],[key,env])

# physical layers
g='Rgb(.6,.5,.4)'
top='["node_xform"]=rotate(90,0,0,1)*translate(0,2,1)'
env=('EnvLight','["intensity"]=.4')
key=('RectLight','["node_xform"]=rotate(-50,1,0,0)*translate(0,3,2.5),["width"]=1.5,["height"]=1.5,["intensity"]=8')
t='true'
def Y(base,*layers):
    a=dict(specular=0,physical_layers=t,layer_walk=t); a.update(base)
    for i,l in enumerate(layers):
        a['layer_%d_mask'%(i+1)]=1
        for k,v in l.items(): a['layer_%d_%s'%(i+1,k)]=v
    return D(**a)
o=dict(albedo='Rgb(.7,.25,.1)')
lac=dict(ior=1.5,roughness=.25,thickness_mm=.2,absorption='Rgb(.6,.8,.3)')
milk=dict(ior=1.3,roughness=.5,thickness_mm=.1,scattering='Rgb(6,6,9)',phase=.3)
part=lambda n:dict(ior=1.4,roughness=.1,thickness_mm=1,scattering='Rgb(2,2,2)',particles=n,particle_roughness=.25)
met=dict(metallic=1,specular=1,metallic_color='Rgb(.95,.64,.4)',roughness=.35,anisotropy=.8)
scene('ly1',[Y(o,lac),Y(o,lac,milk),Y(o,dict(lac,mask=.5)),Y(o,dict(lac,anisotropy=.7,roughness=.4))],[key,env])
scene('ly2',[Y(o,part(0)),Y(o,part(1)),Y(o,part(2)),Y(o,milk,lac,dict(lac,absorption='Rgb(.3,.5,.9)',ior=1.7))],[key,env])
scene('ly3',[Y(met,lac),Y(dict(met,anisotropy=0,roughness=.2),lac,milk),Y(dict(met,anisotropy=-.5),dict(lac,mask=.4,roughness=.05)),D(albedo='Rgb(.6,.5,.4)')],[key,env])
# all energy comes back
w=dict(albedo='Rgb(1,1,1)'); clear=dict(ior=1.5,roughness=.4,thickness_mm=.2); cloud=dict(ior=1.4,roughness=.3,thickness_mm=.5,scattering='Rgb(3,3,3)')
scene('lyF',[Y(w,clear),Y(w,cloud),Y(w,cloud,clear),D(albedo='Rgb(1,1,1)',specular=0)],[('EnvLight','["intensity"]=1')],floor=D(albedo='Rgb(0,0,0)',specular=0))

# instances, turned and stretched, of two shapes with two levels
# With use_reference_attributes, the default, every instance has a value of its own and native Metal refuses.
def instanced(name,nested,own='false',epsilon=None):
    scene(name,[D(albedo=g,roughness=.3),D(metallic=1,metallic_color='Rgb(.9,.6,.3)',roughness=.3,anisotropy=.6)],[key,env])
    s=open(name+'.rdla').read(); refs='{RdlMeshGeometry("/g0"),RdlMeshGeometry("/g1")}'
    inst='RdlInstancerGeometry("/many"){["use_reference_attributes"]='+own+',["references"]=%s,["ref_indices"]={0,1,0,1},["positions"]={Vec3(-1.4,0,0),Vec3(-.4,.1,.3),Vec3(.8,0,-.6),Vec3(1.2,.2,.5)},["orientations"]={Vec4(0,0,0,1),Vec4(.2588,0,0,.9659),Vec4(0,.3827,0,.9239),Vec4(0,0,.3827,.9239)},["scales"]={Vec3(1,1,1),Vec3(.7,1.3,.6),Vec3(1.4,.6,1),Vec3(.8,.8,.8)}}\n'%refs
    top='RdlInstancerGeometry("/many")'; more=[top]
    if nested:
        inst+='RdlInstancerGeometry("/group"){["use_reference_attributes"]='+own+',["instance_level"]=1,["references"]={RdlInstancerGeometry("/many")},["positions"]={Vec3(-.8,0,-.8),Vec3(.8,.3,.4)},["orientations"]={Vec4(0,.3827,0,.9239),Vec4(0,-.2588,0,.9659)},["scales"]={Vec3(.8,.8,.8),Vec3(.5,.7,.5)}}\n'
        more.append('RdlInstancerGeometry("/group")')
    if epsilon is not None:
        # Distinguish an explicit inner override from the outer instancer's zero.
        for i,value in enumerate(epsilon):
            start='RdlMeshGeometry("/g%d"){' % i
            s=s.replace(start,start+'["shadow_ray_epsilon"]=%g,' % value)
    i=s.index('GeometrySet("/geo")'); s=s[:i]+inst+s[i:]
    s=s.replace('GeometrySet("/geo"){','GeometrySet("/geo"){%s,'%','.join(more))
    s=s.replace('Layer("/layer"){','Layer("/layer"){'+''.join('{%s,"",DwaBaseMaterial("/m0"),LightSet("/ls"),undef(),undef()},'%q for q in more))
    open(name+'.rdla','w').write(s)
instanced('i-one',False); instanced('i-two',True); instanced('i-default',False,'true')
instanced('i-nested',True,'true')
instanced('i-offset',True,'true',(1.1,0.0))

# filters inside a combined one
top='["node_xform"]=rotate(-70,1,0,0)*translate(0,2.6,.9)'
m=[D(albedo=g,roughness=.3),D(albedo=g,specular=0),D(metallic=1,roughness=.3)]
_in='DecayLightFilter("/d"){["falloff_far"]=true,["far_start"]=1.8,["far_end"]=3.5}\nColorRampLightFilter("/c"){["begin_distance"]=1.5,["end_distance"]=3.5,["colors"]={Rgb(1,.2,.1),Rgb(.1,1,.2)},["distances"]={0,1},["interpolation_types"]={1,1}}\n'
for _k,_n in enumerate(('multiply','min','max','add','subtract')):
    filtered('combine-'+_n,_in+'CombineLightFilter("/x"){["mode"]=%d,["light_filters"]={DecayLightFilter("/d"),ColorRampLightFilter("/c")}}'%_k,['CombineLightFilter("/x")'])

# visibility flags, one side only, and a ball that sees one of two lights
scene('flags',[D(albedo=g,roughness=.3)]*5,[key,env])
s=open('flags.rdla').read()
for _i,_a in enumerate(('["visible_shadow"]=false','["visible_in_camera"]=false','["visible_diffuse_reflection"]=false,["visible_glossy_reflection"]=false','["side_type"]=1,["reverse_normals"]=true')):
    s=s.replace('RdlMeshGeometry("/g%d"){'%_i,'RdlMeshGeometry("/g%d"){%s,'%(_i,_a))
s=s.replace('GeometrySet("/geo")','LightSet("/one"){EnvLight("/l1")}\nGeometrySet("/geo")',1).replace('DwaBaseMaterial("/m4"),LightSet("/ls")','DwaBaseMaterial("/m4"),LightSet("/one")')
open('flags.rdla','w').write(s)

# Native material map slots: constant folding, image bindings and nested blends.
picture('tx/blend-mask.exr',64,64,'--fill:top=.8,.1,.15:bottom=.2,.9,1','64x64')
image_map = 'ImageMap("/image"){["texture"]="tx/blend-mask.exr",["source_color_space"]="raw"}\n'
constant_maps = (
    'ConstantScalarMap("/scalar"){["scalar_value"]=.5}\n'
    'ConstantColorMap("/color"){["color_value"]=Rgb(.25,.5,.75)}\n'
)
scene('map-constants',[
    D(albedo='bind(ConstantColorMap("/color"),Rgb(.8,.5,.4))',
      roughness='bind(ConstantScalarMap("/scalar"),.8)'),
    D(albedo='bind(ConstantScalarMap("/scalar"),Rgb(.8,.6,.4))',specular=0),
],[key,env],maps=constant_maps)
scene('map-constants-ref',[
    D(albedo='Rgb(.2,.25,.3)',roughness=.4),
    D(albedo='Rgb(.4,.3,.2)',specular=0),
],[key,env])
scene('map-image',[D(albedo='bind(ImageMap("/image"),Rgb(.8,.9,1))',specular=0)],[key,env],maps=image_map)

blend_maps = image_map + constant_maps + (
    'BlendMap("/inner"){["color_A"]=bind(ImageMap("/image"),Rgb(.8,.3,.2)),'
    '["color_B"]=bind(ConstantColorMap("/color"),Rgb(1,.7,.5)),'
    '["blend_amount"]=bind(ImageMap("/image"),.9),'
    '["threshold_min"]=.35,["threshold_max"]=.57,["blend_type"]=1}\n'
    'BlendMap("/outer"){["color_A"]=bind(BlendMap("/inner"),Rgb(.8,.9,1)),'
    '["color_B"]=bind(ConstantScalarMap("/scalar"),Rgb(.15,.55,.3)),["blend_amount"]=.35}\n'
    'BlendMap("/step"){["color_A"]=Rgb(.8,.2,.1),["color_B"]=Rgb(.1,.2,.8),'
    '["blend_amount"]=bind(ImageMap("/image"),.9),["threshold_min"]=.46,["threshold_max"]=.46}\n'
)
scene('map-blend',[
    D(albedo='bind(BlendMap("/outer"),Rgb(.9,.7,1))',specular=0),
    D(albedo='bind(BlendMap("/step"),Rgb(1,1,1))',specular=0),
    D(albedo='Rgb(.5,.45,.4)',roughness='bind(BlendMap("/inner"),.8)'),
],[key,env],maps=blend_maps)

bound_threshold = constant_maps + (
    'BlendMap("/threshold"){["color_A"]=Rgb(.6,.2,.1),["color_B"]=Rgb(.1,.4,.8),'
    '["threshold_min"]=bind(ConstantScalarMap("/scalar"),.4)}\n'
)
scene('map-blend-fallback',[D(albedo='bind(BlendMap("/threshold"),Rgb(1,1,1))',specular=0)],
      [key,env],maps=bound_threshold)
deep_blend = 'BlendMap("/blend0"){["color_A"]=Rgb(.8,.1,.2),["color_B"]=Rgb(.1,.4,.8)}\n'
for i in range(1,10):
    deep_blend += (
        f'BlendMap("/blend{i}"){{["color_A"]=bind(BlendMap("/blend{i-1}"),Rgb(.9,.8,1)),'
        '["color_B"]=Rgb(.4,.3,.2)}\n'
    )
scene('map-blend-deep',[D(albedo='bind(BlendMap("/blend9"),Rgb(1,1,1))',specular=0)],
      [key,env],maps=deep_blend)
"""Append native map regressions in the namespace created by scenes.py."""


def map_node(kind, path, **attrs):
    fields = ','.join(f'["{name}"]={value}' for name, value in attrs.items())
    return f'{kind}("/{path}"){{{fields}}}\n'


def map_bind(kind, path, value='Rgb(1,1,1)'):
    return f'bind({kind}("/{path}"),{value})'


def map_ball(albedo):
    return D(albedo=albedo, specular=0)


corrections = (
    map_node('ColorCorrectGainOffsetMap', 'gain', input='Rgb(.2,.3,.4)',
             use_per_channel_gain_offset='true', gain_r=2, gain_g=.5, gain_b=1,
             offset_r=.1, offset_g=.04, offset_b=.06, mix=.5)
    + map_node('ColorCorrectGammaMap', 'gamma', input='Rgb(.04,.16,.36)', gamma=2)
    + map_node('ColorCorrectMap', 'correction', input='Rgb(.2,.5,.8)', saturation=0,
               contrast=-.5, gain=2, offset=-.25, clamp_max=.65)
    + map_node('ColorCorrectMap', 'zero', input='Rgb(.25,.5,.75)', mix=0, clamp_max=.1)
)
scene('map-color-correction', [map_ball(map_bind(kind, path)) for kind, path in (
    ('ColorCorrectGainOffsetMap', 'gain'), ('ColorCorrectGammaMap', 'gamma'),
    ('ColorCorrectMap', 'correction'), ('ColorCorrectMap', 'zero'),
)], [key, env], maps=corrections)
scene('map-color-correction-ref', [map_ball(rgb) for rgb in (
    'Rgb(.35,.245,.43)', 'Rgb(.2,.4,.6)', 'Rgb(.65,.65,.65)', 'Rgb(.25,.5,.75)',
)], [key, env])

arith = (
    map_node('OpMap', 'add', operation=0, op1='Rgb(.2,.3,.4)', op1_factor=2,
             op2='Rgb(.3,.4,.5)', op2_factor=.5)
    + map_node('OpMap', 'power', operation=6, op1=map_bind('OpMap', 'add'),
               op2='Rgb(2,1,.5)', clamp='true')
    + map_node('OpMap', 'divide', operation=3, op1='Rgb(.2,.3,.4)', op2='Rgb(.5,.6,.8)')
    + map_node('ClampMap', 'range', input=map_bind('OpMap', 'divide'), clamp_min=.42, clamp_max=.49)
)
scene('map-arithmetic', [map_ball(map_bind(kind, path)) for kind, path in (
    ('OpMap', 'add'), ('OpMap', 'power'), ('OpMap', 'divide'), ('ClampMap', 'range'),
)], [key, env], maps=arith)
scene('map-arithmetic-ref', [map_ball(rgb) for rgb in (
    'Rgb(.55,.8,1.05)', 'Rgb(.3025,.8,1)', 'Rgb(.4,.5,.5)', 'Rgb(.42,.49,.49)',
)], [key, env])

texture_graph = image_map + constant_maps + (
    map_node('ColorCorrectGainOffsetMap', 'textured', input=map_bind('ImageMap', 'image'),
             gain=map_bind('ConstantScalarMap', 'scalar', '1.5'), mix=map_bind('ImageMap', 'image', '.9'))
    + map_node('ColorCorrectHueShiftMap', 'hue', input=map_bind('ColorCorrectGainOffsetMap', 'textured'),
               hue_shift=-.33333333)
    + map_node('OpMap', 'textured-multiply', operation=2, op1=map_bind('ColorCorrectHueShiftMap', 'hue'),
               op2='Rgb(.9,.6,1)', op2_factor=map_bind('ConstantColorMap', 'color', '1.5'))
)
scene('map-graph-texture', [
    map_ball(map_bind('ColorCorrectGainOffsetMap', 'textured')),
    map_ball(map_bind('ColorCorrectHueShiftMap', 'hue')),
    map_ball(map_bind('OpMap', 'textured-multiply', 'Rgb(.8,.7,1)')),
    D(albedo='Rgb(.65,.55,.45)', roughness=map_bind('OpMap', 'textured-multiply', '.8')),
], [key, env], maps=texture_graph)

materialx = (
    map_node('ND_multiply_color3FA', 'mx-product', in1='Rgb(.2,.4,.6)', in2=2)
    + map_node('ND_add_float', 'mx-sum', in1=.2, in2=.3)
    + map_node('ND_invert_color3FA', 'mx-invert', **{'in': map_bind('ND_multiply_color3FA', 'mx-product'),
               'amount': map_bind('ND_add_float', 'mx-sum', '2')})
    + map_node('ND_clamp_color3FA', 'mx-clamp', **{'in': map_bind('ND_invert_color3FA', 'mx-invert'),
               'low': .1, 'high': .5})
)
scene('map-materialx-arithmetic', [
    map_ball(map_bind('ND_multiply_color3FA', 'mx-product')),
    map_ball(map_bind('ND_add_float', 'mx-sum')),
    map_ball(map_bind('ND_invert_color3FA', 'mx-invert')),
    map_ball(map_bind('ND_clamp_color3FA', 'mx-clamp')),
], [key, env], maps=materialx)
scene('map-materialx-arithmetic-ref', [map_ball(rgb) for rgb in (
    'Rgb(.4,.8,1.2)', 'Rgb(.5,.5,.5)', 'Rgb(.6,.2,-.2)', 'Rgb(.5,.2,.1)',
)], [key, env])

unsupported = map_node('OpMap', 'cross', operation=7, op1='Rgb(1,0,0)', op2='Rgb(0,1,0)')
scene('map-arithmetic-fallback', [map_ball(map_bind('OpMap', 'cross'))], [key, env], maps=unsupported)
"""Append to the native scenes.py fixture generator."""

picture('tx/film-thickness.exr', 64, 64,
        '--fill:top=0,0,0:bottom=1,1,1', '64x64')
film_map = 'ImageMap("/filmMap"){["texture"]="tx/film-thickness.exr",["source_color_space"]="raw"}\n'
film_bound = 'bind(ImageMap("/filmMap"),1000)'
film_metals = [
    dict(metallic=1, metal_optics=2, roughness=.25),
    dict(metallic=1, metal_optics=1, roughness=.28),
    dict(metallic=1, metallic_color='Rgb(.8,.45,.2)', metallic_edge_color='Rgb(.9,.7,.5)', roughness=.32),
    dict(metallic=.55, metal_optics=4, albedo='Rgb(.4,.6,.8)', roughness=.35),
]
scene('film-metals', [
    D(film_target=1, film_thickness_nm=thickness, film_ior=ior, **metal)
    for metal, thickness, ior in zip(film_metals, [320, film_bound, 590, film_bound], [1.4, 1.65, 1.4, 2.2])
], [key, env], maps=film_map)

film_dielectrics = [
    dict(albedo='Rgb(.45,.35,.3)', roughness=.2, refractive_index=1.65),
    dict(albedo='Rgb(.45,.35,.3)', roughness=.35, refractive_index=1.5),
    dict(albedo='Rgb(.45,.35,.3)', specular=0, show_clearcoat='true', clearcoat=1,
         clearcoat_bending='false', clearcoat_roughness=.15, clearcoat_refractive_index=1.6),
    dict(albedo='Rgb(0,0,0)', show_transmission='true', transmission=1, roughness=.13),
]
scene('film-dielectrics', [
    D(film_target=target, film_thickness_nm=thickness, film_ior=ior, **dielectric)
    for dielectric, target, thickness, ior in zip(
        film_dielectrics, [1, 1, 2, 1], [320, film_bound, film_bound, 485], [1.8, 2.1, 1.9, 1.6])
], [key, env], maps=film_map)

film_zero_materials = [film_metals[0], film_metals[2], *film_dielectrics[:1], film_dielectrics[2]]
scene('film-off', [D(**m) for m in film_zero_materials], [key, env])
scene('film-zero', [
    D(film_target=target, film_thickness_nm=0, **m)
    for m, target in zip(film_zero_materials, [1, 1, 1, 2])
], [key, env])
# Render-space layer normals, including a zero default replaced by a map.
scene('lyNormals', [
    Y(o,dict(lac,normal='Vec3(.2,.3,1)')),
    Y(o,dict(lac,normal='Vec3(0,0,-1)'),dict(milk,normal='Vec3(.6,0,1)')),
    Y(met,dict(lac,anisotropy=.65,normal='Vec3(-.25,.4,1)')),
    Y(o,dict(lac,normal='bind(ConstantColorMap("/layerNormal"),Vec3(0,0,0))'))
], [key,env], maps='ConstantColorMap("/layerNormal"){["color_value"]=Rgb(.2,.3,1)}\n')
inner = 'CombineLightFilter("/inner"){["mode"]=3,["light_filters"]={DecayLightFilter("/d"),ColorRampLightFilter("/c")}}\n'
outer = 'CombineLightFilter("/outer"){["mode"]=4,["light_filters"]={CombineLightFilter("/inner"),DecayLightFilter("/d")}}\n'
filtered('combine-nested',_in+inner+outer,['CombineLightFilter("/outer")'])

for curve in (1, 2, 3):
    light('shadow-curve-%d'%curve,'RectLight',
          '["width"]=1,["height"]=.6,["intensity"]=10,["clear_radius"]=1.5,'
          '["clear_radius_falloff_distance"]=2.5,["clear_radius_interpolation_type"]=%d'%curve)

# Directional normal AA with prescribed covariance and with filtered slope moments.
variance_metal = dict(metallic=1, metallic_color='Rgb(.8,.65,.45)', roughness=.24)
variance_controls = dict(normal_AA_strategy=2, normal_variance='Vec3(.17,.05,-.06)')
scene('normal-variance-constant', [
    D(**variance_metal, **variance_controls),
    D(**variance_metal, normal_AA_strategy=2, normal_variance='Vec3(.05,.17,.06)'),
    D(**variance_metal, **variance_controls, anisotropy=.55,
      secondary_specular=.4, secondary_roughness=.55, specular_model=0),
], [key, env])
scene('normal-variance-zero', [
    D(**variance_metal, normal_AA_strategy=2),
    D(**variance_metal, **variance_controls, normal_AA_dial=0),
], [key, env])
scene('normal-variance-zero-ref', [D(**variance_metal)] * 2, [key, env])
scene('normal-variance-mixed-fallback', [
    D(**(variance_metal | dict(metallic=.6)), **variance_controls),
], [key, env])

subprocess.run(['oiiotool', '--pattern',
                'checker:width=2:height=512:color1=.2,.4,.9:color2=.8,.6,.9',
                '512x512', '3', '-d', 'half', '-otex', 'tx/variance-normal.tx'], check=True)
subprocess.run(['oiiotool', 'tx/variance-normal.tx', '--mulc', '2', '--subc', '1',
                '-d', 'half', '-o', 'tx/variance-signed.exr'], check=True)
subprocess.run(['maketx', '--bumpslopes', '--bumpformat', 'normal', 'tx/variance-signed.exr',
                '-o', 'tx/variance-moments.tx'], check=True)
os.remove('tx/variance-signed.exr')
variance_maps = (
    'ImageNormalMap("/varianceNormal"){["tangent_space_normal_texture"]="tx/variance-normal.tx"}\n'
    'NormalVarianceMap("/moments"){["texture"]="tx/variance-moments.tx"}\n'
)
for variant, filtering in [('texture', 2), ('texture-ref', 0)]:
    scene('normal-variance-' + variant, [
        D(**variance_metal, input_normal='ImageNormalMap("/varianceNormal")',
          normal_AA_strategy=filtering, normal_variance='bind(NormalVarianceMap("/moments"))'),
    ], [key, env], maps=variance_maps)

# Scalar binding averages RGB even when a constant map folds at export.
for label, value in [('folded', 'bind(ConstantColorMap("/rgbThickness"),300)'), ('reference', 200)]:
    scene('film-'+label, [D(film_target=1, film_thickness_nm=value, film_ior=1.6,
                            metallic=1, metal_optics=2, roughness=.35)], [key, env],
          maps='ConstantColorMap("/rgbThickness"){["color_value"]=Rgb(0,1,1)}\n')

# Compare explicit covariance with an input normal in both CPU modes.
picture('tx/flat.tx',32,32,'--fill:color=.5,.5,1','32x32')
flat = 'ImageNormalMap("/flat"){["tangent_space_normal_texture"]="tx/flat.tx"}\n'
scene('variance-bound', [D(**variance_metal, input_normal='ImageNormalMap("/flat")',
                            **variance_controls)], [key,env], maps=flat)

# WalkInterior keeps entry st and changes P at collisions.
def interior(**params):
    return D(albedo='Rgb(.8,.5,.35)',bssrdf=2,specular=0,walk_input=1,
             walk_distance_mm='Rgb(60,30,15)', **params)
walkmap='ImageMap("/inside"){["texture"]="tx/film-thickness.exr",["source_color_space"]="raw"}\n'
scene('walk-interior', [
    interior(walk_interior_density=.35),
    interior(walk_interior_color='Rgb(.35,.8,.65)'),
    interior(walk_interior_density='bind(ImageMap("/inside"),.75)'),
    interior(walk_interior_color='bind(ImageMap("/inside"),Rgb(.8,.9,.7))')
], [key,env], maps=walkmap)
scene('walk-fibers', [
    interior(walk_fibers=.85),
    interior(walk_fibers=.85,walk_fiber_direction='Vec3(1,0,0)'),
    interior(walk_fibers=.6,walk_interior_density=.6,walk_interior_color='Rgb(.6,.9,.7)'),
    interior(walk_fibers=.7,walk_fiber_direction='bind(ConstantColorMap("/axis"),Vec3(0,0,0))')
], [key,env], maps='ConstantColorMap("/axis"){["color_value"]=Rgb(.7,.3,.2)}\n')

# A raw-moment cache entry cannot satisfy a color-map request, in either order.
shared_moments = [
    D(**variance_metal, input_normal='ImageNormalMap("/varianceNormal")',
      normal_AA_strategy=2, normal_variance='bind(NormalVarianceMap("/moments"))'),
    interior(walk_interior_color='bind(NormalVarianceMap("/moments"),Rgb(1,1,1))')
]
for order in [1,-1]:
    scene('moments-order-%d'%order, shared_moments[::order], [key,env], maps=variance_maps)

# Lossless interior and aligned media in a uniform environment.
def walk_white(**params):
    return D(albedo='Rgb(1,1,1)', specular=0, bssrdf=2, walk_input=2,
             walk_distance_mm='Rgb(60,60,60)', **params)
scene('walk-furnace', [walk_white(), walk_white(walk_interior_density=.25),
                        walk_white(walk_fibers=.8), walk_white(walk_fibers=.8,walk_interior_density=.3)],
      [('EnvLight','["intensity"]=1')],floor=D(albedo='Rgb(1,1,1)',specular=0))
