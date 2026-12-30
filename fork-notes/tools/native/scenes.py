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

# State-driven programs and the two physical layer exit models.
state_maps = (
    'AttributeMap("/pos"){["map_type"]=1}\n'
    'AttributeMap("/st"){["map_type"]=2}\n'
    'AttributeMap("/shade"){["map_type"]=3}\n'
    'AttributeMap("/view"){["map_type"]=20}\n'
    'CheckerboardMap("/space"){["texture_coordinates"]=1,["input_texture_coordinates"]=bind(AttributeMap("/pos")),'
    '["color_A"]=Rgb(.15,.55,.3),["color_B"]=Rgb(.85,.25,.6)}\n'
    'CheckerboardMap("/uv"){["num_u_tiles"]=7,["num_v_tiles"]=5}\n'
    'BlendMap("/limits"){["color_A"]=Rgb(.2,.3,.5),["color_B"]=Rgb(.85,.4,.3),'
    '["threshold_min"]=bind(AttributeMap("/st"),.5),["threshold_max"]=1,["blend_amount"]=.5}\n')
def from_map(kind, name):
    return 'bind(%s("/%s"),Rgb(1,1,1))'%(kind,name)
scene('state-program', [D(specular=0,albedo=from_map(k,v)) for k,v in [
    ('AttributeMap','st'), ('CheckerboardMap','space'), ('CheckerboardMap','uv'),('BlendMap','limits')
]], [key,env], maps=state_maps)
scene('walk-position',[interior(walk_interior_density='bind(CheckerboardMap("/space"),1)'),
    interior(walk_interior_color=from_map('CheckerboardMap','space')),
    interior(walk_fibers=.75,walk_fiber_direction='bind(AttributeMap("/pos"))')],[key,env],maps=state_maps)
def fast(base,*layers):
    return Y(dict(base,layer_walk='false'),*layers)
dense = dict(milk,thickness_mm=2)
scene('layer-fast',[fast(o,lac),fast(o,lac,milk),fast(o,dict(lac,mask=.6)),fast(dict(met,anisotropy=0),lac)],[key,env])
scene('layer-dense',[Y(o,dense),Y(o,dict(dense,particles=1)),Y(o,dict(dense,particles=2)),Y(o,dict(milk,scattering='bind(CheckerboardMap("/space"),Rgb(145,90,90))'))],[key,env],maps=state_maps)
scene('layer-bases',[Y(dict(o,specular=1,roughness=.35),lac),Y(dict(o,use_eon='true',diffuse_roughness=.5),milk),
    Y(dict(o,show_fuzz='true',fuzz=.5),lac),Y(dict(o,show_clearcoat='true',clearcoat=.5),milk)],[key,env])
scene('layer-white',[fast(w,clear),fast(w,cloud),Y(w,dense),Y(w,clear)],[('EnvLight','["intensity"]=1')],floor=blk)


def attribute_decl(name, index):
    return ('AttributeMap("/' + name + '"){["map_type"]=0,["primitive_attribute_name"]="' + name +
            '",["primitive_attribute_type"]=%d,["default_value"]=Rgb(.15,.25,.35)}\n'%index)
def attr_ball(name):
    return D(specular=0, albedo='bind(AttributeMap("/'+name+'"),Rgb(1,1,1))')
attrs = [('glaze',3),('amount',0),('uvpair',1),('axis',2)]
scene('primvar-mesh', [attr_ball(k) for k,_ in attrs], [key,env],
      maps=''.join(attribute_decl(*a) for a in attrs))
with open('primvar-mesh.rdla') as stream:
    data = stream.read()
for j,(field,kind,value) in enumerate([('glaze','color','Rgb(.3,.55,.7)'),('amount','float','.6'),
                                        ('uvpair','vec2f','Vec2(.2,.8)'),('axis','vec3f','Vec3(.2,.1,.9)')]):
    decl='UserData("/data%d"){["%s_key"]="%s",["%s_values_0"]={%s}}\n'%(j,kind,field,kind,value)
    token='RdlMeshGeometry("/g%d"){'%j
    data=data.replace(token,decl+token+'["primitive_attributes"]={UserData("/data%d")},'%j)
with open('primvar-mesh.rdla','w') as stream:
    stream.write(data)
with open('i-two.rdla') as stream:
    data = stream.read()
import re
for j in range(2):
    data=re.sub(r'DwaBaseMaterial\("/m%d"\)\{[^\n]*'%j,
                'DwaBaseMaterial("/m%d"){%s}'%(j,attr_ball('glaze')[1]),data)
token='RdlInstancerGeometry("/many"){'
data=attribute_decl('glaze',3)+data.replace(token,
    'UserData("/paints"){["color_key"]="glaze",["color_values_0"]={Rgb(1,0,0),Rgb(0,1,0),Rgb(0,0,1),Rgb(.4,.1,.7)}}\n'+token+
    '["primitive_attributes"]={UserData("/paints")},')
with open('primvar-instance.rdla','w') as stream:
    stream.write(data)

# Per-lobe sets. Inspect the red/blue components of the diffuse and glossy
# LPEs in lightsets-split. Compare lightsets-shared against its unlinked twin.
def lightset_scene(name, balls, floor, sets, depth=5):
    lights = [
        ('EnvLight', '["intensity"]=.6,["visible_in_camera"]=0,["color"]=Rgb(1,0,0)'),
        ('EnvLight', '["intensity"]=.6,["visible_in_camera"]=0,["color"]=Rgb(0,0,1)'),
    ]
    scene(name, balls, lights, floor=floor)
    with open(name + '.rdla') as source:
        text = source.read()
    definitions = ''.join(
        'LightSet("/%s"){%s}\n' % (label, ','.join('EnvLight("/l%d")' % i for i in indices))
        for label, indices in sets.items()
    )
    text = text.replace('LightSet("/ls"){', definitions + 'LightSet("/ls"){', 1)
    text = text.replace('["max_depth"]=5', '["max_depth"]=%d' % depth, 1)
    with open(name + '.rdla', 'w') as destination:
        destination.write(text)

lightset_black = D(albedo='Rgb(0,0,0)', specular=0)
lightset_base = dict(albedo='Rgb(.6,.6,.6)', specular=1, roughness=.35)
lightset_refs = {label: 'LightSet("/%s")' % label for label in ('red', 'blue', 'both', 'empty')}
lightset_defs = dict(red=(0,), blue=(1,), both=(0, 1), empty=())
lightset_split = D(**lightset_base, diffuse_lightset=lightset_refs['red'], specular_lightset=lightset_refs['blue'])
lightset_scene('lightsets-split', [lightset_split], lightset_black, lightset_defs, depth=0)
lightset_scene('lightsets-shared', [D(**lightset_base, diffuse_lightset=lightset_refs['both'],
                                     specular_lightset=lightset_refs['both'])], lightset_black, lightset_defs, depth=0)
lightset_scene('lightsets-unlinked', [D(**lightset_base)], lightset_black, {}, depth=0)
lightset_scene('lightsets-empty', [D(**lightset_base, diffuse_lightset=lightset_refs['empty'],
                                    specular_lightset=lightset_refs['empty'])], lightset_black, lightset_defs, depth=0)
lightset_scene('lightsets-inherited', [lightset_split, lightset_split],
               D(albedo='Rgb(.6,.6,.6)', specular=0, diffuse_lightset=lightset_refs['blue']), lightset_defs)

# DWA family defaults, authored switches, and explicit DwaBase equivalents.
def dwa_family(family, **attributes):
    return 'Dwa' + family + 'Material', ','.join('["%s"]=%s' % item for item in attributes.items())

family_defaults = [dwa_family(family) for family in ('Metal', 'Emissive', 'SolidDielectric', 'Refractive')]
scene('dwa-families-defaults', family_defaults, [key, env])
scene('dwa-families-defaults-reference', [
    dwa_family('Base', metallic=1, show_diffuse='false'),
    dwa_family('Base', show_emission='true', show_specular='false', show_diffuse='false'),
    dwa_family('Base'),
    dwa_family('Base', transmission=1, show_diffuse='false'),
], [key, env])

family_metal = {'metallic color': 'Rgb(.9,.6,.3)', 'metallic_edge_color': 'Rgb(1,.9,.7)',
                'roughness': .35, 'secondary_specular': .4, 'secondary_roughness': .15}
family_solid = {'albedo': 'Rgb(.5,.4,.25)', 'use_eon': 'true', 'diffuse_roughness': .5,
                'specular': .25}
family_glass = {'transmission color': 'Rgb(.65,.8,.9)', 'roughness': .15,
                'use_independent_transmission_roughness': 'true',
                'independent_transmission_roughness': .3, 'casts_caustics': 'true'}
scene('dwa-families-controls', [
    dwa_family('Metal', **family_metal),
    dwa_family('Emissive', show_emission='false', emission='Rgb(3,2,1)'),
    dwa_family('SolidDielectric', **family_solid),
    dwa_family('Refractive', **family_glass),
], [key, env])
scene('dwa-families-controls-reference', [
    dwa_family('Base', metallic=1, show_diffuse='false', **family_metal),
    dwa_family('Base', show_specular='false', show_diffuse='false'),
    dwa_family('Base', **family_solid),
    dwa_family('Base', transmission=1, show_diffuse='false', **family_glass),
], [key, env])

scene('dwa-families-emission-map', [
    dwa_family('Emissive', emission_color='bind(CheckerboardMap("/emit"),Rgb(1,1,1))'),
    dwa_family('Emissive', emission='Rgb(0,.35,1.2)'),
    dwa_family('Emissive', emission='Rgb(.8,0,.2)'),
    dwa_family('Refractive', **{'show transmission': 'false', 'roughness': .25}),
], [key, env], maps=(
    'CheckerboardMap("/emit"){["num_u_tiles"]=7,["num_v_tiles"]=5,'
    '["color_A"]=Rgb(-.25,.35,1.2),["color_B"]=Rgb(.8,-.4,.2)}\n'
))

noise_kind = 'NoiseMap_v2'
noise_maps = (
    map_node(noise_kind, 'noise-render', space=0, seed=3, frequency_multiplier=12,
             max_level=2.5, persistence=.45, lacunarity=2.3, distortion=.7,
             bias=.45, gain=.6, color_A='Rgb(.12,.2,.3)', color_B='Rgb(.8,.66,.42)')
    + map_node(noise_kind, 'noise-rgb', space=6, seed=20, color='true', frequency_multiplier=9,
               translation='Vec3(.2,.3,.4)', rotation='Vec3(14,-21,31)', scale='Vec3(1,.6,1.3)',
               rotation_order=2, transformation_order=0, use_smoothstep='true',
               smoothstep='Vec2(.2,.8)', invert='true', amplitude=.8)
    + map_node('AttributeMap', 'noise-pos', map_type=1)
    + map_node(noise_kind, 'noise-input', space=7, seed=-2, frequency_multiplier=18, max_level=2.25,
               input_texture_coordinates='bind(AttributeMap("/noise-pos"))',
               color_A='Rgb(.2,.25,.3)', color_B=map_bind(noise_kind, 'noise-rgb'))
    + map_node(noise_kind, 'noise-origin', space=7, input_texture_coordinates='Vec3(0,0,0)')
)
scene('map-noise', [map_ball(map_bind(noise_kind, name)) for name in
                    ('noise-render', 'noise-rgb', 'noise-input', 'noise-origin')], [key, env], maps=noise_maps)
scene('walk-noise', [interior(walk_interior_density=map_bind(noise_kind, 'noise-render', '.7')),
                     interior(walk_interior_density=map_bind(noise_kind, 'noise-input', '.7')),
                     interior(walk_interior_color=map_bind(noise_kind, 'noise-render')),
                     interior(walk_interior_density=.35)], [key, env], maps=noise_maps)


# ImageNormalMap orientation. Reuse the variance test's asymmetric signed slopes,
# sampled with reduced U scale so several stripes survive the thumbnail's mip.
def normal_orientation_scene(name, transforms, texture='tx/variance-normal.tx'):
    maps, mats = [], []
    for i, transform in enumerate(transforms):
        normal = f'ImageNormalMap("/orientedNormal{i}")'
        attrs = {'tangent_space_normal_texture': f'"{texture}"', **transform}
        maps.append(normal + '{' + ','.join(f'["{attr}"]={value}' for attr, value in attrs.items()) + '}\n')
        mats.append(D(albedo='Rgb(.45,.32,.2)', roughness=.35, input_normal=normal))
    scene(name, mats, [key, env], maps=''.join(maps))


normal_orientation_scene('normal-orientation', [
    dict(scale='Vec2(.0625,1)'),
    dict(scale='Vec2(.0625,1)', rotation_angle=90),
    dict(scale='Vec2(-.0625,1)', offset='Vec2(.0625,0)'),
    dict(scale='Vec2(.0625,-1)', offset='Vec2(0,1)'),
])
normal_orientation_scene('normal-orientation-combined', [
    dict(scale='Vec2(.0625,1)', rotation_angle=37, rotation_center='Vec2(.2,.7)'),
    dict(scale='Vec2(-.0625,1)', offset='Vec2(.0625,0)', rotation_angle=37, rotation_center='Vec2(.2,.7)'),
    dict(scale='Vec2(.0625,-1)', offset='Vec2(0,1)', rotation_angle=37, rotation_center='Vec2(.2,.7)'),
])
normal_orientation_scene('normal-orientation-flat', [
    {},
    dict(scale='Vec2(-1,1)', offset='Vec2(1,0)', rotation_angle=37),
], texture='tx/flat.tx')

# Material selectors and direct-material references. Append to scenes.py.
def selector_decl(name, material):
    kind, attributes = material
    return f'{kind}("/{name}"){{{attributes}}}\n'

selector_red = D(albedo='Rgb(.75,.12,.08)', specular=0)
selector_blue = D(albedo='Rgb(.08,.2,.7)', specular=0)
selector_leaves = (
    selector_decl('selector-red', selector_red)
    + selector_decl('selector-blue', selector_blue)
    + selector_decl('selector-unused', D(presence=.25))
)

