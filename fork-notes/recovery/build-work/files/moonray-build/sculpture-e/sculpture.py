#!/usr/bin/env python3
"""Generate the shared native MoonRay comparison scene in metres."""
import argparse
import json
import math
from pathlib import Path


def vec(kind, values):
    return kind + '(' + ','.join(f'{x:.7g}' for x in values) + ')'


def array(values):
    return '{' + ','.join(map(str, values)) + '}'


def mesh(name, vertices, faces, smooth=False, uv_faces=None):
    properties = [
        'vertex_list_0=' + array(vec('Vec3', p) for p in vertices),
        'face_vertex_count=' + array(len(face) for face in faces),
        'vertices_by_index=' + array(i for face in faces for i in face),
        'is_subd=false',
        'smooth_normal=' + ('true' if smooth else 'false'),
    ]
    if uv_faces:
        properties.append('uv_list=' + array(vec('Vec2', st) for face in uv_faces for st in face))
    return f'local {name}=RdlMeshGeometry("{name}")' + '{' + ',\n'.join(properties) + '}'


def folded_surface(theta, phi):
    t = math.cos(theta)
    r = math.sin(theta)
    twist = phi + t - 0.3*t*t
    grain = 1 + .21*math.cos(3*twist+.8*t) + .065*math.cos(8*twist-.8*t)
    width = .74*grain*r*(1-.18*t)
    x = -.58+.21*math.sin(1.9*t)+width*math.cos(phi)
    y = .37+1.25*t + .075*r*math.sin(2*phi+2.7*t)
    z = .15+.18*math.sin(2.2*t)+.64*width*math.sin(phi)
    return x,y,z


def sculpture(rings=66, slices=104):
    points = [folded_surface(0, 0)] + [folded_surface(math.pi*j/rings, math.tau*i/slices)
                         for j in range(1,rings) for i in range(slices)] + [folded_surface(math.pi,0)]
    faces = []
    bottom = len(points)-1
    for i in range(slices):
        follow = (i+1)%slices
        faces.append((0, 1+follow, 1+i))
        for row in range(rings-2):
            a = 1+row*slices
            b = a+slices
            faces.append((a+i,a+follow,b+follow,b+i))
        a = bottom-slices
        faces.append((a+i,a+follow,bottom))
    return mesh('sculpture', points, faces, True)


def bronze_ring(n=100, m=26):
    vertices = []
    for i in range(n):
        theta = math.tau*i/n
        for j in range(m):
            phi = math.tau*j/m
            radius = .43+.075*math.cos(phi)
            x = radius*math.cos(theta)
            y = radius*math.sin(theta)
            z = .075*math.sin(phi)
            vertices.append((1.24+x, -.43+.91*y-.41*z, .72+.41*y+.91*z))
    faces = [(i*m+j, ((i+1)%n)*m+j, ((i+1)%n)*m+((j+1)%m), i*m+((j+1)%m))
             for i in range(n) for j in range(m)]
    return mesh('bronze_ring', vertices, faces, True)


def plinth(name, lo, hi):
    x,y,z=lo
    X,Y,Z=hi
    vertices=[(x,y,z),(X,y,z),(X,y,Z),(x,y,Z),(x,Y,z),(X,Y,z),(X,Y,Z),(x,Y,Z)]
    faces=[(0,1,2,3),(7,6,5,4),(3,2,6,7),(1,0,4,5),(2,1,5,6),(0,3,7,4)]
    uv=[(0,0),(1,0),(1,1),(0,1)]
    return mesh(name, vertices, faces, uv_faces=[uv]*len(faces))


