#!/usr/bin/env python3
"""Generate paired-seed RDLA for Batch 31C's scratch random-walk renderer.

The stock DwaBaseMaterial schema selects the random-walk lobe. The scratch
library must read the per-case environment printed in the JSON manifest.
The geometry and illumination are synthetic tests of transport, with no
measured material fits. Use the same scene and frame for both variants.
"""

import argparse
import json
from pathlib import Path


# WALK_MODE 1 uses apparent albedo and artist distance. Mode 2 uses
# single-scatter albedo and physical mean free path. Distances are in mm.
CASES = {
    # name: (color, distance, anisotropy, mode, radius in m, camera Z in m)
    "skin": ((0.75, 0.39, 0.24), 2.5, 0.25, 1, 0.24, 1.05),
    "wax": ((0.95, 0.77, 0.43), 20, 0.35, 1, 0.24, 1.05),
    "dense-marble": ((0.88, 0.88, 0.87), 1.5, 0.05, 2, 0.65, 2.8),
    "white-furnace": ((1, 1, 1), 35, 0, 2, 0.16, 0.7),
    "thin-edge": ((0.92, 0.8, 0.63), 6, 0.3, 2, None, 1.42),
    "interior": ((0.96, 0.94, 0.9), 20, 0.25, 2, 0.24, 1.05),
}

# The wedge is 62 x 62 cm and thickens from 1.5 to 50 mm. The six quads
# face outward, so exits can be traced through the back and all four edges.
WEDGE = """local object = RdlMeshGeometry("sample") {
    vertex_list_0 = {
        Vec3(-0.31,-0.31,0), Vec3(0.31,-0.31,0),
        Vec3(0.31,0.31,0), Vec3(-0.31,0.31,0),
        Vec3(-0.31,-0.31,-0.0015), Vec3(0.31,-0.31,-0.05),
        Vec3(0.31,0.31,-0.05), Vec3(-0.31,0.31,-0.0015)
    },
    face_vertex_count = {4,4,4,4,4,4},
    vertices_by_index = {0,1,2,3,7,6,5,4,4,5,1,0,3,2,6,7,4,0,3,7,1,5,6,2},
    is_subd = false
}"""

INTERIOR_MAPS = """local pigment = NoiseMap_v2("pigment") {
    space = 2, seed = 17, frequency_multiplier = 28, max_level = 1,
    color_A = Rgb(0.45,0.16,0.09), color_B = Rgb(1,0.95,0.86)
}
local density = NoiseMap_v2("density") {
    space = 2, seed = 31, frequency_multiplier = 37, max_level = 1,
    color_A = Rgb(0.35,0.35,0.35), color_B = Rgb(1,1,1)
}"""


def shell(r):
    # Closed, outward facing latitude mesh with one vertex per pole.
    from math import sin,cos,pi
    w,h=48,24
    points=[(0,-r,0)]
    faces=[]
    def vertex(j,k):
        return 1+(j-1)*w+k%w
    for j in range(1,h):
        t=pi*(j/h-.5)
        for k in range(w):
            a=2*pi*k/w
            points.append((r*cos(t)*cos(a),r*sin(t),-r*cos(t)*sin(a)))
            if j==1: faces.append([0,vertex(j,k+1),vertex(j,k)])
            else: faces.append([vertex(j-1,k),vertex(j-1,k+1),vertex(j,k+1),vertex(j,k)])
    for k in range(w):faces.append([vertex(h-1,k),vertex(h-1,k+1),len(points)])
    points.append((0,r,0))
    return ('local object = RdlMeshGeometry("sample"){is_subd=false,smooth_normal=true,vertex_list_0={'+
        ','.join('Vec3(%.8g,%.8g,%.8g)'%v for v in points)+'},face_vertex_count={'+
        ','.join(str(len(f)) for f in faces)+'},vertices_by_index={'+
        ','.join(str(i) for f in faces for i in f)+'}}')


def scene(case, frame, size, pixel_samples):
    *_, radius, camera_z = CASES[case]
    geometry = (
        WEDGE if radius is None
        else shell(radius)
    )
    furnace = case == "white-furnace"
    thin_edge = case == "thin-edge"
    env_intensity = 1 if furnace else (0.06 if thin_edge else 0.35)
    extra_light = ""
    if thin_edge:
        extra_light = """local key = RectLight("back") {
    color = Rgb(1,1,1), intensity = 8, width = 0.75, height = 0.75,
    node_xform = rotate(180,0,1,0)*translate(0,0,-0.42), visible_in_camera = 0
}
"""
    elif not furnace:
        extra_light = """local key = RectLight("key") {
    color = Rgb(1,1,1), intensity = 10, width = 1, height = 1,
    node_xform = rotate(-45,1,0,0)*translate(0,1.3,1.3), visible_in_camera = 0
}
"""
    lights = "env" if furnace else "env,key"
    maps = INTERIOR_MAPS if case == "interior" else ""
    # Bind through disabled specular inputs to keep both map nodes in the
    # shader update graph. Scratch pbr samples them by name at collisions.
    map_dependencies = ", roughness = bind(pigment), specular = bind(density)" if maps else ""
    return f"""SceneVariables {{
    frame = {frame}, lock_frame_noise = false, scene_scale = 1,
    image_width = {size}, image_height = {size}, pixel_samples = {pixel_samples},
    light_samples = 2, bsdf_samples = 1, bssrdf_samples = 1,
    max_depth = 3, max_diffuse_depth = 1
}}
PerspectiveCamera("cam") {{
    node_xform = translate(0,0,{camera_z}), focal = 40, film_width_aperture = 24, near = 0.001
}}
{geometry}
GeometrySet("geo") {{object}}
{maps}
local material = DwaBaseMaterial("walk") {{
    albedo = Rgb(1,1,1), show_diffuse = true, show_specular = false,
    bssrdf = 2, scattering_radius = 0.12, scattering_color = Rgb(1,1,1){map_dependencies}
}}
local env = EnvLight("env") {{
    color = Rgb(1,1,1), intensity = {env_intensity}, exposure = 0,
    sample_upper_hemisphere_only = false, visible_in_camera = 0
}}
{extra_light}local lights = LightSet("lights") {{{lights}}}
Layer("layer") {{{{object,"",material,lights}}}}
"""


def positive_int(value):
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return number


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Frames 50 onward change the renderer seed. The JSON manifest carries "
        "the required scratch renderer environment. pixel_samples is the square root of spp.",
    )
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--case", action="append", choices=CASES)
    parser.add_argument("--seeds", default=8, type=positive_int)
    parser.add_argument("--size", default=64, type=positive_int)
    parser.add_argument("--pixel-samples", default=2, type=positive_int)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    manifest = {}
    for case in dict.fromkeys(args.case or CASES):
        color, distance, anisotropy, mode, *_ = CASES[case]
        rows = []
        for frame in range(50, 50 + args.seeds):
            path = args.output_dir / f"{case}-{frame}.rdla"
            path.write_text(scene(case, frame, args.size, args.pixel_samples), encoding="utf-8")
            rows.append({"frame": frame, "rdla": str(path.resolve())})
        manifest[case] = {
            "env": {
                "WALK_COLOR": ",".join(map(str, color)),
                "WALK_MM": str(distance),
                "WALK_G": str(anisotropy),
                "WALK_MODE": str(mode),
            },
            "scenes": rows,
        }
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