def switch_material(choice, **inputs):
    return dwa_family('Switch', choice=choice, **inputs)

switch_inputs = {
    'material0': 'DwaBaseMaterial("/selector-red")',
    'material31': 'DwaBaseMaterial("/selector-unused")',
    'material63': 'DwaBaseMaterial("/selector-blue")',
}
nested_switch = selector_decl('selector-nested', switch_material(63, **switch_inputs))
scene('material-switch', [
    switch_material(0, **switch_inputs),
    switch_material(63, **switch_inputs),
    switch_material(8, material8='DwaSwitchMaterial("/selector-nested")'),
], [key, env], maps=selector_leaves + nested_switch)
scene('material-switch-ref', [selector_red, selector_blue, selector_blue], [key, env])

def sided_card(name, center, back):
    x0, x1 = center - .43, center + .43
    corners = f'Vec3({x0},.17,0),Vec3({x1},.17,0),Vec3({x1},1.04,0),Vec3({x0},1.04,0)'
    winding = '0,3,2,1' if back else '0,1,2,3'
    uv = 'Vec2(0,0),Vec2(0,1),Vec2(1,1),Vec2(1,0)' if back else 'Vec2(0,0),Vec2(1,0),Vec2(1,1),Vec2(0,1)'
    return (f'RdlMeshGeometry("/{name}"){{["vertex_list_0"]={{{corners}}},'
            f'["vertices_by_index"]={{{winding}}},["face_vertex_count"]={{4}},'
            f'["uv_list"]={{{uv}}},["is_subd"]=false}}\n')

def sided_scene(name, materials, children=''):
    scene(name, materials, [key, env], maps=children)
    path = name + '.rdla'
    with open(path) as source:
        lines = source.readlines()
    for i, back in enumerate((False, True)):
        prefix = f'RdlMeshGeometry("/g{i}"){{'
        line = next(j for j, value in enumerate(lines) if value.startswith(prefix))
        lines[line] = sided_card(f'g{i}', (i - .5) * 1.05, back)
    with open(path, 'w') as destination:
        destination.writelines(lines)

sided_front = dict(albedo='Rgb(.7,.12,.09)', roughness=.3)
sided_back = dict(albedo='Rgb(.08,.2,.7)', roughness=.55)
sided_material = dwa_family('TwoSided', front_material='DwaBaseMaterial("/sided-front")',
                            back_material='DwaBaseMaterial("/sided-back")', fallback_specular_model=1)
def sided_leaves(**back_options):
    return (selector_decl('sided-front', D(**sided_front, specular_model=0))
            + selector_decl('sided-back', D(**sided_back, specular_model=1, **back_options)))

sided_scene('material-two-sided', [sided_material, sided_material], sided_leaves())
sided_scene('material-two-sided-ref', [
    D(**sided_front, specular_model=1, thin_geometry='true'),
    D(**sided_back, specular_model=1, thin_geometry='true'),
])
sided_scene('material-two-sided-presence-fallback', [sided_material, sided_material], sided_leaves(presence=.25))

for shape in ('Sphere', 'Cylinder'):
    for location, radius in (('inside', 5), ('outside', .6)):
        placement = 'translate(0,1,0)' if location == 'inside' else 'translate(0,3,2)'
        height = ',["height"]=9' if shape == 'Cylinder' else ''
        params = f'["node_xform"]={placement},["sidedness"]=1,["radius"]={radius},["intensity"]=4{height}'
        scene(f'l-inward-{shape.lower()}-{location}', [D(specular=0), D(specular=.5,roughness=.4)],
              [(shape+'Light', params)])

# Asymmetric type C and scaled polar angles exercise both coordinate axes.
with open('native.ies','w') as ies:
    ies.write('IESNA:LM-63-2002\nTILT=NONE\n1 -1 1 4 3 1 2 0 0 0 1 1 5\n'
              '0 30 90 180 0 90 180\n1 .35 .02 0 1 .8 .6 0 1 .2 .1 0\n')
for kind, size in [('Rect','["width"]=1,["height"]=1'), ('Disk','["radius"]=.5'),
                   ('Sphere','["radius"]=.3'), ('Spot','["lens_radius"]=.3')]:
    attrs = '["node_xform"]=rotate(-50,1,0,0)*translate(0,3,2.5),["intensity"]=8,' + size
    attrs += ',["use_ies"]=true,["ies_file"]="native.ies",["ies_angle_scale"]=.8'
    scene('ies-'+kind.lower(), [D(specular=0), D(specular=.4,roughness=.35)], [(kind+'Light',attrs)])

scene('primvar-missing', [attr_ball('missingRGB'),attr_ball('missingInt')], [key,env],
      maps=attribute_decl('missingRGB',3)+attribute_decl('missingInt',4))

for source, name in [('i-one','motion-instance'),('primvar-instance','motion-nested')]:
    with open(source+'.rdla') as stream:
        text=stream.read()
    token='RdlInstancerGeometry("/many"){'
    assert token in text
    text=text.replace(token,token+'["velocities"]={Vec3(24,0,0),Vec3(0,22,0),Vec3(-16,0,0),Vec3(0,12,10)},')
    text=text.replace('SceneVariables{','SceneVariables{["enable_motion_blur"]=true,["motion_steps"]={-.25,.25},')
    with open(name+'.rdla','w') as stream:
        stream.write(text)

import re
for source, name in [('state-program','motion-mesh'),('motion-nested','motion-both')]:
    with open(source+'.rdla') as stream:
        text=stream.read()
    if source=='state-program':
        text=text.replace('SceneVariables{','SceneVariables{["enable_motion_blur"]=true,["motion_steps"]={-.25,.25},')
    def deform(match):
        def bend(p):
            x,y,z=map(float,p.group(1).split(','))
            return f'Vec3({x+y*.6},{y*1.35},{z})'
        end=re.sub(r'Vec3\(([^)]*)\)',bend,match.group(2))
        return match.group(0)+',["vertex_list_1"]='+end
    text,n=re.subn(r'(RdlMeshGeometry\("/g\d+"\)\{\["vertex_list_0"\]=)(\{[^}]+\})',deform,text)
    assert n
    with open(name+'.rdla','w') as stream:
        stream.write(text)

# RampMap coverage, including sorted controls, scalar input and a walk using P.
ramp_kind = 'RampMap'
ramp_colors = '{Rgb(.15,.55,.8),Rgb(.8,.19,.12),Rgb(.08,.14,.21),Rgb(.8,.78,.27)}'
ramp_points = dict(positions='{.62,1,0,.29}', colors=ramp_colors)
ramp_maps = (
    map_node('AttributeMap', 'ramp-st', map_type=2)
    + map_node('AttributeMap', 'ramp-position', map_type=1)
    + map_node('ConstantColorMap', 'ramp-signal', color_value='Rgb(.15,.6,.75)')
    + map_node(ramp_kind, 'ramp-uv', **ramp_points, ramp_type=0, space=6,
               interpolations='{4,1,1,2}', uv_wave='Vec2(.06,.03)', uv_repeat='Vec2(2,1.5)')
    + map_node(ramp_kind, 'ramp-render', **ramp_points, ramp_type=1, space=0,
               interpolations='{6,1,6,6}', wrap_type=1)
    + map_node(ramp_kind, 'ramp-explicit', **ramp_points, ramp_type=3, texture_coordinates=1,
               input_texture_coordinates='bind(AttributeMap("/ramp-st"),Vec3(.7,.5,.3))',
               interpolations='{5,1,5,5}')
    + map_node(ramp_kind, 'ramp-input', **ramp_points, ramp_type=8,
               input='bind(ConstantColorMap("/ramp-signal"),.75)', interpolations='{0,1,0,3}')
    + map_node(ramp_kind, 'ramp-diagonal', **ramp_points, ramp_type=2, space=6,
               interpolations='{1,1,1,1}')
    + map_node(ramp_kind, 'ramp-circular', **ramp_points, ramp_type=4, space=6,
               interpolations='{1,1,1,1}')
    + map_node(ramp_kind, 'ramp-box', **ramp_points, ramp_type=5, space=6,
               interpolations='{1,1,1,1}')
    + map_node(ramp_kind, 'ramp-product', **ramp_points, ramp_type=6, space=6,
               interpolations='{1,1,1,1}')
    + map_node(ramp_kind, 'ramp-four-corner', **ramp_points, ramp_type=7, texture_coordinates=1,
               input_texture_coordinates='Vec3(.75,.35,0)', interpolations='{0,0,0,0}')
    + map_node(ramp_kind, 'ramp-walk-position', **ramp_points, ramp_type=1, texture_coordinates=1,
               input_texture_coordinates='bind(AttributeMap("/ramp-position"))', interpolations='{1,1,1,1}')
)
for ramp_scene, ramp_names in (
        ('map-ramp', ('ramp-uv', 'ramp-render', 'ramp-explicit', 'ramp-input')),
        ('map-ramp-shapes', ('ramp-diagonal', 'ramp-circular', 'ramp-box', 'ramp-product')),
        ('map-ramp-corner', ('ramp-four-corner',))):
    scene(ramp_scene, [map_ball(map_bind(ramp_kind, name)) for name in ramp_names],
          [key, env], maps=ramp_maps)
scene('walk-ramp', [interior(walk_interior_density=map_bind(ramp_kind, name, '.7')) for name in
                    ('ramp-render', 'ramp-walk-position', 'ramp-uv', 'ramp-input')],
      [key, env], maps=ramp_maps)

def graded(name, **settings):
    return map_node('ImageMap',name,texture='"tx/variance-normal.tx"',source_color_space='"raw"',**settings)
grade_controls = dict(saturation_enabled='true',saturation='Rgb(.6,.9,.4)',contrast_enabled='true',
                      contrast='Rgb(.7,.9,1.05)',gamma_enabled='true',gamma_adjust='Rgb(1.8,1.2,.9)',
                      gain_offset_enabled='true',gain='Rgb(.6,.7,.5)',offset_adjust='Rgb(.04,.05,.1)',
                      TMI_control_enabled='true',TMI='Vec3(.2,.25,-.2)')
grades = (map_node('AttributeMap','grade-st',map_type=2)
          + graded('grade-all', **grade_controls)
          + graded('grade-coords', texture_coordinates=2,input_texture_coordinates='bind(AttributeMap("/grade-st"))',
                   rotation_angle=35, **grade_controls)
          + graded('grade-invalid', texture_coordinates=2,input_texture_coordinates='Vec3(.2,.3,-1)')
          + graded('grade-constant', texture_coordinates=2,input_texture_coordinates='Vec3(.4,.6,0)',**grade_controls))
scene('image-grade',[map_ball(map_bind('ImageMap','grade-'+name)) for name in
                     ('all','coords','invalid','constant')], [key,env], maps=grades)

def under(**parameters):
    return D(**dict(dict(show_clearcoat='true', clearcoat=1,clearcoat_refractive_index=1.5,
                         clearcoat_roughness=.35,roughness=.4,albedo='Rgb(.7,.35,.2)'),**parameters))
scene('coat-parameters',[
    under(clearcoat_darkening='true',specular=0),
    under(clearcoat_roughening='true',roughness=.12),
    under(clearcoat_darkening='true',clearcoat_bending='false',metallic=1,metallic_color='Rgb(.8,.4,.25)'),
    under(clearcoat_darkening='true',clearcoat_roughening='true',clearcoat=.6)], [key,env])
def returns_coat(**p):
    return under(clearcoat_internal_reflections='true',clearcoat_bending='true', **p)
scene('coat-returns',[
    returns_coat(metallic=1,metallic_color='Rgb(.8,.55,.3)',roughness=.65),
    returns_coat(metallic=1,metallic_color='Rgb(.8,.55,.3)',roughness=.24),
    returns_coat(clearcoat_roughening='true',clearcoat_darkening='true'),
    returns_coat(roughness=.5,clearcoat_thickness=.5,clearcoat_attenuation_color='Rgb(.85,.5,.4)')], [key,env])
scene('coat-furnace', [returns_coat(metallic=1,metallic_color='Rgb(.99,.99,.99)',roughness=r)
                       for r in (.1,.35,.6,.85)], [('EnvLight','["intensity"]=1')],floor=D(specular=0,albedo='Rgb(0,0,0)'))

def structured_fuzz(kind, **extra):
    return D(**dict(dict(specular=0,show_fuzz='true',fuzz_structure=kind,fuzz=1,fuzz_density=1,
                         fuzz_roughness=.35,fuzz_albedo='Rgb(.72,.42,.18)',albedo='Rgb(.08,.15,.4)'),**extra))
scene('fuzz-structured',[structured_fuzz(1),structured_fuzz(2),structured_fuzz(2,fuzz_thread_angle=90),
                         structured_fuzz(1,fuzz_density=3,fuzz_roughness=.15)], [key,env])
scene('fuzz-mapped',[structured_fuzz(2, fuzz_thread_angle='bind(CheckerboardMap("/fuzz-mask"),90)',
                                     fuzz_density='bind(CheckerboardMap("/fuzz-mask"),3)'),
                     structured_fuzz(1, fuzz=.5,specular=1,roughness=.4,show_clearcoat='true'),
                     structured_fuzz(2,specular=1,metallic=1,metallic_color='Rgb(.65,.4,.15)')], [key,env],
      maps='CheckerboardMap("/fuzz-mask"){["color_A"]=Rgb(.25,.25,.25),["color_B"]=Rgb(.9,.9,.9)}\n')
scene('fuzz-furnace', [structured_fuzz(kind,fuzz_roughness=r,albedo='Rgb(1,1,1)',fuzz_albedo='Rgb(1,1,1)')
                       for kind in (1,2) for r in (.2,.75)], [('EnvLight','["intensity"]=1')],floor=D(specular=0,albedo='Rgb(0,0,0)'))

def polished(**extra):
    return under(**dict(dict(specular=0,polished_pigment='true',clearcoat_bending='true',
                             clearcoat_roughness=0,albedo='Rgb(.6,.35,.15)'),**extra))
