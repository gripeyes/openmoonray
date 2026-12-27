#!/usr/bin/env python3
"""Write paired native material scenes and manifests from staged shader metadata."""

import argparse
import csv
import json
import math
import subprocess
from tempfile import TemporaryDirectory
from functools import lru_cache
from pathlib import Path
from shutil import copyfile


HERE = Path(__file__).resolve().parent
STAGED = HERE.parents[1] / "install/shader_json"
INSTALLED = Path("/Applications/MoonRay/installs/openmoonray/shader_json")
PRIOR_TEXTURES = Path.home() / "coding/moonray-dev/batch-02b"


@lru_cache(maxsize=None)
def schema(directory, kind):
    path = directory / f"{kind}.json"
    if path.is_file():
        return json.loads(path.read_text())["scene_classes"][kind]["attributes"]
    return {}


class Scene:
    def __init__(self, staged, installed):
        self.staged = staged
        self.installed = installed
        self.installed_compatible = True
        self.lines = []

    def node(self, kind, name=None, **attributes):
        declared = schema(self.staged, kind)
        previous = schema(self.installed, kind)
        if not declared:
            raise ValueError(f"{kind} has no staged schema")
        if not previous:
            self.installed_compatible = False
        for key, value in attributes.items():
            field = declared[key]
            if str(value).startswith("bind(") and not field.get("bindable"):
                raise ValueError(f"{kind}.{key} cannot take a map binding")
            enum = field.get("enum")
            if enum is not None and value not in enum.values():
                raise ValueError(f"{kind}.{key} received unknown enum value {value}")
            old = previous.get(key)
            if (not old or old["attrType"] != field["attrType"]
                    or (enum is not None and value not in old.get("enum", {}).values())
                    or (str(value).startswith("bind(") and not old.get("bindable"))):
                self.installed_compatible = False
        prefix = f'local {name} = {kind}("{name}")' if name else kind
        self.lines.append(prefix + " {")
        self.lines.extend(
            f'    ["{key}"] = {str(value).lower() if isinstance(value, bool) else value},'
            for key, value in attributes.items()
        )
        self.lines.append("}")


def rgb(red, green, blue):
    return f"Rgb({red},{green},{blue})"


def vec2(x, y):
    return f"Vec2({x},{y})"


def vec3(x, y, z):
    return f"Vec3({x},{y},{z})"


def array(values):
    return "{" + ",".join(map(str, values)) + "}"


def bind(name, scale=None):
    if scale is not None:
        return f"bind({name},{scale})"
    return f"bind({name})"


def mesh_skin(scene):
    # Closed, outward facing skin sample, approximately 32 mm across.
    rings, slices, radius = 12, 24, .016
    vertices = [vec3(0, radius, 0)]
    faces = []
    for ring in range(1, rings):
        theta = math.pi * ring / rings
        for segment in range(slices):
            phi = 2 * math.pi * segment / slices
            point = (radius * math.sin(theta) * math.cos(phi),
                     radius * math.cos(theta),
                     radius * math.sin(theta) * math.sin(phi))
            vertices.append(vec3(*(round(x, 8) for x in point)))
    bottom = len(vertices)
    vertices.append(vec3(0, -radius, 0))
    for segment in range(slices):
        following = (segment + 1) % slices
        faces.append((0, 1 + following, 1 + segment))
        for ring in range(rings - 2):
            upper = 1 + ring * slices
            lower = upper + slices
            faces.append((upper + segment, upper + following,
                          lower + following, lower + segment))
        last = bottom - slices
        faces.append((last + segment, last + following, bottom))
    scene.node("RdlMeshGeometry", "surface", vertex_list_0=array(vertices),
               face_vertex_count=array(len(face) for face in faces),
               vertices_by_index=array(i for face in faces for i in face),
               is_subd=False, smooth_normal=True)


