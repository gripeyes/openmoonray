from pathlib import Path
import json
p=Path(__file__).parent
config='/Applications/Houdini/Houdini22.0.508/Frameworks/Houdini.framework/Versions/Current/Resources/packages/ocio/houdini-config-v3.0.0_aces-v2.0_ocio-v2.5.ocio'
base='''SceneVariables {image_width=64,image_height=64,scene_scale=1,pixel_samples=4,lock_frame_noise=true}
PerspectiveCamera("cam"){node_xform=translate(0,0,4),focal=40,near=.001,film_width_aperture=24}
local wall=RdlMeshGeometry("wall"){vertex_list_0={Vec3(-2,-2,0),Vec3(2,-2,0),Vec3(2,2,0),Vec3(-2,2,0)},face_vertex_count={4},vertices_by_index={0,1,2,3},uv_list={Vec2(0,0),Vec2(1,0),Vec2(1,1),Vec2(0,1)},is_subd=false}
GeometrySet("geo"){wall}
local tex=ImageMap("texture"){gamma=0,texture="%s"%s}
local m=DwaBaseMaterial("matte"){albedo=bind(tex),show_specular=false}
local l=LightSet("lights"){DistantLight("light"){intensity=3}}
Layer("layer"){{wall,"",m,l}}
'''
rows=[]
for k,space in [('raw','raw'),('linear','lin_rec709'),('ocio-srgb','srgb_texture')]:
    a=p/(k+'-default.rdla'); b=p/(k+'-changed.rdla')
    a.write_text(base%(p/'chart.tx',''))
    b.write_text(base%(p/'chart.tx',',source_color_space="'+space+'"'))
    rows.append(dict(case=k,default=str(a),changed=str(b),installed_default=True,ocio=config))
(p/'manifest.json').write_text(json.dumps(rows,indent=2))