scene('pigment', [polished(),polished(clearcoat=.4),polished(clearcoat_refractive_index=1),
                  polished(clearcoat_thickness=1,clearcoat_attenuation_color='Rgb(.95,.6,.35)')], [key,env])
scene('pigment-furnace', [polished(clearcoat_refractive_index=eta,albedo='Rgb(.99,.99,.99)')
                           for eta in (1,1.1,1.5,2.1)], [('EnvLight','["intensity"]=1')],floor=D(specular=0,albedo='Rgb(0,0,0)'))
scene('pigment-switch', [polished(clearcoat_roughness=.25),polished(clearcoat_darkening='true'),
                          polished(clearcoat='bind(CheckerboardMap("/paint"),1)')], [key,env],
      maps='CheckerboardMap("/paint"){["color_A"]=Rgb(.15,.15,.15),["color_B"]=Rgb(.85,.85,.85)}\n')

def analytic_scene(name,kind,params,extra=''):
    maps = 'CheckerboardMap("/ceramic"){["color_A"]=Rgb(.2,.6,.35),["color_B"]=Rgb(.8,.3,.1)}\n'
    scene(name,[D(specular=0,albedo='bind(CheckerboardMap("/ceramic"),Rgb(1,1,1))'),
                D(specular=.6,roughness=.35,albedo='Rgb(.3,.4,.7)')],[key,env],extra=extra,maps=maps)
    file=name+'.rdla'
    with open(file) as stream:
        data=stream.read()
    for i,attr in enumerate(params):
        obj=f'RdlMeshGeometry("/g{i}")'
        start=data.index(obj)
        end=data.index('\n',start)
        data=(data[:start]+obj+'{'+attr+'}'+data[end:]).replace(obj,f'{kind}("/g{i}")')
    with open(file,'w') as stream:
        stream.write(data)
analytic_scene('shape-spheres','SphereGeometry',[
    '["radius"]=.64,["node_xform"]=translate(-.75,.65,0)',
    '["radius"]=.68,["zmin"]=-.35,["phi_max"]=270,["node_xform"]=rotate(34,0,1,0)*translate(.8,.7,0)'])
analytic_scene('shape-boxes','BoxGeometry',[
    '["size"]=Vec3(.95,.9,.65),["node_xform"]=rotate(28,0,1,0)*translate(-.8,.46,0)',
    '["size"]=Vec3(1,.8,1),["node_xform"]=translate(.8,.4,0)'])
points=['["vertex_list_0"]={Vec3(-.7,.45,0),Vec3(-1.3,.15,.4)},["radius_list"]={.45,.15}',
        '["vertex_list_0"]={Vec3(.7,.5,0),Vec3(.1,.2,.3)},["radius_list"]={.5,.2}']
analytic_scene('shape-points','RdlPointGeometry',points)
analytic_scene('shape-point-motion','RdlPointGeometry',
               [p+',["velocity_list_0"]={Vec3(14,0,0),Vec3(0,22,0)}' for p in points],
               ',["enable_motion_blur"]=true,["motion_steps"]={-.25,.25}')

for mode in range(1,7):
    filtered('path-'+str(mode), 'IntensityLightFilter("/path"){["light_path_selection"]=%d,["color"]=Rgb(0,.3,1)}'%mode, ['IntensityLightFilter("/path")'])

for group in ((7,8,10,13),(14,18,20,21),(22,23,24,25),(26,27,28,29),(30,31,32,33),(34,35,36,37),(38,39,40)):
    nodes = ''
    materials = []
    for op in group:
        integer = 34 <= op <= 38
        path = 'operation-'+str(op)
        nodes += map_node('OpMap', path, operation=op, tolerance=.12,
                          op1='Rgb(2,1,3)' if integer else 'Rgb(0,.52,.9)',
                          op2='Rgb(1,2,1)' if integer else 'Rgb(.1,.45,0)', clamp='true')
        materials.append(map_ball(map_bind('OpMap', path, 'Rgb(.1,.1,.1)' if integer else 'Rgb(.75,.75,.75)')))
    scene('operations-'+str(group[0]), materials, [key,env], maps=nodes)

scene('specular-guides', [D(specular=1,transmission=1,roughness=r) for r in (0,.4)] +
      [D(specular=1,metallic=1,roughness=r) for r in (0,.35)], [key,env])

def usd_wrap_scene(smode):
    import re
    from pathlib import Path
    name = 'usd-wrap-'+str(smode)
    nodes = 'UsdPrimvarReader_float2("/reader"){["varname"]="st"}\n'
    mats = []
    for tmode in range(4):
        path = 'uv-'+str(tmode)
        nodes += map_node('UsdUVTexture',path,file='"tx/variance-normal.tx"',sourceColorSpace=0,
                          wrapS=smode,wrapT=tmode,st='bind(UsdPrimvarReader_float2("/reader"),Vec2(1,1))')
        mats.append(U(diffuseColor=map_bind('UsdUVTexture',path),roughness=.7))
    scene(name, mats, [key,env], maps=nodes)
    file=Path(name+'.rdla')
    def repeat(match):
        return 'Vec2(%g,%g)' % tuple(3*float(v)-1 for v in match.groups())
    file.write_text(re.sub(r'Vec2\(([^,]+),([^)]+)\)', repeat, file.read_text()).replace('reader"),Vec2(2,2)', 'reader"),Vec2(1,1)'))
for smode in range(4):
    usd_wrap_scene(smode)

subprocess.run(['oiiotool','--threads','4','--create','32x32','3',
                '--fill:color=.8,.1,.3','32x32','--fill:color=.1,.7,.2','19x32+0+0',
                '--fill:color=.1,.2,.9','13x12+0+0','-d','half','-otex','tx/corners.tx'],check=True)
from pathlib import Path
for smode in range(4):
    data = Path(f'usd-wrap-{smode}.rdla').read_text()
    Path(f'usd-corners-{smode}.rdla').write_text(data.replace('variance-normal.tx','corners.tx'))

for name,controls in [('shared',{}),('independent',dict(use_independent_transmission_roughness='true',
                                independent_transmission_roughness=.32,shading_tangent='Vec2(.8,.6)'))]:
    scene('brushed-'+name, [D(specular=1,transmission=1,roughness=.5,anisotropy=a,**controls)
                            for a in (-.75,-.3,.3,.75)], [key,env])
scene('brushed-furnace', [D(specular=1,transmission=1,roughness=r,anisotropy=.65)
                          for r in (.1,.4,.7)], [('EnvLight','["intensity"]=1')],floor=D(albedo='Rgb(1,1,1)',specular=0))

def wide_scene(name,variants):
    options=dict(normal_AA_strategy=2,normal_variance='Vec3(.17,.05,-.06)',roughness=.24,specular=1)
    scene('wide-'+name,[D(**(options | item)) for item in variants],[key,env])
wide_scene('base',[dict(metallic=.6),dict(specular=.4),dict(roughness=0),dict(anisotropy=-.45)])
wide_scene('over',[dict(show_clearcoat='true'),dict(show_fuzz='true'),dict(secondary_specular=.4,secondary_roughness=.6)])
wide_scene('through',[dict(transmission=1),dict(transmission=.7,anisotropy=.55),
                      dict(transmission=1,roughness=0,use_independent_transmission_roughness='true',
                           independent_transmission_roughness=.4)])

def velvet_family(**attrs):
    return 'DwaVelvetMaterial_v2', dwa_family('Velvet',**attrs)[1]
scene('special-default',[velvet_family(),dwa_family('Skin')],[key,env])
scene('special-velvet',[velvet_family(fuzz_coverage=r,fuzz_albedo='Rgb(.7,.19,.09)',albedo='Rgb(.2,.07,.12)',
                                     use_ltc_sheen=ltc,use_absorbing_fuzz_fibers=absorb)
                        for r,ltc,absorb in ((.1,'false','true'),(.5,'true','false'),(.8,'false','false'))],[key,env])
scene('special-moisture',[dwa_family('Skin',show_moisture='true',moisture_mask=.8,moisture_roughness=r,
                                     moisture_model=model,albedo='Rgb(.45,.2,.13)')
                          for r,model in ((.2,0),(.4,1),(.65,1))],[key,env])
scene('special-walk',[dwa_family('Skin',bssrdf=2,walk_input=1,walk_distance_mm='Rgb(12,6,3)',
                                 albedo='Rgb(.8,.4,.25)',show_moisture='true',moisture_mask=.3,
                                 walk_fibers=f,walk_interior_density=.7) for f in (0,.5)],[key,env])

def facet_scene(name, normal, controls, lights):
    attrs = 'ImageNormalMap("/relief"){["tangent_space_normal_texture"]="tx/'+normal+'.tx"}\n'
    scene('facets-'+name,[D(input_normal='ImageNormalMap("/relief")',microfacet_normals='true',**params)
                          for params in controls], lights, maps=attrs)
subprocess.run(['oiiotool','--threads','4','--create','32x32','3','--fill:color=.9,.5,.8','32x32',
                '-d','half','-otex','tx/relief.tx'],check=True)
facet_materials = [dict(roughness=.32,metallic=1),dict(roughness=.28,metallic=1,specular_model=0),
                   dict(roughness=.4,albedo='Rgb(.2,.3,.4)'),dict(roughness=.51,anisotropy=.6,metallic=1)]
facet_scene('strong','relief',facet_materials,[key,env])
facet_scene('flat','flat',facet_materials,[key,env])
facet_scene('furnace','relief',facet_materials[:2],[('EnvLight','["intensity"]=1')])

def legacy_medium(radius,**kwargs):
    attrs = dict(bssrdf=2,walk_input=0,scattering_radius=radius,
                 scattering_color='Rgb(.85,.55,.3)',specular=0,albedo='Rgb(.8,.5,.35)')
    return D(**(attrs | kwargs))
scene('legacy-walk',[legacy_medium(r) for r in (.02,.2,1.2)],[key,env])
scene('legacy-white',[legacy_medium(r,albedo='Rgb(1,1,1)',scattering_color='Rgb(1,1,1)')
                      for r in (.05,.5,1.2)],[('EnvLight','["intensity"]=1')])
scene('legacy-mixed',[legacy_medium(.12,specular=.5,roughness=.38),
                      legacy_medium(.45,scattering_color='bind(CheckerboardMap("/r"),Rgb(1,1,1))'),
                      dwa_family('Skin',bssrdf=2,scattering_radius=.12,albedo='Rgb(.5,.2,.1)')],
      [key,env],maps='CheckerboardMap("/r"){["color_A"]=Rgb(.2,.3,.1),["color_B"]=Rgb(.9,.6,.3)}\n')

for mode in (0,1):
    scene('diffusion-'+str(mode),[legacy_medium(r,bssrdf=mode) for r in (.005,.05,.22,.85)],[key,env])
    scene('diffusion-white-'+str(mode),[legacy_medium(r,bssrdf=mode,albedo='Rgb(.9,.9,.9)',
          scattering_color='Rgb(1,1,1)') for r in (.01,.15,.6)],[('EnvLight','["intensity"]=1')])

motion_mats=[D(specular=0),D(roughness=.3),D(metallic=1,roughness=.12)]
light_motion=',["enable_motion_blur"]=true,["motion_steps"]={-.25,.25}'
scene('moving-rect',motion_mats,[('RectLight','["node_xform"]=blur(rotate(-65,1,0,0)*translate(-1,3,2),rotate(-35,1,0,0)*translate(1,3,2)),["width"]=1,["height"]=1.5,["intensity"]=8')],light_motion)
scene('moving-dome',motion_mats,[('EnvLight','["node_xform"]=blur(rotate(10,0,1,0),rotate(85,0,1,0)),["texture"]="env.exr"')],light_motion)
scene('moving-sun',motion_mats,[('DistantLight','["node_xform"]=blur(rotate(-50,1,0,0)*rotate(-30,0,1,0),rotate(-50,1,0,0)*rotate(30,0,1,0)),["angular_extent"]=12,["intensity"]=2')],light_motion)
scene('moving-cap-map',motion_mats,[('DistantLight','["node_xform"]=rotate(-50,1,0,0)*rotate(30,0,1,0),["angular_extent"]=35,["intensity"]=2,["texture"]="tx/corners.tx"')])

def moving_filter(name,decl,follow=False):
    light='rotate(-60,1,0,0)*translate(0,3,1.8)'
    if follow: light='blur('+light+',rotate(-50,1,0,0)*translate(1,3,2))'
    target=decl.split('{')[0]
    scene(name,[D(specular=0),D(roughness=.3),D(metallic=1,roughness=.25)],
          [('RectLight','["node_xform"]='+light+',["width"]=1,["height"]=.6,["intensity"]=12,["light_filters"]={'+target+'}')],
          ',["enable_motion_blur"]=true,["motion_steps"]={-.25,.25}')
    file=name+'.rdla'
    text=open(file).read().replace('RectLight("/l0"){',decl+'\nRectLight("/l0"){',1)
    open(file,'w').write(text)
moving_filter('moving-rod','RodLightFilter("/r"){["node_xform"]=blur(translate(-.6,.6,.2),scale(1.7,1,.8)*rotate(45,0,1,0)*translate(.6,.5,.1)),["width"]=.7,["height"]=.8,["depth"]=.6,["radius"]=.1,["edge"]=.45,["color"]=Rgb(.1,.2,.8)}')
barn_opts=',["projector_focal_distance"]=2,["projector_width"]=.55,["projector_height"]=.5,["edge"]=.3,["radius"]=.2}'
moving_filter('moving-follow','BarnDoorLightFilter("/b"){["use_light_xform"]=true'+barn_opts,True)
moving_filter('moving-barn','BarnDoorLightFilter("/b"){["use_light_xform"]=false,["node_xform"]=blur(rotate(-60,1,0,0)*translate(-.5,3,1.8),rotate(-50,1,0,0)*translate(.4,3,2))'+barn_opts)

