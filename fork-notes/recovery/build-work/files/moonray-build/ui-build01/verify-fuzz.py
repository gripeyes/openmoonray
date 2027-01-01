import json
from pathlib import Path
import re
import shutil
import sys

import hou


ROOT = Path(sys.argv[1])
SCRATCH = Path(__file__).parent
MOONSHINE = ROOT / "moonray/moonshine"
OTLS = ROOT / "moonray/moonray_dcc_plugins/houdini/otls"
FUZZ = MOONSHINE / "lib/material/dwabase/json/fuzz.json"
CONTROL_STATES = {
    "use_ltc_sheen": {"sheen"},
    "fuzz_density": {"flakes", "threads"},
    "fuzz_thread_angle": {"threads"},
    "use_absorbing_fuzz_fibers": {"sheen"},
}
CONDITIONS = {
    attrib["name"]: attrib["disable when"]
    for attrib in json.loads(FUZZ.read_text())["attributes"].values()
    if attrib["name"] in CONTROL_STATES
}
DISABLE_WHEN = hou.parmCondType.DisableWhen


material_names = {
    schema.stem
    for schema in (MOONSHINE / "dso/material").rglob("*.json")
    if "lib/material/dwabase/json/fuzz.json" in schema.read_text()
}
assert len(material_names) == 7, material_names
for material in sorted(material_names):
    node = hou.node("/mat").createNode(f"Vop::DW_MOONRAY::{material}::1", exact_type_name=True)
    assert "/moonray-build/install/" in node.type().definition().libraryFilePath()

    structure = node.parm("fuzz_structure")
    toggle = node.parm("show_fuzz")
    assert toggle.eval() == 0 and structure.eval() == "sheen"
    assert structure.menuItems() == ("sheen", "flakes", "threads")
    for name, condition in CONDITIONS.items():
        assert node.parm(name).parmTemplate().conditionals()[DISABLE_WHEN] == condition
    legacy_values = {
        "use_ltc_sheen": 1,
        "fuzz_density": 1.75,
        "fuzz_thread_angle": 45,
        "use_absorbing_fuzz_fibers": 1,
    }
    for name, value in legacy_values.items():
        node.parm(name).set(value)
    for show in (False, True):
        toggle.set(show)
        for token in structure.menuItems():
            structure.set(token)
            node.updateParmStates()
            assert structure.isDisabled() is not show
            for name, enabled_modes in CONTROL_STATES.items():
                parm = node.parm(name)
                assert parm.isDisabled() is not (show and token in enabled_modes), (material, show, token, name)
                assert parm.eval() == legacy_values[name], (material, show, token, name)
    print(f"{material}: default/menu, 6 states, and 4 retained values passed", flush=True)