def geometry(scene, shape):
    if shape == "skin":
        mesh_skin(scene)
    elif shape == "sphere":
        scene.node("SphereGeometry", "surface", radius=.76)
    else:
        scene.node("RdlMeshGeometry", "surface", is_subd=(shape == "subdiv"),
                   vertex_list_0=array([vec3(-.84, -.82, 0), vec3(.84, -.82, 0),
                                        vec3(.84, .82, 0), vec3(-.84, .82, 0)]),
                   face_vertex_count="{4}", vertices_by_index="{0,1,2,3}",
                   uv_list=array([vec2(0, 0), vec2(1, 0), vec2(1, 1), vec2(0, 1)]),
                   mesh_resolution=10, subd_scheme=0)
    scene.lines.append('GeometrySet("geo") {surface}')


def arrange(scene, shape):
    is_skin = shape == "skin"
    scene.node("SceneVariables", scene_scale=1, image_width=64, image_height=64,
               frame=1, lock_frame_noise=True, sampling_mode=0, pixel_samples=4,
               light_samples=2, bsdf_samples=2, bssrdf_samples=2, max_depth=4,
               max_diffuse_depth=2, enable_displacement=True)
    scene.node("PerspectiveCamera", "cam",
               node_xform="translate(0,0,.073)" if is_skin else "translate(0,0,3.8)",
               focal=40, film_width_aperture=24, near=.0001)
    geometry(scene, shape)
    if is_skin:
        lights = [("key", "rotate(-43,1,0,0)*rotate(-30,0,1,0)*translate(-.044,.049,.043)", .035, 8),
                  ("rim", "rotate(165,0,1,0)*translate(.028,.005,-.04)", .023, 12)]
    else:
        lights = [("key", "rotate(-43,1,0,0)*rotate(-30,0,1,0)*translate(-2.2,2.4,2.6)", 1.5, 12),
                  ("rim", "rotate(-14,1,0,0)*rotate(52,0,1,0)*translate(2.2,.65,.95)", .8, 8)]
    for name, transform, size, intensity in lights:
        scene.node("RectLight", name, color=rgb(1, 1, 1), node_xform=transform,
                   width=size, height=size, intensity=intensity, visible_in_camera=0)
    scene.node("EnvLight", "env", color=rgb(.62, .72, 1), intensity=.32, visible_in_camera=0)
    scene.lines.append('local lights = LightSet("lights") {key,rim,env}')