# RDL also requires the light's own mb switch. Keep the off cases as static controls.
for variant in ('rect','dome','sun','follow'):
    source='moving-'+variant+'.rdla'
    text=open(source).read()
    assert text.count('["node_xform"]=blur(')==1
    open('moving-active-'+variant+'.rdla','w').write(text.replace('["node_xform"]=blur(','["mb"]=true,["node_xform"]=blur('))

scene('moving-sun-matte',[D(specular=0)]*3,[('DistantLight','["mb"]=true,["node_xform"]=blur(rotate(-50,1,0,0)*rotate(-30,0,1,0),rotate(-50,1,0,0)*rotate(30,0,1,0)),["angular_extent"]=12,["intensity"]=2')],',["enable_motion_blur"]=true,["motion_steps"]={-.25,.25}')
for name,kind,transform in [('dome','EnvLight','rotate(60,1,0,0)'),('sun','DistantLight','rotate(-50,1,0,0)')]:
    scene('moving-door-'+name,[D(specular=0)]*3,[(kind,'["node_xform"]='+transform+',["light_filters"]={BarnDoorLightFilter("/b")}')])
    file='moving-door-'+name+'.rdla'
    text=open(file).read().replace(kind+'("/l0"){','BarnDoorLightFilter("/b"){["use_light_xform"]=true,["projector_focal_distance"]=2,["projector_width"]=.55,["projector_height"]=.5,["edge"]=.3,["radius"]=.2}\n'+kind+'("/l0"){',1)
    open(file,'w').write(text)

for tile,c in [(1001,'.75,.3,.9'),(1002,'.25,.7,.9')]:
    picture('tx/slope.%d.exr'%tile,64,64,'--fill:color='+c,'64x64')
normal_orientation_scene('foot-tile',[{},dict(scale='Vec2(-1,1)',offset='Vec2(.25,0)',rotation_angle=37)],'tx/slope.<UDIM>.exr')
picture('tx/signed-slope.exr',64,64,'--fill:color=.5,-.4,.8','64x64')
normal_orientation_scene('foot-signed',[dict(normal_encoding=1),dict(normal_encoding=1,rotation_angle=75)],'tx/signed-slope.exr')
for amount in (0,3):
    scene('foot-blur-'+str(amount),[D(albedo='bind(ImageMap("/bl"),Rgb(1,1,1))',specular=0)],[key,env],
          extra=',["texture_blur"]='+str(amount),maps='ImageMap("/bl"){["texture"]="tx/corners.tx",["source_color_space"]="raw",["scale"]=Vec2(3,3)}\n')

scene('subsurface-properties',[legacy_medium(.22,bssrdf=b,specular=.5,roughness=.3) for b in (0,1,2)] +
      [D(bssrdf=2,walk_input=1,walk_distance_mm='Rgb(3,2,1)',albedo='Rgb(.45,.3,.2)',
         show_emission='true',emission='Rgb(.12,.06,.02)')],[key,env])

def iris_material(**kw):
    return D(**(dict(metallic=1,roughness=.38,iridescence=1,iridescence_thickness=2.4) | kw))
scene('iris-hue',[iris_material(),iris_material(iridescence_secondary_color='Rgb(.1,.8,.2)'),
    iris_material(iridescence_secondary_color='Rgb(.1,.8,.2)',iridescence_flip_hue_direction='true'),
    iris_material(iridescence_primary_color='Rgb(.2,.6,.1)',iridescence_at_0_incidence=.2,iridescence_exponent=.45)],[key,env])
scene('iris-ramp',[iris_material(iridescence_color_control=1,iridescence_ramp_interpolation_mode=mode)
    for mode in (0,1)],[key,env])
scene('iris-coat',[iris_material(metallic=0,albedo='Rgb(.03,.03,.03)',show_clearcoat='true',clearcoat=1,
    clearcoat_roughness=.28,iridescence_apply_to=target) for target in (0,1)],[key,env])
scene('iris-mapped',[iris_material(iridescence_thickness='bind(CheckerboardMap("/r"),3.2)',roughness=r)
    for r in (0,.25,.5)],[key,env],maps='CheckerboardMap("/r"){["color_A"]=Rgb(.1,.1,.1),["color_B"]=Rgb(.9,.9,.9)}\n')

def register_chain(name,count,right=False):
    arr=map_node('CheckerboardMap','head',color_A='Rgb(.3,.1,.9)',color_B='Rgb(.6,.5,.1)')
    arg=map_bind('CheckerboardMap','head')
    for i in range(count):
        a,b=arg,'Rgb(.007,.009,.002)'
        if right:a,b=b,a
        arr+=map_node('OpMap','step'+str(i),operation=0,op1=a,op2=b)
        arg=map_bind('OpMap','step'+str(i))
    scene(name,[map_ball(arg)],[key,env],maps=arr)
register_chain('register-chain',27)
register_chain('register-pressure',20,True)
register_chain('register-depth',35)

register_chain('register-limit',66)
right_maps=map_node('CheckerboardMap','head',color_A='Rgb(.3,.1,.9)',color_B='Rgb(.6,.5,.1)')
right_arg=map_bind('CheckerboardMap','head')
for j in range(19):
    right_maps+=map_node('OpMap','right'+str(j),operation=1,op1='Rgb(.95,.94,.93)',op2=right_arg)
    right_arg=map_bind('OpMap','right'+str(j))
scene('register-subtract',[map_ball(right_arg)],[key,env],maps=right_maps)

def mx_group(name,entries):
    maps=''
    mats=[]
    for i,(kind,attrs) in enumerate(entries):
        kind='ND_'+kind
        path='mx'+str(i)
        maps+=map_node(kind,path,**attrs)
        mats.append(map_ball(map_bind(kind,path)))
    scene('mx51-'+name,mats,[key,env],maps=maps)
mx_group('trig',[(k+'_float',{'in':.4}) for k in ('sin','cos','tan','asin')])
mx_group('math',[(k+'_float',{'in':v}) for k,v in [('acos',.87),('sqrt',.3),('ln',1.8),('exp',-.8)]])
mx_group('signed',[('atan2_float',dict(in1=.3,in2=.5)),('safepower_float',dict(in1=.6,in2=.7)),
    ('sign_float',{'in':.3}),('round_float',{'in':.77})])
mx_group('vec',[('normalize_vector3',{'in':'Vec3(.2,.3,.4)'}),('magnitude_vector2',{'in':'Vec2(.2,.4)'}),
    ('dotproduct_vector3',dict(in1='Vec3(.2,.4,.7)',in2='Vec3(.6,.4,.2)')),
    ('crossproduct_vector3',dict(in1='Vec3(1,0,0)',in2='Vec3(0,.8,0)'))])
mx_group('vecops',[('distance_vector2',dict(in1='Vec2(.5,.2)',in2='Vec2(.1,.7)')),
    ('reflect_vector3',{'in':'Vec3(.3,-.6,.1)','normal':'Vec3(0,1,0)'}),
    ('sin_vector2',{'in':'Vec2(.9,.2)'}),('add_vector3FA',dict(in1='Vec3(.5,.3,.1)',in2=.15))])
mx_group('bound',[('sin_vector3',{'in':'Vec3(.7,.5,.3)'}),
    ('normalize_vector3',{'in':map_bind('ND_sin_vector3','mx0','Vec3(.2,.8,.2)')}),
    ('multiply_vector2',dict(in1=map_bind('ND_sin_vector3','mx0','Vec2(.3,1)'),in2='Vec2(.5,.9)'))])

for n,ops in enumerate([('mix','plus','minus','difference'),('overlay','screen','burn','dodge')]):
    mx_group('comp'+str(n),[(op+'_color3',dict(bg='Rgb(.45,.65,.25)',fg='Rgb(.35,.25,.7)',mix=.55)) for op in ops])
mx_group('adjust',[('contrast_color3FA',{'in':'Rgb(.3,.5,.75)','amount':1.4,'pivot':.4}),
    ('luminance_color3',{'in':'Rgb(.6,.4,.7)'}),('saturate_color3',{'in':'Rgb(.2,.6,.35)','amount':1.25}),
    ('smoothstep_color3',{'in':'Rgb(.2,.5,.7)','low':'Rgb(.9,.2,.3)','high':'Rgb(.1,.7,.3)'})])
mx_group('combine',[('constant_color3',dict(value='Rgb(.65,.35,.15)')),
    ('mix_color3_color3',dict(bg='Rgb(.1,.7,.5)',fg=map_bind('ND_constant_color3','mx0'),mix='Rgb(.25,.5,.95)')),
    ('mix_vector2_vector2',dict(bg='Vec2(.25,.8)',fg='Vec2(.8,.3)',mix='Vec2(.75,.4)')),
    ('mix_float',dict(bg=.35,fg=.75,mix=.8,disable='true'))])

mx_a='Rgb(.2,.3,.8)'
mx_b='Rgb(.9,.6,.1)'
mx_group('ramps',[('ramplr_color3',dict(valuel=mx_a,valuer=mx_b)),
    ('ramptb_color3',dict(valuet=mx_a,valueb=mx_b)),
    ('ramp4_color3',dict(valuetl=mx_a,valuetr=mx_b,valuebl='Rgb(.3,.7,.1)',valuebr='Rgb(.5,.2,.6)'))])
mx_group('splits',[('splitlr_color3',dict(valuel=mx_a,valuer=mx_b,center=.35)),
    ('splittb_color3',dict(valuet=mx_a,valueb=mx_b,center=.8)),
    ('checkerboard_color3',dict(color1=mx_a,color2=mx_b,uvtiling='Vec2(9,5)',uvoffset='Vec2(.2,-.4)'))])
mx_group('coords',[('texcoord_vector2',dict(index=1)),
    ('checkerboard_color3',dict(color1=mx_a,color2=mx_b,uvtiling='Vec2(5,9)',
        texcoord=map_bind('ND_texcoord_vector2','mx0','Vec2(1,-1)'))),
    ('texcoord_vector3',dict(index=2))])

def projection_scene(name,kind,attrs,moving=False):
    scene(name,[D(specular=0),D(roughness=.35),D(metallic=1,roughness=.45)],[key,env],
          ',["enable_motion_blur"]=true,["motion_steps"]={-.25,.25}')
    camera='rotate(-14,1,0,0)*translate(0,1.4,4.2)'
    if moving:camera='blur('+camera+',rotate(-17,1,0,0)*translate(.12,1.4,4.2))'
    file=name+'.rdla'
    text=open(file).read().replace('PerspectiveCamera("/cam"){["node_xform"]=rotate(-14,1,0,0)*translate(0,1.4,4.2),["focal"]=26}',
        kind+'Camera("/cam"){["node_xform"]='+camera+','+attrs+'}')
    open(file,'w').write(text)
projection_scene('proj-zoom','Perspective','["focal"]=blur(20,32)')
projection_scene('proj-track','Perspective','["focal"]=blur(20,32)',True)
projection_scene('proj-eye','Perspective','["focal"]=26,["stereo_view"]=1,["stereo_interocular_distance"]=.15',True)
projection_scene('proj-ortho','Orthographic','["film_width_aperture"]=4.2')
projection_scene('proj-ortho-move','Orthographic','["film_width_aperture"]=4.2',True)
projection_scene('proj-ortho-lens','Orthographic','["film_width_aperture"]=4.2,["dof"]=true,["dof_focus_distance"]=3.9,["dof_aperture"]=5')

for mode in (3,4,5):
    scene('proj-filter-'+str(mode),[D(specular=0),D(roughness=.35)],[key,env],
          ',["pixel_filter"]='+str(mode)+',["pixel_filter_width"]=5')
for aperture,attr in [('disk','["bokeh_sides"]=0'),('polygon','["bokeh_sides"]=3,["bokeh_angle"]=22'),
                      ('image','["bokeh_image"]="tx/corners.tx"')]:
    projection_scene('proj-lens-'+aperture,'Perspective',
        '["focal"]=26,["dof"]=true,["dof_focus_distance"]=2.8,["dof_aperture"]=.5,["bokeh"]=true,'+attr)

for label,lights in [('studio',[key,env]),('white',[('EnvLight','["intensity"]=1')])]:
    scene('spectral-'+label,[D(specular=1,transmission=1,roughness=r,use_dispersion='true',
          dispersion_abbe_number=v) for r,v in ((0,6),(.2,12),(.45,34),(.65,60))],lights,
          floor=D(albedo='Rgb(1,1,1)',specular=0))
scene('spectral-brush',[D(specular=1,roughness=.45,metallic=a,transmission=1-a,anisotropy=.75,
      shading_tangent=map_bind('AttributeMap','brush-st','Vec2(1,1)')) for a in (0,1)],
      [key,env],maps=map_node('AttributeMap','brush-st',map_type=2))

def cookie_fixture(label,kind,options,nested=False):
    ref='CookieLightFilter_v2("/cookie")'
    decl=ref+'{["texture"]="tx/corners.tx",["projector_type"]='+str(kind)+',["node_xform"]=rotate(-40,1,0,0)*translate(0,2.6,2.6)'+options+'}\n'
    if nested:
        decl+='CombineLightFilter("/group"){["mode"]=0,["light_filters"]={'+ref+'}}\n'
        ref='CombineLightFilter("/group")'
    scene('cookie-'+label,[D(specular=0)]*3,[('RectLight','["node_xform"]=rotate(-70,1,0,0)*translate(0,2.6,.9),["width"]=1,["height"]=.6,["intensity"]=12,["light_filters"]={'+ref+'}')],maps=decl)
cookie_fixture('perspective',0,',["projector_focal"]=35')
cookie_fixture('ortho',1,',["projector_film_width_aperture"]=3,["outside_projection"]=1')
cookie_fixture('sphere',2,',["invert"]=true,["density"]=.7')
for blur in (0,1):
    cookie_fixture('nested-'+str(blur),0,',["blur_type"]='+str(blur)+',["blur_near_value"]=.08,["blur_mid_value"]=.16,["blur_far_value"]=.24',True)

