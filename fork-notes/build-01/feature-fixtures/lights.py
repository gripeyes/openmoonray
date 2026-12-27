from pathlib import Path
import json
import re
r=Path(__file__).parent
base=(r.parent.parent/'smoke-normal/scene.rdla').read_text()
base=base.replace('image_width=96, image_height=96','image_width=64, image_height=64')
a=base.index('local key='); z=base.index('local lights=',a)
xform='rotate(-45,1,0,0)*rotate(-25,0,1,0)*translate(-3,4,4)'
attrs=dict(RectLight='width=2,height=1.5', DiskLight='radius=.8', SphereLight='radius=.8',
           SpotLight='lens_radius=.65,inner_cone_angle=25,outer_cone_angle=75', PortalLight='width=3,height=3')
def scene(light='RectLight',change='',setup='',layer=None):
    text=base[:a]+setup+f'\nlocal key={light}("key"){{color=Rgb(1,.95,.9),intensity=18,{attrs[light]},node_xform={xform}'+change+'}\n'+base[z:]
    if layer: text=text.replace('{ball,"",warm,lights}',layer)
    return text
manifest=[]
def write(case,a,b,existing=True):
    paths=[]
    for role,body in [('default',a),('changed',b)]:
        path=r/f'{case}-{role}.rdla'
        path.write_text(body)
        paths.append(str(path))
    manifest.append(dict(case=case,default=paths[0],changed=paths[1],installed_default=existing))
for light in ('RectLight','DiskLight','SphereLight','SpotLight'):
    tag=light.removesuffix('Light').lower()
    write(tag+'-intensity',scene(light),scene(light,',exposure=1'))
    name=str(r/'fixture.ies')
    write(tag+'-ies',scene(light),scene(light,f',use_ies=true,ies_file="{name}",ies_angle_scale=1'))
for light in ('RectLight','DiskLight'):
    tag=light.removesuffix('Light').lower()
    write(tag+'-spread',scene(light),scene(light,',use_shaping=true,spread=.32,cone_softness=.4'))
    write(tag+'-focus',scene(light,',use_shaping=true,spread=.55'),scene(light,',use_shaping=true,spread=.55,emission_focus=7'),False)
    write(tag+'-focus-tint',scene(light,',use_shaping=true,spread=.7,emission_focus=3'),scene(light,',use_shaping=true,spread=.7,emission_focus=3,focus_tint=Rgb(.1,.5,1)'),False)
write('normalized',scene(),scene(change=',normalized=false'))
s0=scene(change=',apply_scene_scale=false')
s1=scene(change=',apply_scene_scale=true').replace('scene_scale=1','scene_scale=.25')
write('scene-scale-light',s0,s1)
write('intensity-filter',scene(),scene(change=',light_filters={filter}',setup='local filter=IntensityLightFilter("attenuate"){intensity=.25}'))
write('light-linking',scene(),scene(setup='local off=LightSet("excluded"){}',layer='{ball,"",warm,off}'))
env='local env=EnvLight("environment"){color=Rgb(.9,.7,.5),intensity=1}\n'
write('portal',scene('PortalLight',',light=env',setup=env).replace('LightSet("lights"){key}', 'LightSet("lights"){key,env}'),
      scene('PortalLight',',light=env,exposure=1',setup=env).replace('LightSet("lights"){key}', 'LightSet("lights"){key,env}'))
write('sphere-focus',scene('SphereLight',',use_shaping=true,cone_angle=80'),scene('SphereLight',',use_shaping=true,cone_angle=80,emission_focus=7'),False)
(r/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