def make_scene(width, height, samples, tx_path):
    header = f"""SceneVariables {{
 scene_scale=1, image_width={width}, image_height={height}, sampling_mode=0,
 pixel_samples={samples}, light_samples=2, bsdf_samples=2, bssrdf_samples=2,
 max_depth=7, max_diffuse_depth=2, lock_frame_noise=true
}}
PerspectiveCamera("gallery"){{
 node_xform=translate(0,.24,6.65), focal=35, film_width_aperture=32, near=.001
}}
"""
    material_and_lighting = """
local glass=SphereGeometry("glass"){radius=.53,node_xform=translate(1.08,-.29,-.28)}
local marble=DwaSolidDielectricMaterial("marble"){
 albedo=Rgb(.71,.61,.48), roughness=.27, refractive_index=1.48,
 scattering_color=Rgb(.79,.62,.44), scattering_radius=.048
}
local clear=DwaRefractiveMaterial("glass_shader"){
 refractive_index=1.48, roughness=.075, transmission_color=Rgb(.88,.96,.96)
}
local bronze=DwaBaseMaterial("bronze"){
 metallic=1, metallic_color=Rgb(.68,.35,.15), metallic_edge_color=Rgb(.91,.68,.39),
 roughness=.22
}
local room=DwaBaseMaterial("room"){
 albedo=Rgb(.115,.135,.15), roughness=.67
}
local pedestal=DwaBaseMaterial("pedestal"){
 albedo=bind(pedestal_color,Rgb(.41,.44,.49)), roughness=.58
}
local key=RectLight("key"){
 intensity=39, color=Rgb(1,.87,.70), width=2.4, height=2.65,
 node_xform=rotate(-29,1,0,0)*rotate(-27,0,1,0)*translate(-3.2,3.55,4.7)
}
local rim=RectLight("rim"){
 intensity=36, color=Rgb(.59,.76,1), width=1.6, height=2.1,
 node_xform=rotate(-36,1,0,0)*rotate(154,0,1,0)*translate(1.8,3,-2.1)
}
local fill=RectLight("fill"){
 intensity=14, color=Rgb(.76,.88,1), width=2, height=1.9,
 node_xform=rotate(-13,1,0,0)*rotate(40,0,1,0)*translate(3.0,1.7,4.6)
}
local strip=RectLight("glass_strip"){
 intensity=13, color=Rgb(1,.95,.85), width=.42, height=2.2,
 node_xform=rotate(58,0,1,0)*translate(2.6,.6,1.8)
}
local wash=RectLight("background_wash"){
 intensity=22, color=Rgb(.52,.67,1), width=3, height=2.3,
 node_xform=rotate(-8,1,0,0)*rotate(-18,0,1,0)*translate(-2.2,2.4,-.9)
}
local backdrop_lights=LightSet("backdrop_lights"){key,fill,wash}
local lights=LightSet("gallery_lights"){key,rim,fill,strip}
GeometrySet("subjects"){sculpture,cast_base,bronze_ring,glass,floor,display,backdrop}
Layer("gallery_layer"){
 {sculpture,"",marble,lights},{cast_base,"",pedestal,lights},
 {bronze_ring,"",bronze,lights},{glass,"",clear,lights},
 {floor,"",room,lights},{display,"",pedestal,lights},{backdrop,"",room,backdrop_lights}
}
"""
    floor=mesh('floor',[(-16,-1.13,13),(16,-1.13,13),(16,-1.13,-13),(-16,-1.13,-13)],[(0,1,2,3)])
    backdrop=mesh('backdrop',[(-14,-1.13,-5),(14,-1.13,-5),(14,9,-5),(-14,9,-5)],[(0,1,2,3)])
    base=plinth('cast_base',(-1.54,-1.128,-.63),(.36,-.84,.93))
    display=plinth('display',(.46,-1.128,-.84),(1.85,-.83,1.14))
    texture='local pedestal_color=ImageMap("pedestal_color"){texture='+json.dumps(str(tx_path.resolve()))+'}'
    return '\n'.join((header,sculpture(),bronze_ring(),floor,backdrop,base,display,texture,material_and_lighting))


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('texture', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--width',type=int,default=960)
    parser.add_argument('--height',type=int,default=540)
    parser.add_argument('--samples',type=int,default=9)
    args=parser.parse_args()
    args.output.write_text(make_scene(args.width,args.height,args.samples,args.texture))