for label,graph,ref in [
    ('checks','CheckerboardMap("/ck"){["num_u_tiles"]=7,["num_v_tiles"]=5}\n','CheckerboardMap("/ck")'),
    ('image','ImageMap("/ck"){["texture"]="tx/corners.tx",["source_color_space"]="raw"}\n','ImageMap("/ck")'),
    ('st','AttributeMap("/ck"){["map_type"]=2}\n','AttributeMap("/ck")')]:
    scene('cookie-map-'+label,[D(specular=0)]*3,[('RectLight','["node_xform"]=rotate(-70,1,0,0)*translate(0,2.6,.9),["width"]=1,["height"]=.6,["intensity"]=12,["light_filters"]={CookieLightFilter("/ckProj")}')],
          maps=graph+'CookieLightFilter("/ckProj"){["texture_map"]='+ref+',["node_xform"]=rotate(-40,1,0,0)*translate(0,2.6,2.6),["projector_focal"]=35}\n')

scene('cookie-mixed',[D(specular=0)]*3,[('RectLight','["node_xform"]=rotate(-70,1,0,0)*translate(0,2.6,.9),["width"]=1,["height"]=.6,["intensity"]=12,["light_filters"]={CombineLightFilter("/cc")}')],maps='''
CheckerboardMap("/ck"){["num_u_tiles"]=7,["num_v_tiles"]=5}
CookieLightFilter("/ckProj"){["texture_map"]=CheckerboardMap("/ck"),["node_xform"]=rotate(-40,1,0,0)*translate(0,2.6,2.6),["projector_focal"]=35}
CookieLightFilter_v2("/ckImg"){["texture"]="tx/corners.tx",["node_xform"]=rotate(-40,1,0,0)*translate(0,2.6,2.6)}
CombineLightFilter("/cc"){["mode"]=0,["light_filters"]={CookieLightFilter("/ckProj"),CookieLightFilter_v2("/ckImg")}}
''')

def substrate51(**kw):
    base=dict(specular=1,roughness=.32,metallic=1,metallic_color='Rgb(.8,.45,.2)',metallic_edge_color='Rgb(.9,.7,.5)')
    return Y(base | kw,dict(mask=.63,ior=1.45,roughness=.22,thickness_mm=.17,absorption='Rgb(.8,.6,.35)'),
             dict(mask=.42,ior=1.28,roughness=.17,scattering='Rgb(.1,.2,.3)'))
scene('substrate-conductor',[substrate51(metal_optics=2),substrate51(film_target=1,film_thickness_nm=320),
     substrate51(film_target=1,metal_optics=1,film_thickness_nm='bind(ImageMap("/sfilm"),1000)'),
     substrate51(film_target=1,film_thickness_nm=470,anisotropy=.61)],[key,env],
     maps='ImageMap("/sfilm"){["texture"]="tx/film-thickness.exr",["source_color_space"]="raw"}\n')
scene('substrate-dielectric',[substrate51(metallic=0,film_target=1,film_thickness_nm=330),
     substrate51(metallic=0,show_clearcoat='true',clearcoat=.8,film_target=2,film_thickness_nm=220),
     substrate51(iridescence=1,iridescence_thickness=2.4)],[key,env])
scene('substrate-variance',[substrate51(normal_AA_strategy=2,normal_variance='Vec3(.17,.05,-.06)',
     metallic=a,layer_walk=b) for a in (0,1) for b in ('false','true')],[key,env])

def layer_control51(label,variance):
    scene('control51-'+label,[substrate51(metallic=1,layer_walk=b,**variance) for b in ('false','true')],[key,env])
    file=Path('control51-'+label+'.rdla')
    file.write_text(file.read_text().replace('["image_width"]=320','["image_width"]=128').replace('["image_height"]=160','["image_height"]=64'))
layer_control51('bare',{})
layer_control51('filtered',dict(normal_AA_strategy=2,normal_variance='Vec3(.17,.05,-.06)'))

def interface51(label,target,thickness,upper):
    layer_list=[dict(mask=upper,ior=1.32,roughness=.21,thickness_mm=.1),
                dict(mask=.68,ior=1.46,roughness=.32,anisotropy=.32,thickness_mm=.2),
                dict(mask=.8,ior=1.6,roughness=.3,thickness_mm=.08)]
    scene('interface51-'+label,[Y(dict(specular=metal,metallic=metal,roughness=.26,
        metallic_color='Rgb(.6,.5,.4)',albedo='Rgb(.35,.25,.18)',film_target=target,film_ior=1.91,
        film_thickness_nm=thickness), *layer_list) for metal in (0,1)], [key,env],
        maps='ImageMap("/iface"){["texture"]="tx/film-thickness.exr",["source_color_space"]="raw"}\n' if isinstance(thickness,str) else '')
    file=Path('interface51-'+label+'.rdla')
    file.write_text(file.read_text().replace('["image_width"]=320','["image_width"]=128').replace('["image_height"]=160','["image_height"]=64'))
interface51('top',3,370,.86)
interface51('hidden',4,230,1)
interface51('mixed',5,380,.45)
interface51('skip',5,440,0)
interface51('map',3,'bind(ImageMap("/iface"),1000)',.8)
interface51('zero',4,0,.7)

def color_wrapper51(label,options,second=None):
    leaves=[D(albedo='Rgb(.6,.15,.09)',specular=0),D(metallic=1,roughness=.4,metallic_color='Rgb(.25,.55,.13)'),
            D(show_emission='true',emission='Rgb(350,120,75)',specular=0,albedo='Rgb(0,0,0)'),
            D(show_fuzz='true',fuzz=.65,fuzz_albedo='Rgb(.5,.2,.3)',albedo='Rgb(.25,.45,.6)')]
    decl='CheckerboardMap("/grade51"){["num_u_tiles"]=7,["num_v_tiles"]=5}\n'
    wrappers=[]
    for i,leaf in enumerate(leaves):
        tag='gradeLeaf'+str(i)
        decl+=selector_decl(tag,leaf)
        ref=f'DwaBaseMaterial("/{tag}")'
        if second:
            decl+=selector_decl('inner'+str(i),('DwaColorCorrectMaterial','["input_material"]='+ref+','+second))
            ref=f'DwaColorCorrectMaterial("/inner{i}")'
        wrappers.append(('DwaColorCorrectMaterial','["input_material"]='+ref+','+options))
    scene('wrapper51-'+label,wrappers,[key,env],maps=decl)
color_wrapper51('sat','["gain"]=.6,["saturation"]=.45,["hue_shift"]=.2')
color_wrapper51('map','["mix"]=bind(CheckerboardMap("/grade51"),.85),["gain"]=1.4,["saturation"]=.2')
color_wrapper51('stack','["TMI_enabled"]=true,["TMI"]=Rgb(.25,-.11,.3),["mix"]=.5','["gain"]=.8,["hue_shift"]=.31')
color_wrapper51('off','["on"]=false,["gain"]=0')

scene('wrapper51-presence-reject',[('DwaColorCorrectMaterial','["input_material"]=DwaBaseMaterial("/cut")')],
      [key,env],maps=selector_decl('cut',D(presence=.35)))

def adjust51(label,fields,controls='',child=None):
    if child is None: child=D(specular=.7,roughness=.38,albedo='Rgb(.6,.15,.07)')
    name='adjust51-'+label
    decl=selector_decl('adjustBase',child)+'CheckerboardMap("/ckAdj"){["num_u_tiles"]=7,["num_v_tiles"]=5}\n'
    wrapper=('DwaAdjustMaterial','["input_material"]=DwaBaseMaterial("/adjustBase")'+controls)
    scene(name,[wrapper,wrapper,child],[key,env],maps=decl)
    file=Path(name+'.rdla')
    data=file.read_text().replace('["image_width"]=320','["image_width"]=160').replace('["image_height"]=160','["image_height"]=80')
    names=[]
    for i,(field,v) in enumerate(fields.items()):
        kind='color' if str(v).startswith('Rgb') else 'float'
        names.append(f'UserData("/aj{i}")')
        data=names[-1]+'{["%s_key"]="%s",["%s_values_0"]={%s}}\n'%(kind,field,kind,v)+data
    token='RdlMeshGeometry("/g0"){'
    if names:data=data.replace(token,token+'["primitive_attributes"]={'+','.join(names)+'},')
    file.write_text(data)
adjust51('emission',{},',["emission_mode"]=1,["emission"]=Rgb(280,40,120),["mix"]=bind(CheckerboardMap("/ckAdj"),1)')
adjust51('disable',{},',["disable_diffuse"]=true,["disable_clearcoat"]=true',D(show_clearcoat='true',clearcoat=.6,clearcoat_roughness=.25,albedo='Rgb(.35,.25,.12)'))
adjust51('hue',dict(color_hue_shift=.35,color_saturation=.65,color_gain=.78),',["mix"]=.8')
adjust51('gain',dict(color_gain='Rgb(.1,2.1,1.3)'))
adjust51('surface',dict(roughness_set=.6,roughness_set_blend=.77,roughness_mult=1.2,specular_mult=.35))
adjust51('remap',dict(roughness_remap_in_min=0,roughness_remap_in_max=.8,roughness_remap_out_min=.35,roughness_remap_out_max=.87))
adjust51('presence',dict(presence_set=.3,presence_set_blend=.8,presence_mult=.72))
adjust51('spec',dict(specular_set=.18,specular_set_blend=.84),child=D(show_clearcoat='true',clearcoat=.8,clearcoat_roughness=.25,albedo='Rgb(.35,.25,.12)'))

adjust51('plain-spec',dict(specular_set=.7,specular_set_blend=.5))
adjust51('off',dict(specular_mult=0,color_gain=.2,presence_mult=.2),',["on"]=false')

def cutout51(label,kind,attrs):
    name='cutout51-'+label
    maps='CheckerboardMap("/cutmask"){["num_u_tiles"]=7,["num_v_tiles"]=5}\n'
    scene(name,[D(specular=0,presence='bind(CheckerboardMap("/cutmask"),1)',albedo='Rgb(.65,.12,.07)'),
                D(specular=0,presence=.35,albedo='Rgb(.16,.3,.8)')],
          [(key[0],key[1]+',["presence_shadows"]=1'),env],maps=maps)
    file=Path(name+'.rdla')
    data=file.read_text().replace('["image_width"]=320','["image_width"]=160').replace('["image_height"]=160','["image_height"]=80')
    for i,attr in enumerate(attrs):
        obj=f'RdlMeshGeometry("/g{i}")'
        start=data.index(obj)
        end=data.index('\n',start)
        data=(data[:start]+obj+'{'+attr+'}'+data[end:]).replace(obj,f'{kind}("/g{i}")')
    file.write_text(data)
cutout51('mesh','',[])
cutout51('spheres','SphereGeometry',['["radius"]=.64,["node_xform"]=translate(-.75,.65,0)',
    '["radius"]=.68,["node_xform"]=translate(.8,.7,0)'])
cutout51('boxes','BoxGeometry',['["size"]=Vec3(.95,.9,.65),["node_xform"]=rotate(28,0,1,0)*translate(-.8,.46,0)',
    '["size"]=Vec3(1,.8,1),["node_xform"]=translate(.8,.4,0)'])
cutout51('points','RdlPointGeometry',['["vertex_list_0"]={Vec3(-.7,.45,0)},["radius_list"]={.45}',
    '["vertex_list_0"]={Vec3(.7,.5,0),Vec3(.1,.2,.3)},["radius_list"]={.5,.2}'])

def analytic_motion51():
    name='motion-analytic51'
    instanced(name,False)
    file=Path(name+'.rdla')
    data=file.read_text().replace('["image_width"]=320','["image_width"]=160').replace('["image_height"]=160','["image_height"]=80')
    for i,(kind,attr) in enumerate([('SphereGeometry','["radius"]=.5,["node_xform"]=translate(0,.5,0)'),
                                    ('BoxGeometry','["size"]=Vec3(.72,.86,.54),["node_xform"]=translate(0,.45,0)')]):
        token=f'RdlMeshGeometry("/g{i}")'
        start=data.index(token)
        end=data.index('\n',start)
        data=(data[:start]+token+'{'+attr+'}'+data[end:]).replace(token,f'{kind}("/g{i}")')
    token='RdlInstancerGeometry("/many"){'
    data=data.replace(token,token+'["velocities"]={Vec3(24,0,0),Vec3(0,22,0),Vec3(-16,0,0),Vec3(0,12,10)},')
    file.write_text(data.replace('SceneVariables{','SceneVariables{["enable_motion_blur"]=true,["motion_steps"]={-.25,.25},'))
analytic_motion51()
analytic_scene('motion-points51','RdlPointGeometry',[
    '["vertex_list_0"]={Vec3(-.7,.45,0),Vec3(-1.3,.15,.4)},["radius_list"]={.45,.15},["velocity_list_0"]={Vec3(14,0,0),Vec3(0,22,0)}',
    '["vertex_list_0"]={Vec3(.7,.5,0),Vec3(.1,.2,.3)},["radius_list"]={.5,.2},["velocity_list_0"]={Vec3(14,0,0),Vec3(0,22,0)}'],
    ',["enable_motion_blur"]=true,["motion_steps"]={-.25,.25}')

Path('motion-points51-small.rdla').write_text(Path('motion-points51.rdla').read_text().replace('["image_width"]=320','["image_width"]=96').replace('["image_height"]=160','["image_height"]=48'))

def mixed_motion51():
    import re
    scene('motion-swept51',[D(specular=0),D(roughness=.35)],[key,env],
          extra=',["enable_motion_blur"]=true,["motion_steps"]={-.25,.25}')
    file=Path('motion-swept51.rdla')
    data=file.read_text().replace('["image_width"]=320','["image_width"]=160').replace('["image_height"]=160','["image_height"]=80')
    token='RdlMeshGeometry("/g0")'
    i=data.index(token)
    data=(data[:i]+token+'{["vertex_list_0"]={Vec3(-.75,.52,0)},["radius_list"]={.5},["velocity_list_0"]={Vec3(14,0,0)}}'+data[data.index('\n',i):]).replace(token,'RdlPointGeometry("/g0")')
    data,n=re.subn(r'(RdlMeshGeometry\("/g1"\)\{\["vertex_list_0"\]=)(\{[^}]+\})',deform,data)
    assert n==1
    file.write_text(data)