def fixtures(textures):
    neutral = dict(albedo=rgb(.38, .23, .13), roughness=.35, specular=.7)
    diffuse = {**neutral, "show_specular": False, "diffuse_roughness": .8}
    metal = {**neutral, "metallic": 1, "specular": 1, "roughness": .23,
             "metallic_color": rgb(.67, .34, .18), "metallic_edge_color": rgb(.9, .8, .7)}
    coat = dict(show_clearcoat=True, clearcoat=1, clearcoat_bending=True,
                clearcoat_refractive_index=1.52, clearcoat_roughness=.24)
    skin = dict(albedo=rgb(.68, .31, .19), roughness=.41, specular=.28,
                bssrdf=2, scattering_radius=.002, scattering_color=rgb(.88, .53, .32))
    artist = {**skin, "walk_input": 1, "walk_distance_mm": rgb(2.3, 1.25, .75)}
    fuzz = {**neutral, "show_fuzz": True, "fuzz": .8, "fuzz_albedo": rgb(.85, .58, .34),
            "fuzz_roughness": .38, "fuzz_density": 1.7}
    layers = dict(layer_1_mask=1, layer_1_ior=1.46, layer_1_roughness=.18,
                  layer_1_thickness_mm=.65, layer_1_absorption=rgb(.90, .60, .40),
                  layer_2_mask=1, layer_2_ior=1.60, layer_2_roughness=.33,
                  layer_2_thickness_mm=.42, layer_2_absorption=rgb(.51, .79, .93),
                  layer_3_mask=1, layer_3_ior=1.43, layer_3_roughness=.42,
                  layer_3_thickness_mm=.15, layer_3_absorption=rgb(.83, .78, .68))
    plain = {**neutral, "show_specular": False, "albedo": rgb(.72, .29, .12)}
    yield "skin-controlled-artist", "DwaSkinMaterial", "skin", skin, {
        "walk_input": 1, "walk_distance_mm": rgb(2.3, 1.25, .75), "walk_anisotropy": .22,
        "walk_exit_ior": 1.39, "walk_exit_roughness": .18,
    }, (), (), False, "RGB artist distance and exit interface with backlighting"
    yield "skin-controlled-physical", "DwaSkinMaterial", "skin", skin, {
        "walk_input": 2, "walk_distance_mm": rgb(2.6, 1.4, .75), "walk_anisotropy": .3,
    }, (), (), False, "Physical RGB mean free path with backlighting"
    yield "skin-moisture", "DwaSkinMaterial", "skin", artist, {
        "show_moisture": True, "moisture_mask": .82, "moisture_roughness": .12,
    }, (), (), False, "Wet skin highlight"
    color_noise = ("NoiseMap_v2", "veins", dict(space=4, seed=13, frequency_multiplier=160,
                   color_A=rgb(.16, .04, .08), color_B=rgb(1, .9, .75)))
    density_noise = ("NoiseMap_v2", "density", dict(space=4, seed=23, frequency_multiplier=140,
                     color_A=rgb(.25, .25, .25), color_B=rgb(1.7, 1.7, 1.7)))
    yield "walk-interior-color", "DwaSkinMaterial", "skin", artist, {
        "walk_interior_color": bind("veins"),
    }, (), (color_noise,), False, "Position-dependent interior tint"
    yield "walk-interior-density", "DwaSkinMaterial", "skin", artist, {
        "walk_interior_density": bind("density"),
    }, (), (density_noise,), False, "Position-dependent scattering density"
    yield "physical-layers", "DwaBaseMaterial", "sphere", neutral, {
        **layers, "physical_layers": True,
    }, (), (), False, "Three active physical layers with RGB absorption"
    layer_walk = {**layers, "physical_layers": True, "layer_1_scattering": rgb(.8, 1.3, 2.4),
                  "layer_2_scattering": rgb(.6, 1.1, 1.7), "layer_3_scattering": rgb(.2, .4, .8),
                  "specular": 0}
    yield "physical-layer-walk", "DwaBaseMaterial", "sphere", {**plain, **layer_walk}, {
        "layer_walk": True,
    }, (), (), False, "Scattering through a stack over a diffuse substrate"
    yield "measured-metal", "DwaBaseMaterial", "sphere", metal, {
        "metal_optics": 4,
    }, (), (), False, "Measured copper Fresnel"
    yield "thin-film-base", "DwaBaseMaterial", "sphere", {**metal, "metal_optics": 4}, {
        "film_target": 1, "film_thickness_nm": 385, "film_ior": 1.43,
    }, (), (), False, "Thin film on measured copper"
    yield "thin-film-layer", "DwaBaseMaterial", "sphere", {**metal, **layers, "physical_layers": True}, {
        "film_target": 3, "film_thickness_nm": 465, "film_ior": 1.38,
    }, (), (), False, "Thin film on the outside physical layer"
    yield "clearcoat-darkening", "DwaBaseMaterial", "sphere", {**neutral, **coat}, {
        "clearcoat_darkening": True,
    }, (), (), False, "Clearcoat energy attenuation"
    yield "clearcoat-roughening", "DwaBaseMaterial", "sphere", {**metal, **coat}, {
        "clearcoat_roughening": True,
    }, (), (), False, "Bending coat broadens the buried metal reflection"
    yield "clearcoat-internal-return", "DwaBaseMaterial", "sphere", {**metal, **coat}, {
        "clearcoat_internal_reflections": True,
    }, (), (), False, "Return from the bending coat to the metal"
    yield "polished-pigment", "DwaBaseMaterial", "plane", {
        **plain, **coat, "clearcoat_roughness": 0, "specular": 0,
    }, {"polished_pigment": True}, (), (), False, "Smooth bending coat over Lambert pigment"
    yield "diffuse-eon", "DwaBaseMaterial", "sphere", diffuse, {
        "use_eon": True,
    }, (), (), False, "Energy-preserving rough diffuse"
    yield "diffuse-porous", "DwaBaseMaterial", "sphere", diffuse, {
        "use_porous_diffuse": True,
    }, (), (), False, "Porous diffuse with a rough scattering tail"
    yield "sheen-ltc", "DwaBaseMaterial", "sphere", fuzz, {
        "use_ltc_sheen": True,
    }, (), (), False, "LTC sheen rim"
    yield "fuzz-flakes", "DwaBaseMaterial", "sphere", fuzz, {
        "fuzz_structure": 1,
    }, (), (), False, "SGGX flake fuzz structure"
    yield "fuzz-threads", "DwaBaseMaterial", "sphere", fuzz, {
        "fuzz_structure": 2, "fuzz_thread_angle": 40,
    }, (), (), False, "Directional thread fuzz on the same base"
    yield "fuzz-absorbing", "DwaBaseMaterial", "sphere", {**fuzz, "fuzz_structure": 2}, {
        "use_absorbing_fuzz_fibers": True,
    }, (), (), False, "Absorbing thread fibers"
    yield "secondary-specular", "DwaBaseMaterial", "sphere", neutral, {
        "secondary_specular": .86, "secondary_roughness": .10,
    }, (), (), False, "Second reflection width on the shoulders"
    height = ("NoiseWorleyMap_v2", "height", dict(space=4, frequency=14,
              use_smoothstep=True, smoothstep=vec2(.15, .95)))
    geometry_height = dict(height=bind("height", .075), zero_value=.5, bound_padding=.075)
    displacement = ("NormalDisplacement", "displace", geometry_height)
    autobump = ("NormalDisplacement", "displace", {**geometry_height, "autobump": True})
    yield "mesh-displacement", "DwaBaseMaterial", "subdiv", neutral, {}, (), (
        height, displacement,
    ), True, "Surface tessellation displaces along normals"
    yield "displacement-autobump", "DwaBaseMaterial", "subdiv", neutral, {}, (
        height, displacement,
    ), (height, autobump), True, "Residual fine detail on the same displacement"
    image_normal = ("ImageNormalMap", "normals", dict(tangent_space_normal_texture=textures["n"]))
    yield "normal-image", "DwaBaseMaterial", "plane", neutral, {"input_normal": "normals"}, (), (
        image_normal,
    ), False, "Tangent-space normal texture"
    yield "normal-microfacet", "DwaBaseMaterial", "plane", {**neutral, "input_normal": "normals"}, {
        "microfacet_normals": True,
    }, (image_normal,), (image_normal,), False, "Strong relief evaluated with microfacet normals"
    variance = ("NormalVarianceMap", "variance", dict(texture=textures["slopes"]))
    yield "normal-directional-aa", "DwaBaseMaterial", "plane", {**neutral, "input_normal": "normals"}, {
        "normal_AA_strategy": 2, "normal_variance": bind("variance"),
    }, (image_normal,), (image_normal, variance), False, "Directional normal variance from texture"
    projection = dict(projection_mode=2, input_position_source=0,
                      scale=vec3(.27, .27, .27), number_of_textures=1)
    triplanar = ("ProjectTriplanarMap_v2", "projected", {**projection, "gamma": 0,
                 "positive_x_texture": textures["c"]})
    triplanar_hex = (*triplanar[:2], {**triplanar[2], "hex_tiling": True})
    yield "triplanar-color", "DwaBaseMaterial", "sphere", neutral, {
        "albedo": bind("projected"),
    }, (), (triplanar,), False, "Native world projection over sphere axes"
    yield "triplanar-hex-color", "DwaBaseMaterial", "sphere", {**neutral, "albedo": bind("projected")}, {}, (
        triplanar,
    ), (triplanar_hex,), False, "Native hex blending on a repeating triplanar texture"
    triplanar_normal = ("ProjectTriplanarNormalMap_v2", "projected", {**projection,
                        "positive_x_texture": textures["n"]})
    triplanar_hex_normal = (*triplanar_normal[:2], {**triplanar_normal[2], "hex_tiling": True})
    yield "triplanar-hex-normal", "DwaBaseMaterial", "sphere", {**neutral, "input_normal": "projected"}, {}, (
        triplanar_normal,
    ), (triplanar_hex_normal,), False, "Native hex-blended triplanar tangent-space normal"
    uv = ("ND_texcoord_vector2", "uv", dict(index=0))
    tiled = ("ND_tiledimage_color3", "paint", dict(file=textures["c"],
             texcoord=bind("uv"), uvtiling=vec2(5, 5)))
    hexmap = ("ND_hextiledimage_color3", "paint", dict(file=textures["c"],
               texcoord=bind("uv"), tiling=vec2(5, 5)))
    yield "materialx-hex-image", "DwaBaseMaterial", "plane", {**neutral, "albedo": bind("paint")}, {}, (
        uv, tiled,
    ), (uv, hexmap), False, "MaterialX hex image versus ordinary MaterialX tiling"


