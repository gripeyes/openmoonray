#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Make uninterrupted, short checkpoint, and resume controls in a scratch directory."""
import argparse
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    args.directory.mkdir(parents=True, exist_ok=True)
    source = (Path(__file__).parent / "scenes/crypto-presence-fragments.rdla").read_text()
    geometry = source[source.index("PerspectiveCamera("):source.index('RenderOutput("/fragments")')]
    for mode in ("control", "checkpoint", "resume"):
        enabled = "false" if mode == "control" else "true"
        resume = "true" if mode == "resume" else "false"
        cap = 4 if mode == "checkpoint" else 0
        variables = f'''SceneVariables {{
    ["image_width"] = 96, ["image_height"] = 64, ["pixel_samples"] = 8,
    ["sampling_mode"] = 0, ["checkpoint_active"] = {enabled},
    ["resumable_output"] = true, ["resume_render"] = {resume},
    ["checkpoint_mode"] = 1, ["checkpoint_quality_steps"] = 1,
    ["checkpoint_sample_cap"] = {cap}, ["checkpoint_bg_write"] = false
}}
'''
        outputs = f'''local function output(name, result)
    RenderOutput("/" .. name){{
        ["result"] = result, ["channel_format"] = 0, ["channel_name"] = name,
        ["file_name"] = "{mode}-final.exr", ["checkpoint_file_name"] = "{mode}-progress.exr",
        ["resume_file_name"] = "checkpoint-progress.exr"
    }}
end
output("beauty", 0)
output("alpha", 1)
output("weight", 11)
output("beautyAux", 12)
output("alphaAux", 14)
'''
        (args.directory / f"checkpoint-{mode}.rdla").write_text(variables + geometry + outputs)


if __name__ == "__main__":
    main()