mixed_motion51()

# A solid glass shell blocks the env unless transmission runs out of depth.
for depth in (0, 1, 4):
    name = 'terminal51-%d' % depth
    scene(name, [gray, D(specular=1, transmission=1, roughness=0),
                 D(specular=1, transmission=1, roughness=.24)],
          [('EnvLight', '["ray_termination"]=true,["intensity"]=1,["color"]=Rgb(.2,.6,.8)')])
    with open(name+'.rdla') as source:
        text = source.read().replace('["max_depth"]=5','["max_depth"]=%d' % depth,1)
    with open(name+'.rdla','w') as dest:
        dest.write(text)

for label, lights in [('area',[key]), ('white',[env]), ('mixed',[env,key])]:
    scene('oren51-'+label,
          [D(albedo='Rgb(.6,.5,.4)',specular=int(label=='mixed'),use_eon='false',
             diffuse_roughness=r) for r in (.15,.9,'bind(CheckerboardMap("/width"))')],
          lights, maps='CheckerboardMap("/width"){["num_u_tiles"]=7,["num_v_tiles"]=5}\n')

# WalkInterior changes P alone. Keep the shading frame and primvars from entry.
walk_entry_maps = ( 'AttributeMap("/entryP"){["map_type"]=1}\n'
    'AttributeMap("/entryN"){["map_type"]=3}\n'
    'CheckerboardMap("/fog"){["texture_coordinates"]=1,["input_texture_coordinates"]=bind(AttributeMap("/entryP")),'
    '["color_A"]=Rgb(.15,.55,.3),["color_B"]=Rgb(.85,.25,.6)}\n' + attribute_decl('tint',3))
for label, attr in [('frame','entryN'), ('attribute','tint')]:
    name='walk-entry51-'+label
    scene(name,[interior(walk_interior_density='bind(CheckerboardMap("/fog"),1)',
                         walk_interior_color=from_map('AttributeMap',attr)),
                interior(walk_fibers=.75,walk_fiber_direction='bind(AttributeMap("/entryN"))',
                         walk_interior_color=from_map('CheckerboardMap','fog'))],[key,env],maps=walk_entry_maps)
    if label == 'attribute':
        with open(name+'.rdla') as stream:
            data=stream.read().replace('RdlMeshGeometry("/g0"){',
                'UserData("/t"){["color_key"]="tint",["color_values_0"]={Rgb(.9,.4,.7)}}\n'
                'RdlMeshGeometry("/g0"){["primitive_attributes"]={UserData("/t")},')
        with open(name+'.rdla','w') as stream:
            stream.write(data)

# Left-deep and right-deep groups exercise different live register counts.
for order, levels in [('left',36),('right',13)]:
    decl='IntensityLightFilter("/start"){["color"]=Rgb(.4,.6,.8)}\n'
    decl+='IntensityLightFilter("/bias"){["color"]=Rgb(.01,.02,.03)}\n'
    decl+='IntensityLightFilter("/gain"){["color"]=Rgb(.98,.97,.99)}\n'
    ref='IntensityLightFilter("/start")'
    for i in range(levels):
        mode=(0,1,2,3,4)[i%5] if order=='left' else (0,3)[i%2]
        child='IntensityLightFilter("/%s")'%('gain' if mode<2 else 'bias')
        operands=[ref,child] if order=='left' else [child,ref]
        ref='CombineLightFilter("/fold%d")'%i
        decl+=ref+'{["mode"]=%d,["light_filters"]={%s}}\n'%(mode,','.join(operands))
    scene('fold51-'+order,[gray,D(specular=1,roughness=.3)],
          [('RectLight',key[1]+',["light_filters"]={'+ref+',IntensityLightFilter("/gain")}')],maps=decl)

# Motion-correlated primvars. Reverse the keys to distinguish shutter
# interpolation from evaluating a constant midpoint.
import re
for variant in ('open','reverse','vertex'):
    name='prim-motion51-'+variant
    scene(name,[attr_ball('dye')],[key,env],
          extra=',["enable_motion_blur"]=true,["motion_steps"]={-.25,.25}',
          maps=attribute_decl('dye',3))
    with open(name+'.rdla') as stream:
        text=stream.read()
    points=re.search(r'RdlMeshGeometry\("/g0"\)\{\["vertex_list_0"\]=(\{[^}]+\})',text).group(1)
    def shift_vertex(p):
        x,y,z=map(float,p.group(1).split(','))
        return 'Vec3(%g,%g,%g)'%(x+.7,y*1.25,z)
    end=re.sub(r'Vec3\(([^)]*)\)',shift_vertex,points)
    red,blue='Rgb(.92,.08,.04)','Rgb(.04,.08,.92)'
    a,b=[red],[blue]
    if variant=='vertex':
        a=[red if i%48<24 else blue for i in range(points.count('Vec3('))]
        b=a[::-1]
    if variant=='reverse':
        a,b=b,a
    decl='UserData("/dyeData"){["color_key"]="dye",["color_values_0"]={%s},["color_values_1"]={%s}}\n'%(','.join(a),','.join(b))
    token='RdlMeshGeometry("/g0"){'
    text=text.replace(token,decl+token+'["primitive_attributes"]={UserData("/dyeData")},["vertex_list_1"]='+end+',')
    with open(name+'.rdla','w') as stream:
        stream.write(text)

for label,enabled in [('slope','true'),('control','false'),('checker','true')]:
    name='bump51-'+label
    bumpmap=map_node('NoiseMap_v2','relief',space=0,seed=3,frequency_multiplier=55,max_level=1)
    source='NoiseMap_v2("/relief")'
    if label=='checker':
        bumpmap='CheckerboardMap("/relief"){["num_u_tiles"]=48,["num_v_tiles"]=24}\n'
        source='CheckerboardMap("/relief")'
    disp='NormalDisplacement("/disp"){["height"]=bind('+source+',.008),["zero_value"]=.5,["height_multiplier"]=.8,["bound_padding"]=.01,["autobump"]='+enabled+'}\n'
    scene(name,[D(specular=1,roughness=.32,albedo='Rgb(.45,.32,.2)')],[key,env],maps=bumpmap+disp)
    with open(name+'.rdla') as stream:
        text=stream.read().replace('DwaBaseMaterial("/m0"),LightSet("/ls"),undef(),undef()',
                                  'DwaBaseMaterial("/m0"),LightSet("/ls"),NormalDisplacement("/disp"),undef()')
    assert text.count('NormalDisplacement("/disp")')==2
    with open(name+'.rdla','w') as stream:
        stream.write(text)

for label, op, space, style in [('add',0,0,0), ('max',1,0,1), ('min',2,1,0)]:
    name='bump51-'+label
    decl=(map_node('NoiseMap_v2','fine',space=0,seed=5,frequency_multiplier=50,max_level=1)
          +map_node('NoiseMap_v2','broad',space=6,seed=7,frequency_multiplier=10,max_level=1,color='true')
          +'NormalDisplacement("/fineD"){["height"]=bind(NoiseMap_v2("/fine"),.01),["zero_value"]=.45}\n'
          +'VectorDisplacement("/wideD"){["vector"]=bind(NoiseMap_v2("/broad")),["source_space"]=%d,["tangent_space_style"]=%d,["factor"]=.005}\n'%(space,style)
          +'CombineDisplacement("/disp"){["operation"]=%d,["input_1"]=NormalDisplacement("/fineD"),["input_2"]=VectorDisplacement("/wideD"),["scale_1"]=.85,["scale_2"]=.6,["autobump"]=true,["bound_padding"]=.02}\n'%op)
    scene(name,[D(specular=1,roughness=.32,albedo='Rgb(.45,.32,.2)')],[key,env],maps=decl)
    with open(name+'.rdla') as stream:
        text=stream.read().replace('DwaBaseMaterial("/m0"),LightSet("/ls"),undef(),undef()',
                                  'DwaBaseMaterial("/m0"),LightSet("/ls"),CombineDisplacement("/disp"),undef()')
    with open(name+'.rdla','w') as stream:
        stream.write(text)

for label, choice in [('cycle','65'),('mapped','bind(CheckerboardMap("/pick"),1)')]:
    name='bump51-'+label
    decl=(map_node('NoiseMap_v2','relief',space=0,seed=3,frequency_multiplier=55,max_level=1)
          +'CheckerboardMap("/pick"){["num_u_tiles"]=7,["num_v_tiles"]=5}\n'
          +'NormalDisplacement("/D0"){["height"]=bind(NoiseMap_v2("/relief"),-.008),["zero_value"]=.5,["height_multiplier"]=.8}\n'
          +'NormalDisplacement("/D1"){["height"]=bind(NoiseMap_v2("/relief"),.008),["zero_value"]=.5,["height_multiplier"]=.8}\n'
          +'SwitchDisplacement("/disp"){["choice"]='+choice+',["displacement0"]=NormalDisplacement("/D0"),["displacement1"]=NormalDisplacement("/D1"),["autobump"]=true,["bound_padding"]=.01}\n')
    scene(name,[D(specular=1,roughness=.32,albedo='Rgb(.45,.32,.2)')],[key,env],maps=decl)
    with open(name+'.rdla') as stream:
        text=stream.read().replace('DwaBaseMaterial("/m0"),LightSet("/ls"),undef(),undef()',
                                  'DwaBaseMaterial("/m0"),LightSet("/ls"),SwitchDisplacement("/disp"),undef()')
    with open(name+'.rdla','w') as stream:
        stream.write(text)

for label,member in [('inside','g0'),('outside','floor')]:
    name='trace51-'+label
    mask='TraceSet("/mask")'
    scene(name,[interior(sss_trace_set=mask),legacy_medium(.15,bssrdf=1,sss_trace_set=mask)],
          [key,env])
    with open(name+'.rdla') as stream:
        text=stream.read()
    parts=['g0','g1'] if member=='g0' else [member]
    with open(name+'.rdla','w') as stream:
        stream.write(text+mask+'{'+','.join('{RdlMeshGeometry("/'+field+'"),""}' for field in parts)+'}\n')
front51='DwaBaseMaterial("/front51")'
back51='DwaBaseMaterial("/back51")'
pair51=dwa_family('TwoSided',front_material=front51,back_material=back51)
choice51=switch_material(0,material0=front51)
scene('trace51-children',[choice51,pair51],[key,env],
      maps=selector_decl('front51',interior())+selector_decl('back51',interior(walk_interior_density=.7)))
scene('trace51-diffusion',[choice51,pair51],[key,env],
      maps=selector_decl('front51',legacy_medium(.12,bssrdf=1))+selector_decl('back51',legacy_medium(.08,bssrdf=1)))
sided_scene('trace51-cards',[pair51,pair51],selector_decl('front51',D(presence=.75,specular=0))+
            selector_decl('back51',D(presence=.25,specular=0)))
scene('trace51-cutouts',[choice51,dwa_family('ColorCorrect',input_material=front51)],[key,env],
      maps=selector_decl('front51',D(presence=.35,specular=0)))

for label, strength in [('off',0),('on',65)]:
    name='crease51-'+label
    scene(name,[legacy_medium(.45,crease_attenuation=strength),
                interior(crease_attenuation=strength)],[key,env])
    with open(name+'.rdla') as stream:
        text=stream.read()
    obj='RdlMeshGeometry("/g1")'
    first=text.index(obj)
    text=(text[:first]+obj+'{["radius"]=.45,["node_xform"]=translate(.525,.45,0)}'+
          text[text.index('\n',first):]).replace(obj,'SphereGeometry("/g1")')
    with open(name+'.rdla','w') as stream:
        stream.write(text)

scene('crease51-map',[legacy_medium(.45,crease_attenuation='bind(CheckerboardMap("/strength"),80)')],
      [key,env],maps='CheckerboardMap("/strength"){["num_u_tiles"]=7,["num_v_tiles"]=5}\n')

for label, camera in [('perspective','PerspectiveCamera'),('ortho','OrthographicCamera')]:
    name='derivatives51-'+label
    scene(name,[gray],[key,env])
    with open(name+'.rdla') as stream:
        lines=stream.readlines()
    for i,line in enumerate(lines):
        if line.startswith('RdlMeshGeometry("/g0"){'):
            lines[i]=sided_card('g0',0,False).replace('Vec2(1,1)','Vec2(.8,1)').replace('Vec2(0,1)','Vec2(-.2,1)')+'\n'
    text=''.join(lines).replace('["image_width"]=320,["image_height"]=160','["image_width"]=160,["image_height"]=80')
    if label=='ortho':
        text=text.replace('PerspectiveCamera("/cam")',camera+'("/cam")').replace('["focal"]=26','["film_width_aperture"]=4.2')
    with open(name+'.rdla','w') as stream:
        stream.write(text)

with open('derivatives51-perspective.rdla') as source:
    uvskew=source.read().replace('Vec2(1,0),Vec2(.8,1)','Vec2(1,.4),Vec2(.8,1.4)')
assert 'Vec2(.8,1.4)' in uvskew
with open('derivatives51-skew.rdla','w') as stream:
    stream.write(uvskew)

