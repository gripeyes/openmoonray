#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Generate 96×72 RDLA fixtures for paired vectorized and strict Metal renders.

Run with an output directory in scratch. Use the same scene for both modes.
VDB filter scenes reference density.vdb beside the scenes by default. Generate
that file with grid.cc or supply its path using --vdb.
"""

import argparse
import json
from pathlib import Path


DARK = (0, 0, 0)
EMISSION = (0.85, 0.31, 0.09)
CARD_VERTICES = (
    (-2.35, -1.72, -1.5), (2.35, -1.72, -1.5),
    (2.35, 1.72, -1.5), (-2.35, 1.72, -1.5),
)
BOX_FACES = (
    (3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4),
    (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7),
)


def vector(kind, values):
    return f"{kind}({', '.join(str(value) for value in values)})"


def array(values):
    return "{" + ", ".join(str(value) for value in values) + "}"


def mesh(name, vertices, faces, transform=None):
    text = f"""local {name} = RdlMeshGeometry("/{name}") {{
    ["vertex_list_0"] = {array(vector("Vec3", point) for point in vertices)},
    ["face_vertex_count"] = {array(len(face) for face in faces)},
    ["vertices_by_index"] = {array(index for face in faces for index in face)},
    ["is_subd"] = false,
"""
    if transform is not None:
        text += f'    ["node_xform"] = {transform},\n'
    return text + "}\n"


def medium_geometry(kind, center, size):
    transform = vector("translate", center)
    if kind == "box":
        return f"""local medium = BoxGeometry("/medium") {{
    ["size"] = {vector("Vec3", size)},
    ["node_xform"] = {transform},
}}
"""
    x, y, z = (axis / 2 for axis in size)
    vertices = (
        (-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z),
        (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z),
    )
    return mesh("medium", vertices, BOX_FACES, transform)


def settings(samples):
    return f"""SceneVariables {{
    ["image_width"] = 96,
    ["image_height"] = 72,
    ["pixel_samples"] = {samples},
    ["sampling_mode"] = 0,
    ["sample_clamping_value"] = 0,
    ["scene_scale"] = 1,
    ["bsdf_samples"] = 1,
    ["light_samples"] = 1,
    ["volume_illumination_samples"] = 4,
    ["max_volume_depth"] = 1,
    ["max_diffuse_depth"] = 1,
    ["lights_visible_in_camera"] = false,
}}
PerspectiveCamera("/camera") {{
    ["node_xform"] = translate(0, 0, 5),
    ["focal"] = 30,
}}
"""


def light_and_set(light, filter_reference):
    if light is None:
        return 'local lights = LightSet("/lights") {}\n'
    filter_attribute = ""
    if filter_reference:
        filter_attribute = f'    ["light_filters"] = {{{filter_reference}}},\n'
    return f"""local key = SphereLight("/key") {{
    ["node_xform"] = {vector("translate", light)},
    ["radius"] = 0.18,
    ["intensity"] = 18,
    ["normalized"] = true,
{filter_attribute}}}
local lights = LightSet("/lights") {{ key }}
"""


def scene(samples, *, receiver=None, medium=None, kind="box",
          light=None, filter_definition="", filter_reference="", volume_geometry=None, deep=False):
    text = settings(samples) + filter_definition + light_and_set(light, filter_reference)
    geometry, assignments = [], []
    if receiver:
        text += mesh("card", CARD_VERTICES, [(0, 1, 2, 3)])
        if receiver == "emissive":
            text += """local cardMaterial = DwaEmissiveMaterial("/cardMaterial") {
    ["emission"] = Rgb(1, 1, 1),
}
"""
        else:
            reflectance = DARK if receiver == "black" else (0.65, 0.65, 0.65)
            text += f"""local cardMaterial = DwaBaseMaterial("/cardMaterial") {{
    ["albedo"] = {vector("Rgb", reflectance)},
    ["specular"] = 0,
}}
"""
        geometry.append("card")
        assignments.append('{card, "", cardMaterial, lights}')
    if medium:
        extinction, albedo, emission, center, size = medium
        text += volume_geometry or medium_geometry(kind, center, size)
        text += f"""local volume = BaseVolume("/volume") {{
    ["attenuation_color"] = {vector("Rgb", extinction)},
    ["diffuse_color"] = {vector("Rgb", albedo)},
    ["emission_color"] = {vector("Rgb", emission)},
    ["anisotropy"] = 0,
}}
"""
        geometry.append("medium")
        assignments.append('{medium, "", lights, volume}')
    if deep:
        # A hard foreground occluder, the medium against a card, and a clear card
        # are visible in neighboring regions of the same deep image.
        text += mesh("occluder", [(-2, -1.5, 0.9), (-0.3, -1.5, 0.9),
                                  (-0.3, 1.5, 0.9), (-2, 1.5, 0.9)], [(0, 1, 2, 3)])
        text += 'local front = DwaEmissiveMaterial("/front"){["emission"] = Rgb(0.2,0.6,0.8)}\n'
        text += 'SceneVariables{["deep_format"] = 0}\n'
        text += ('RenderOutput("/deep"){["output_type"] = "deep", ["result"] = 0, '
                 '["file_name"] = "surface-volume-deep.exr", ["channel_format"] = 0}\n')
        geometry.append("occluder")
        assignments.append('{occluder, "", front, lights}')
    text += f'GeometrySet("/geometry") {array(geometry)}\n'
    text += f'Layer("/layer") {array(assignments)}\n'
    return text


def volume_scenes(samples, grid):
    centered = ((0, 0, 0), (1.3, 1.3, 1.2))
    shadowed = ((-1.05, 0.42, 0.1), (0.84, 0.78, 1.0))
    scatter = (0.65, 0.65, 0.65)
    left_key = (-2.25, 1.25, 2.2)
    right_key = (1.15, 0.85, 2.1)
    yield "volume-clear", scene(samples, receiver="emissive")
    yield "volume-shadow-clear", scene(samples, receiver="diffuse", light=left_key)
    cases = {
        # The central axial ray has a 1.2 m path through each centered box.
        "absorption": dict(receiver="emissive", medium=((0.23, 0.56, 1.05), DARK, DARK, *centered)),
        "emission": dict(medium=(DARK, DARK, EMISSION, *centered)),
        "emission-extinction": dict(medium=(scatter, DARK, EMISSION, *centered)),
        "scattering": dict(light=right_key, medium=(scatter, (1, 1, 1), DARK, *centered)),
        "mixed": dict(light=right_key, medium=(scatter, (1, 1, 1), EMISSION, *centered)),
        # The off-axis key puts the shadow to the right of the projected medium.
        "shadow": dict(receiver="diffuse", light=left_key,
                       medium=((1.25, 0.8, 0.35), DARK, DARK, *shadowed)),
        "shadow-mixed": dict(receiver="diffuse", light=left_key,
                             medium=((1.25, 0.8, 0.35), (0.65, 0.65, 0.65),
                                     EMISSION, *shadowed)),
    }
    yield "deep-surface-control", scene(samples, receiver="emissive", deep=True)
    yield "deep-surface-volume", scene(samples, receiver="emissive", deep=True, kind="mesh",
                                       medium=((0.23, 0.56, 1.05), DARK, EMISSION, *centered))
    for kind in ("box", "mesh"):
        for name, options in cases.items():
            yield f"volume-{kind}-{name}", scene(samples, kind=kind, **options)

    for name in ("absorption", "shadow", "scattering"):
        transform = "translate(0, 0, 0)"
        if name == "shadow":
            transform = "scale(0.48, 0.65, 1) * translate(-1.05, 0.42, 0.1)"
        for index, interpolation in enumerate(("point", "linear", "quadratic")):
            if name != "absorption" and interpolation != "linear":
                continue
            geometry = f"""local medium = VdbGeometry("/medium") {{
    ["model"] = {json.dumps(str(grid), ensure_ascii=False)},
    ["interpolation"] = {index},
    ["node_xform"] = {transform},
}}
"""
            options = cases[name].copy()
            if name == "scattering":
                options["receiver"] = "black"
            yield f"volume-vdb-{name}-{interpolation}", scene(
                samples, volume_geometry=geometry, **options)


def filter_scenes(samples, grid):
    light = (0, 0.9, 2.1)
    yield "vdb-filter-clear", scene(samples, receiver="diffuse", light=light)
    filter_ref = 'VdbLightFilter("/vdb")'
    options = {
        "point": ('"point"', "", False),
        "box": ('"box"', "", False),
        "quadratic": ('"quadratic"', "", False),
        "tiles": ('"quadratic"', "", False),
        "nested": ('"box"', "", True),
        "correlated": ('"box"', """
    ["blur_type"] = "gaussian",
    ["blur_value"] = 0.32,
    ["density_remap_inputs"] = {0, 0.2, 0.65, 1},
    ["density_remap_outputs"] = {0.01, 0.31, 0.92, 0.98},
    ["density_remap_interpolation_types"] = {5, 6, 4, 1},
""", False),
        "blur-ramp": ('"quadratic"', """
    ["blur_type"] = "circular",
    ["blur_value"] = 0.26,
    ["invert_density"] = true,
    ["density_remap_inputs"] = {0, 0.35, 1},
    ["density_remap_outputs"] = {0.09, 0.62, 0.91},
    ["density_remap_interpolation_types"] = {1, 1, 1},
    ["color_tint"] = Rgb(0.08, 0.2, 0.4),
""", False),
    }
    for name, (interpolation, attributes, nested) in options.items():
        definition = f"""{filter_ref} {{
    ["vdb_map"] = {json.dumps(str(grid), ensure_ascii=False)},
    ["density_grid_name"] = "density",
    ["node_xform"] = translate(0.17, -0.12, -1.5),
    ["vdb_interpolation_type"] = {interpolation},{attributes}
}}
"""
        if name == "tiles":
            definition = definition.replace('"density"', '"color"')
        reference = filter_ref
        if name == "correlated":
            reference = 'CombineLightFilter("/correlated")'
            definition += definition.replace('"/vdb"', '"/copy"')
            definition += f"""{reference} {{
    ["mode"] = "multiply",
    ["light_filters"] = {{{filter_ref}, VdbLightFilter("/copy")}},
}}
"""
        if nested:
            reference = 'CombineLightFilter("/outer")'
            definition += f"""IntensityLightFilter("/gain") {{
    ["intensity"] = 0.67,
}}
CombineLightFilter("/inner") {{
    ["mode"] = "multiply",
    ["light_filters"] = {{{filter_ref}, IntensityLightFilter("/gain")}},
}}
IntensityLightFilter("/floor") {{
    ["intensity"] = 0.19,
}}
{reference} {{
    ["mode"] = "max",
    ["light_filters"] = {{CombineLightFilter("/inner"), IntensityLightFilter("/floor")}},
}}
"""
        yield f"vdb-filter-{name}", scene(samples, receiver="diffuse", light=light,
                                          filter_definition=definition,
                                          filter_reference=reference)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--samples", type=int, default=64)
    parser.add_argument("--vdb", type=Path, help="override the path to the density grid")
    args = parser.parse_args()
    if args.samples < 1:
        parser.error("--samples must be positive")
    args.output.mkdir(parents=True, exist_ok=True)
    grid = (args.vdb or args.output / "density.vdb").resolve()
    for fixtures in (volume_scenes(args.samples, grid), filter_scenes(args.samples, grid)):
        for name, text in fixtures:
            (args.output / f"{name}.rdla").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