def write_scene(path, staged, installed, kind, shape, material, nodes, use_displacement):
    scene = Scene(staged, installed)
    arrange(scene, shape)
    for node_kind, name, attributes in nodes:
        scene.node(node_kind, name, **attributes)
    scene.node(kind, "material", **material)
    displacement = ",displace" if use_displacement else ""
    scene.lines.append(f'Layer("layer") {{{{surface,"",material,lights{displacement}}}}}')
    path.write_text("\n".join(scene.lines) + "\n")
    return scene.installed_compatible


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE)
    parser.add_argument("--staged-schema", type=Path, default=STAGED)
    parser.add_argument("--installed-schema", type=Path, default=INSTALLED)
    parser.add_argument("--textures", type=Path, default=PRIOR_TEXTURES,
                        help="Directory containing the existing batch-02b c.tx and n.tx test patterns")
    args = parser.parse_args()
    output = args.out.resolve()
    assets = output / "assets"
    scenes = output / "scenes"
    assets.mkdir(parents=True, exist_ok=True)
    scenes.mkdir(exist_ok=True)
    textures = {}
    for stem in ("c", "n"):
        target = assets / f"{stem}.tx"
        source = args.textures / target.name
        if source.resolve() != target:
            copyfile(source, target)
        textures[stem] = json.dumps(str(target))

    slopes = assets / "slopes.tx"
    with TemporaryDirectory(dir=assets) as temp:
        signed_normal = str(Path(temp) / "signed.exr")
        subprocess.run(["oiiotool", str(assets / "n.tx"), "--mulc", "2", "--subc", "1",
                        "-d", "half", "-o", signed_normal], check=True)
        subprocess.run(["maketx", "--bumpslopes", "--bumpformat", "normal", signed_normal,
                        "-o", str(slopes)], check=True)
    textures["slopes"] = json.dumps(str(slopes))

    records = []
    table = []
    for name, kind, shape, base, changes, base_nodes, changed_nodes, disp, signal in fixtures(textures):
        baseline = scenes / f"{name}-default.rdla"
        changed = scenes / f"{name}-enabled.rdla"
        installed_default = write_scene(baseline, args.staged_schema, args.installed_schema,
                                        kind, shape, base, base_nodes,
                                        disp and bool(base_nodes))
        write_scene(changed, args.staged_schema, args.installed_schema, kind, shape,
                    {**base, **changes}, changed_nodes, disp)
        records.append(dict(case=name, default=str(baseline), changed=str(changed),
                            installed_default=installed_default, signal=signal))
        table.append((name, baseline.relative_to(output), changed.relative_to(output),
                      "yes" if installed_default else "no", signal))
    (output / "manifest.json").write_text(json.dumps(records, indent=2) + "\n")
    with (output / "manifest.tsv").open("w", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(("fixture", "baseline", "enabled", "installed_default", "signal"))
        writer.writerows(table)
    print(f"Wrote {len(records)} fixture pairs to {output}")


if __name__ == "__main__":
    main()