for label, props in [
        ('surface',[(12,'surface_P','vec3f','Vec3(.2,.6,.35)'),(13,'surface_N','vec3f','Vec3(.7,.3,.2)')]),
        ('uv',[(14,'surface_st','vec2f','Vec2(.2,.8)'),(15,'closest_surface_uv','vec2f','Vec2(.8,.3)')]),
        ('id',[(16,'id','int','1'),(0,'artist_id','int','1')]),
        ('speed',[(17,'velocity','vec3f','Vec3(.8,.4,.2)'),(18,'acceleration','vec3f','Vec3(.2,.4,.8)')]),
        ('motion',[(19,'motionvec','vec3f','Vec3(.1,.4,.6)'),(16,'unused','int','1')])]:
    name='fields51-'+label
    decl=''
    for i,(field,attr,typ,val) in enumerate(props):
        decl+=attribute_decl(attr,4) if not field else map_node('AttributeMap',attr,map_type=field,default_value='Rgb(.1,.1,.1)')
        decl+='UserData("/data%d"){["%s_key"]="%s",["%s_values%s"]={%s}}\n'%(i,typ,attr,typ,'' if typ=='int' else '_0',val)
    sided_scene(name,[attr_ball(p[1]) for p in props],decl)
    with open(name+'.rdla') as stream:
        text=stream.read()
    for i in range(2):
        token='RdlMeshGeometry("/g%d"){'%i
        text=text.replace(token,token+'["primitive_attributes"]={UserData("/data%d")},'%i)
    with open(name+'.rdla','w') as stream:
        stream.write(text.replace('["image_width"]=320,["image_height"]=160','["image_width"]=160,["image_height"]=80'))
scene('fields51-derivatives',[attr_ball('dnds'),attr_ball('dndt')],[key,env],
      maps=map_node('AttributeMap','dnds',map_type=7)+map_node('AttributeMap','dndt',map_type=8))

import re
with open('fields51-speed.rdla') as stream:
    speed51=stream.read()
with open('fields51-static.rdla','w') as stream:
    stream.write(speed51.replace('SceneVariables{','SceneVariables{["enable_motion_blur"]=false,'))
with open('fields51-vertex.rdla','w') as stream:
    stream.write(re.sub(r'("vec3f_values_0"\]=\{)(Vec3\([^)]+\))',lambda m:m.group(1)+','.join([m.group(2)]*4),speed51))

for label,field,kind in [('velocity','acceleration',18),('acceleration','velocity',17)]:
    with open('fields51-vertex.rdla') as stream:
        text=stream.read().replace('["map_type"]=%d'%kind,'["map_type"]=12').replace('["vec3f_key"]="'+field+'"','["vec3f_key"]="surface_P"')
    with open('fields51-'+label+'.rdla','w') as stream:
        stream.write(text)

with open('fields51-uv.rdla') as stream:
    uv_scene=stream.read()
for field,attr,source in [(14,'surface_st',1),(15,'closest_surface_uv',3)]:
    old=map_node('AttributeMap',attr,map_type=field,default_value='Rgb(.1,.1,.1)')
    new=map_node('ImageMap',attr,texture='"tx/corners.tx"',source_color_space='"raw"',texture_coordinates=source)
    assert old in uv_scene
    uv_scene=uv_scene.replace(old,new).replace('bind(AttributeMap("/'+attr+'")','bind(ImageMap("/'+attr+'")')
with open('fields51-images.rdla','w') as stream:
    stream.write(uv_scene)

for variant in ('animated','fixed','vertex'):
    name='stillpaint51-'+variant
    data=attribute_decl('dye',3)
    for i in range(2):
        a,b='Rgb(.95,.05,.1)','Rgb(.1,.05,.95)'
        if i: a,b=b,a
        if variant=='vertex':
            a,b=','.join([a,a,b,b]),','.join([b,b,a,a])
        data+='UserData("/dye%d"){["color_key"]="dye",["color_values_0"]={%s},["color_values_1"]={%s}}\n'%(i,a,b)
    sided_scene(name,[attr_ball('dye')]*2,data)
    with open(name+'.rdla') as stream:
        text=stream.read()
    text=text.replace('SceneVariables{','SceneVariables{["enable_motion_blur"]='+('false' if variant=='fixed' else 'true')+',["motion_steps"]={-.25,.25},')
    for i in range(2):
        token='RdlMeshGeometry("/g%d"){'%i
        text=text.replace(token,token+'["primitive_attributes"]={UserData("/dye%d")},'%i)
    with open(name+'.rdla','w') as stream:
        stream.write(text)

with open('stillpaint51-animated.rdla') as stream:
    asymmetric=stream.read().replace('["focal"]=26','["mb_shutter_bias"]=-2,["focal"]=26')
with open('stillpaint51-early.rdla','w') as stream:
    stream.write(asymmetric.replace('["image_width"]=320,["image_height"]=160','["image_width"]=160,["image_height"]=80'))

for label,thin,eta,a in [('sheet','true',1.5,.7),('matched','false',1.,.7),('sheet-matched','true',1.,.7),('ordinary','true',1.5,0.)]:
    name='brushsheet51-'+label
    sided_scene(name,[D(thin_geometry=thin,transmission=1,specular=1,refractive_index=eta,
                        roughness=.35,anisotropy=sign*a,transmission_color='Rgb(.72,.86,1)') for sign in (1,-1)])
    with open(name+'.rdla') as stream:
        text=stream.read()
    with open(name+'.rdla','w') as stream:
        stream.write(text.replace('["image_width"]=320,["image_height"]=160','["image_width"]=128,["image_height"]=64'))

for label in ('sheet','matched','ordinary'):
    name='brushsheet51-'+label
    with open(name+'.rdla') as stream:
        text=stream.read().replace('["casts_caustics"]=true','["casts_caustics"]=false')
    with open(name+'-direct.rdla','w') as stream:
        stream.write(text)

name='brushsheet51-metal'
sided_scene(name,[D(metallic=1,roughness=.38,anisotropy=a,metallic_color='Rgb(.72,.86,1)') for a in (0,.5)])
with open(name+'.rdla') as stream:
    text=stream.read().replace('["casts_caustics"]=true','["casts_caustics"]=false')
with open(name+'.rdla','w') as stream:
    stream.write(text.replace('["image_width"]=320,["image_height"]=160','["image_width"]=128,["image_height"]=64'))

# Material parameter blending, including a mapped control reused by a nested mix.
def blend52_scene(label, material, extra='', color='Rgb(.8,.09,.03)', spec=.8, third=''):
    source=map_node('AttributeMap','uv52',map_type=2)
    source+=map_node('CheckerboardMap','check52',num_u_tiles=5,num_v_tiles=4)
    source+=selector_decl('red52',D(albedo=color,specular=spec,roughness=.24))
    source+=selector_decl('blue52',D(albedo='Rgb(.03,.13,.8)',specular=.22,roughness=.7))
    source+=selector_decl('leaf52',D(albedo='Rgb(.08,.72,.16)',specular=.45,roughness=.48))
    source+=third+extra
    scene('blend52-'+label,[material],[key,env],maps=source)

def layer52(mask,space=0,front='DwaBaseMaterial("/red52")'):
    return ('DwaLayerMaterial',f'["material_A"]={front},["material_B"]=DwaBaseMaterial("/blue52"),["mask"]={mask},["blend_color_space"]={space}')

def mix52(amount,mode,first='DwaBaseMaterial("/red52")'):
    return ('DwaMixMaterial',f'["material0"]={first},["material1"]=DwaBaseMaterial("/leaf52"),["material2"]=DwaBaseMaterial("/blue52"),["mix"]={amount},["mix_interpolation"]={mode}')

weight52='bind(AttributeMap("/uv52"),1.5)'
for mode in range(4):
    blend52_scene('mix'+str(mode),mix52(weight52, mode))
for space in range(3):
    blend52_scene('layer'+str(space),layer52(.35,space))
blend52_scene('paint',layer52(weight52),color='bind(CheckerboardMap("/check52"),Rgb(.8,.4,.15))',spec=0)
blend52_scene('nested',mix52(.27,0,'DwaLayerMaterial("/inner52")'),selector_decl('inner52',layer52(weight52)))
blend52_scene('metal',layer52(.62,0,'DwaBaseMaterial("/metal52")'),third=selector_decl('metal52',D(metallic=1,metallic_color='Rgb(.7,.32,.04)',roughness=.3)))
blend52_scene('glass',layer52(.38,0,'DwaBaseMaterial("/glass52")'),third=selector_decl('glass52',D(transmission=1,transmission_color='Rgb(.7,.83,1)',roughness=.38)))
blend52_scene('incompatible',layer52(.7,0,'DwaBaseMaterial("/other52")'),third=selector_decl('other52',D(refractive_index=1.28)))

# Compare prototype-space displacement followed by native instance placement.
def instanced_autobump52(label, nested=False, mirrored=False, moving=False,
                         enabled=True, tangent=False):
    name = 'bump52-' + label
    instanced(name, nested)
    path = Path(name + '.rdla')
    text = path.read_text()
    if tangent:
        maps = map_node('NoiseMap_v2', 'relief', space=6, seed=7,
                        frequency_multiplier=48, max_level=1, color='true')
        shader = 'VectorDisplacement("/instDisp")'
        options = '["vector"]=bind(NoiseMap_v2("/relief")),["source_space"]=0,["tangent_space_style"]=1,["factor"]=.008'
    else:
        maps = map_node('NoiseMap_v2', 'relief', space=0, seed=3,
                        frequency_multiplier=55, max_level=1)
        shader = 'NormalDisplacement("/instDisp")'
        options = '["height"]=bind(NoiseMap_v2("/relief"),.008),["zero_value"]=.5,["height_multiplier"]=.8'
    maps += shader + '{' + options + ',["bound_padding"]=.02,["autobump"]=' + str(enabled).lower() + '}\n'
    token = 'RdlMeshGeometry("/g0"){'
    assert text.count(token) == 1
    text = text.replace(token, maps + token)
    for i in range(2):
        slot = '{RdlMeshGeometry("/g%d"),"",DwaBaseMaterial("/m%d"),LightSet("/ls"),' % (i, i)
        assert text.count(slot + 'undef(),undef()}') == 1
        text = text.replace(slot + 'undef(),undef()}', slot + shader + ',undef()}')
    if mirrored:
        text = text.replace('Vec3(.7,1.3,.6)', 'Vec3(-.7,1.3,.6)')
    if moving:
        text = text.replace('SceneVariables{', 'SceneVariables{["enable_motion_blur"]=true,["motion_steps"]={-.25,.25},')
        token = 'RdlInstancerGeometry("/many"){'
        text = text.replace(token, token +
                            '["velocities"]={Vec3(24,0,0),Vec3(0,22,0),Vec3(-16,0,0),Vec3(0,12,10)},')
    path.write_text(text)


instanced_autobump52('relief')
instanced_autobump52('control', enabled=False)
instanced_autobump52('mirror', nested=True, mirrored=True)
instanced_autobump52('moving', nested=True, moving=True)
instanced_autobump52('tangent', tangent=True)

# Keep direct and BSDF proposals live. Close lights subtend a large angle at the receiver.
for shape,kind,size in [('rect','RectLight','["width"]=2.2,["height"]=1.7'),('disk','DiskLight','["radius"]=1.1')]:
    for moving in (False,True):
        location='rotate(-90,1,0,0)*translate(.12,.48,.12)'
        if moving:
            location='blur('+location+',rotate(-76,1,0,0)*translate(.5,.7,.25))'
        source=(kind,'["node_xform"]='+location+','+size+',["intensity"]=1,["visible_in_camera"]=0')
        name='studio52-'+shape+('-moving' if moving else '')
        scene(name,[],[source],floor=D(albedo='Rgb(.72,.72,.72)',specular=.18,roughness=.38))
        with open(name+'.rdla') as stream:
            text=stream.read().replace('rotate(-14,1,0,0)*translate(0,1.4,4.2)','rotate(-48,1,0,0)*translate(0,2.1,1.9)')
        with open(name+'.rdla','w') as stream:
            stream.write(text.replace('["image_width"]=320,["image_height"]=160','["image_width"]=192,["image_height"]=96'))

for label in ('relief','control','mirror','moving','tangent'):
    path=Path('bump52-'+label+'.rdla')
    data=path.read_text().replace('["roughness"]=0.3','["roughness"]=0.3,["specular"]=0').replace('["metallic"]=1','["metallic"]=0')
    Path('bump52-'+label+'-matte.rdla').write_text(data)

def mesh_emitter52(label, faces, height=.48, transform='', normalized='true'):
    points=[(-.98,-.73),(1.22,-.73),(1.22,.97),(-.98,.97),(.12,.12)]
    vertices=','.join('Vec3(%g,%g,%g)'%(x,height,z) for x,z in points)
    indices=','.join(str(index) for face in faces for index in face)
    counts=','.join(str(len(face)) for face in faces)
    geo='RdlMeshGeometry("/emitter52")'
    declaration=geo+'{["is_subd"]=false,["vertex_list_0"]={'+vertices+'},["vertices_by_index"]={'+indices+'},["face_vertex_count"]={'+counts+'}}\n'
    light=('MeshLight','["geometry"]='+geo+',["normalized"]='+normalized+',["intensity"]=1,["visible_in_camera"]=0'+transform)
    name='mesh52-'+label
    scene(name,[],[light],maps=declaration,floor=D(albedo='Rgb(.72,.72,.72)',specular=.18,roughness=.38))
    path=Path(name+'.rdla')
    data=path.read_text().replace('rotate(-14,1,0,0)*translate(0,1.4,4.2)','rotate(-48,1,0,0)*translate(0,2.1,1.9)')
    path.write_text(data.replace('["image_width"]=320,["image_height"]=160','["image_width"]=192,["image_height"]=96'))

mesh_emitter52('quad',[(0,1,2,3)])
mesh_emitter52('tri',[(0,1,2)])
mesh_emitter52('split',[(0,1,4),(1,2,4),(2,3,4),(3,0,4)])
mesh_emitter52('far',[(0,1,2,3)],height=12)
mesh_emitter52('reverse',[(0,3,2,1)])
mesh_emitter52('motion',[(0,1,2,3)],transform=',["node_xform"]=blur(translate(0,0,0),translate(.4,.1,.2))')
mesh_emitter52('raw',[(0,1,2,3)],normalized='false')


# Coated base facets and the coat's independent bump, with and without refraction.
facet_coat = dict(show_clearcoat='true', clearcoat=.85, clearcoat_roughness=.32,
                  clearcoat_refractive_index=1.5, roughness=.42, metallic=1,
                  metallic_color='Rgb(.92,.9,.85)')
facet_coat_normal = dict(use_independent_clearcoat_normal='true',
                         independent_clearcoat_normal='ImageNormalMap("/relief")')
facet_scene('coat', 'relief', [
    facet_coat | dict(clearcoat_bending='false'),
    facet_coat | dict(clearcoat_bending='true', clearcoat_thickness=.5,
                      clearcoat_attenuation_color='Rgb(.85,.65,.45)'),
    facet_coat | facet_coat_normal | dict(clearcoat_bending='true', clearcoat_internal_reflections='true'),
    facet_coat | facet_coat_normal | dict(clearcoat_bending='false', clearcoat_model=0),
], [key, env])
facet_scene('coat-furnace', 'relief', [
    facet_coat | dict(clearcoat_bending='true', clearcoat_internal_reflections='true',
                      roughness=r, metallic_color='Rgb(.99,.99,.99)')
    for r in (.24, .65)
], [('EnvLight', '["intensity"]=1')])

# A strong base map keeps the original glossy lobe under the physical stack.
# The same stack with a flat map can instead use the layer walk.
facet_stack = dict(physical_layers='true', layer_walk='true',
                   layer_1_mask=.45, layer_1_ior=1.5, layer_1_roughness=.29,
                   layer_1_thickness_mm=.2, layer_1_absorption='Rgb(.8,.9,.95)',
                   layer_2_mask=.55, layer_2_ior=1.35, layer_2_roughness=.48,
                   layer_2_normal='Vec3(.2,.1,.97)', layer_2_thickness_mm=.12,
                   layer_2_scattering='Rgb(3,3,3)')
facet_substrates = [facet_stack | dict(metallic=1, roughness=.39),
                   facet_stack | dict(roughness=.32, albedo='Rgb(.4,.25,.1)')]
facet_scene('layers', 'relief', facet_substrates, [key, env])
facet_scene('layers-flat', 'flat', facet_substrates, [key, env])


def fabric52(**controls):
    return 'DwaFabricMaterial', ','.join(f'["{name}"]={value}' for name, value in controls.items())


fabric52_warp = dict(warp_color='Rgb(.8,.19,.08)', warp_roughness=.38, warp_thread_coverage=1)
fabric52_dual = dict(use_independent_weft_attributes='true', warp_color='Rgb(.8,.19,.08)', warp_roughness=.38,
                     weft_color='Rgb(.07,.34,.8)', weft_roughness=.7, warp_thread_coverage=.5)
fabric52_sun = ('DistantLight', '["node_xform"]=rotate(-48,1,0,0)*translate(.6,2,1.8),["intensity"]=4')
scene('fabric52-weave', [fabric52(**fabric52_warp),
                        fabric52(**fabric52_dual, warp_thread_elevation=28),
                        fabric52(**fabric52_dual, use_UVs_for_thread_direction='false')],
      [fabric52_sun])
scene('fabric52-sampling', [fabric52(**fabric52_dual, warp_thread_elevation=28, casts_caustics='true'),
                           fabric52(show_diffuse='false', **fabric52_warp)],
      [key, env])
scene('fabric52-diffuse', [fabric52(show_specular='false'),
                          fabric52(fabric_diffuse_scattering=1),
                          fabric52(fabric_diffuse_scattering=0, warp_color='Rgb(0,0,0)',
                                   diffuse_transmission_color='Rgb(.2,.6,.35)')],
      [key, env])
fabric52_map = 'ConstantColorMap("/thread52"){["color_value"]=Rgb(.26,.65,.41)}\n'
scene('fabric52-mapped', [fabric52(warp_thread_direction='bind(ConstantColorMap("/thread52"),Vec3(1,0,0))',
                                  warp_color='bind(ConstantColorMap("/thread52"),Rgb(.9,.6,.7))',
                                  warp_thread_elevation=32, warp_thread_coverage=1),
                         fabric52(warp_thread_direction='Vec3(.26,.65,.41)', warp_color='Rgb(.234,.39,.287)',
                                  warp_thread_elevation=32, warp_thread_coverage=1)],
      [fabric52_sun], maps=fabric52_map)


# Projected textures use different colors and oriented edges on the cube faces.
def triplanar52(label, extra='', wrap='true', source_space='"raw"', file='"tx/corners.tx"', **params):
    name = 'triplanar52-' + label
    kind = 'ProjectTriplanarMap_v2'
    controls = dict(projection_mode=1, number_of_textures=1, source_color_space=source_space,
                    positive_x_texture=file, positive_x_wrap_around=wrap)
    controls.update(params)
    maps = extra + map_node(kind, 'tri52', **controls)
    material = D(albedo=map_bind(kind, 'tri52'), specular=0)
    scene(name, [material], [key, env], maps=maps)
    path = Path(name + '.rdla')
    path.write_text(path.read_text().replace('["image_width"]=320,["image_height"]=160',
                                             '["image_width"]=160,["image_height"]=80'))


triplanar52('single')
triplanar52('projector', projection_mode=0, projector='PerspectiveCamera("/triProjector52")',
            extra='PerspectiveCamera("/triProjector52"){["node_xform"]=rotate(34,0,1,0)*translate(.12,.22,.07)}\n',
            wrap='false', positive_x_scale='Vec2(.43,.64)', positive_x_offset='Vec2(.09,.04)',
            positive_x_rotation=27, positive_x_rotation_center='Vec2(.13,-.08)')
triplanar52('trs', projection_mode=2, number_of_textures=3, TRS_order=4, rotation_order=2,
            translate='Vec3(.05,.1,.2)', rotate='Vec3(27,-14,19)', scale='Vec3(.65,1.3,1.1)',
            positive_y_texture='"tx/corners.tx"', positive_z_texture='"tx/corners.tx"',
            positive_y_active='false', positive_z_swap_st='true', positive_z_invert_s='true',
            positive_y_rotation=32, randomize_flip='true', randomize_rotation='true',
            randomize_offset='true', random_seed=925, transition_width=.8)
triplanar52('six', number_of_textures=6,
            projection_matrix='rotate(146,0,1,0)', transition_width=1,
            positive_y_texture='"tx/corners.tx"', positive_z_texture='"tx/A.1001.exr"',
            negative_x_texture='"tx/B.1001.exr"', negative_y_texture='"tx/B.1002.exr"',
            negative_z_texture='"tx/corners.tx"', negative_z_invert_t='true')
triplanar52('explicit', input_position_source=2,
            input_position='bind(AttributeMap("/triUV52"),Vec3(3,3,3))',
            input_normal='Vec3(0,0,1)', positive_x_scale='Vec2(.7,.5)',
            extra=map_node('AttributeMap', 'triUV52', map_type=2))
triplanar52('hex', hex_tiling='true', wrap='false', hex_rotation=.83,
            hex_offset=.61, hex_falloff=.37, random_seed=-41, transition_width=.9,
            positive_x_rotation=13, positive_x_scale='Vec2(.37,.54)')
triplanar52('minified', projection_mode=2, scale='Vec3(.19,1.1,.19)',
            positive_x_rotation=32, positive_x_scale='Vec2(.23,.44)')

# Typed MaterialX remapping and conditional selection.
mx52_range = [
    ('ND_range_color3', {'in': 'Rgb(.9,.6,.35)', 'inlow': 'Rgb(.8,.3,.2)',
        'inhigh': 'Rgb(.2,.3,.8)', 'outlow': 'Rgb(.35,.25,.3)',
        'outhigh': 'Rgb(.8,.8,.9)', 'gamma': 'Rgb(.5,1.3,2)'}),
    ('ND_remap_color3FA', {'in': map_bind('ND_range_color3', 'mx52_0'),
        'inlow': .2, 'inhigh': .45, 'outlow': .16, 'outhigh': .65,
        'gamma': 1.8, 'doclamp': 'true'}),
    ('ND_range_vector2FA', {'in': 'Vec2(.25,.68)', 'inlow': .1, 'inhigh': .7,
        'outlow': .15, 'outhigh': .75, 'disable': 'true'}),
    ('ND_remap_float', {'in': map_bind('ND_range_color3', 'mx52_0', '.85'),
        'inlow': .3, 'inhigh': .6, 'outlow': .22, 'outhigh': .88, 'gamma': .75}),
]
scene('mx52-remap', [map_ball(map_bind(kind, f'mx52_{i}')) for i, (kind, _) in enumerate(mx52_range)],
      [key, env], maps=''.join(map_node(kind, f'mx52_{i}', **attrs)
                               for i, (kind, attrs) in enumerate(mx52_range)))

mx52_compare = [
    ('ND_ifequal_color3', dict(in1='Rgb(.45,.1,.7)', in2='Rgb(.2,.6,.25)',
        value1=map_bind('CheckerboardMap', 'mx52_check', '1'), value2=.75)),
    ('ND_ifgreater_color3', dict(in1='Rgb(.6,.5,.1)', in2='Rgb(.12,.25,.8)',
        value1=.35, value2=.35)),
    ('ND_ifgreatereq_color3', dict(in1='Rgb(.6,.5,.1)', in2='Rgb(.12,.25,.8)',
        value1=.35, value2=.35)),
    ('ND_ifgreater_vector2', dict(in1='Vec2(.4,.6)', in2='Vec2(.7,.12)',
        value1=.35, value2=.65, disable='true')),
]
scene('mx52-conditional', [map_ball(map_bind(kind, f'mx52_{i}')) for i, (kind, _) in enumerate(mx52_compare)],
      [key, env], maps=map_node('CheckerboardMap', 'mx52_check', color_A='Rgb(.25,.25,.25)',
                               color_B='Rgb(.75,.75,.75)') +
      ''.join(map_node(kind, f'mx52_{i}', **attrs) for i, (kind, attrs) in enumerate(mx52_compare)))



# Glitter off stays native. Strict Metal rejects both active coordinate modes.
glitter52_base = dict(albedo='Rgb(.08,.095,.13)', specular=0, glitter_density=48,
                      glitter_size_A=.013, glitter_roughness_A=.14, glitter_seed=73)
scene('glitter52-off', [D(show_glitter='false', **glitter52_base)], [key, env])
scene('glitter52-object-reject', [D(show_glitter='true', glitter_space=4, **glitter52_base)], [key, env])
scene('glitter52-reference-reject', [D(show_glitter='true', glitter_space=5, **glitter52_base)], [key, env])

# Copy the sphere's positions and normals into authored reference primvars.
with open('glitter52-reference-reject.rdla') as glitter52_file:
    glitter52_text = glitter52_file.read()
glitter52_mesh = 'RdlMeshGeometry("/g0"){'
glitter52_head, glitter52_geometry = glitter52_text.split(glitter52_mesh, 1)
glitter52_decl = ''
glitter52_refs = [('ref_P', 'vertex_list_0'), ('ref_N', 'normal_list')]
for glitter52_key, glitter52_attr in glitter52_refs:
    glitter52_values = glitter52_geometry.split(f'["{glitter52_attr}"]={{', 1)[1].split('}', 1)[0]
    glitter52_decl += (f'UserData("/{glitter52_key}"){{["vec3f_key"]="{glitter52_key}",'
                       f'["vec3f_values_0"]={{{glitter52_values}}}}}\n')
with open('glitter52-reference-reject.rdla', 'w') as glitter52_file:
    glitter52_file.write(glitter52_head + glitter52_decl + glitter52_mesh +
                         '["primitive_attributes"]={UserData("/ref_P"),UserData("/ref_N")},' +
                         glitter52_geometry)

# MultiChannelToFloatMap is a nearest-axis mask, not a component extractor.
for suffix, entries in [
    ('rgb', [(0,'.94,.08,.04',.2),(1,'.1,.8,.06',.5),(2,'.08,.04,.86',.3),(1,'.8,0,0',1)]),
    ('cmyw', [(3,'0,.84,.9',.4),(4,'.9,0,.81',.4),(5,'.88,.86,0',.4),(6,'.7,.7,.7',.4)]),
    ('cut', [(6,'.45,.45,.45',.2),(0,'0,0,0',1),(3,'.1,.9,.95',.5),(4,'.95,0,.95',.01)])]:
    multi_kind = 'MultiChannelToFloatMap'
    scene('channels52-'+suffix, [map_ball(map_bind(multi_kind, f'channel{i}')) for i in range(4)],
          [key, env], maps=''.join(map_node(multi_kind, f'channel{i}', mode=mode,
          input=f'Rgb({color})', tolerance=tolerance) for i,(mode,color,tolerance) in enumerate(entries)))

# Height-atlas node sequence used on the working sculpture.
uv52 = map_node('ND_texcoord_vector2','uv52',index=0)
uv52 += map_node('ND_clamp_vector2','bounds52',**{'in':map_bind('ND_texcoord_vector2','uv52','Vec2(1,1)'),
                'low':'Vec2(0,0)', 'high':'Vec2(1.999999,.999999)'})
uv52 += map_node('ND_convert_vector2_vector3','height52',
                 **{'in':map_bind('ND_clamp_vector2','bounds52','Vec2(1,1)')})
convert52 = [('float_color3','.47'),('float_vector2','.81'),('float_vector3','.33'),
             ('color3_vector3','Rgb(.3,.2,.77)'),('color3_vector2','Rgb(.38,.57,.99)'),
             ('vector2_color3','Vec2(.3,.75)'),('vector3_color3','Vec3(.2,.6,.8)'),
             ('vector3_vector2','Vec3(.7,.4,.6)')]
for k in (0,4):
    group52 = [('ND_convert_'+variant, val) for variant,val in convert52[k:k+4]]
    scene('convert52-'+str(k), [map_ball(map_bind(kind,'cvt'+str(i))) for i,(kind,_) in enumerate(group52)],
          [key,env], maps=''.join(map_node(kind,'cvt'+str(i),**{'in':val}) for i,(kind,val) in enumerate(group52)))
scene('convert52-atlas',[map_ball(map_bind('ND_convert_vector2_vector3','height52'))],
      [key,env], maps=uv52)
