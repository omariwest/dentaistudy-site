"""Build the FDI 11 height-response proof with Blender 5.3 in background mode.
Run with --python <this file>. Optional: -- <new output directory>.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import runpy
import sys

import bpy
from mathutils import Matrix

root = Path(__file__).resolve().parent
out = Path(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else root / "D3C_height_proof"
out.mkdir(parents=True, exist_ok=False)
record = json.loads((root / "BracketMotion_D3_FDI11_Founder_Approved_Manual_Reference.json").read_text())
control = "FDI 11 height offset"
axis = Matrix(record["bracket"]["matrix_tooth_relative"]).to_3x3().col[2].normalized()
excursion = 0.6


def open_scene(path):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)


def add_height_control():
    crown = bpy.data.objects[record["crown"]["object"]]
    bracket = bpy.data.objects[record["bracket"]["object"]]
    assert bracket.parent == crown and bracket.delta_location.length == 0
    crown[control] = 0.0
    crown.id_properties_ui(control).update(
        default=0.0, soft_min=-excursion, soft_max=excursion, precision=3,
        description="Signed distance along the approved incisal axis in FDI 11 space. Positive is incisal, negative is gingival, zero is approved. Reconstruction units.",
    )
    for i, component in enumerate(axis):
        driver = bracket.driver_add("delta_location", i).driver
        variable = driver.variables.new()
        variable.name = "h"
        variable.type = "SINGLE_PROP"
        variable.targets[0].id = crown
        variable.targets[0].data_path = f'["{control}"]'
        driver.expression = f"h * {component!r}"
    bpy.ops.object.select_all(action="DESELECT")
    crown.select_set(True)
    bpy.context.view_layer.objects.active = crown
    for area in bpy.context.screen.areas:
        if area.type == "PROPERTIES":
            area.spaces.active.context = "OBJECT"
    return crown


def set_height(crown, value):
    crown[control] = value
    crown.update_tag()
    bpy.context.view_layer.update()


def save(label):
    bpy.ops.wm.save_as_mainfile(filepath=str(out / f"FDI11_{label}.blend"))


open_scene(root / "BracketMotion_D3B_FDI11_Clean_Source_Replay.blend")
crown = add_height_control()
for label, value in (("incisal", excursion), ("gingival", -excursion)):
    set_height(crown, value)
    save(label)
set_height(crown, 0.0)
restored = bpy.data.objects[record["bracket"]["object"]].matrix_world.copy()

# Independently rebuild the approved baseline from the original GLB and D2 master.
with TemporaryDirectory() as temp:
    baseline = Path(temp) / "fresh_baseline.blend"
    previous_args = sys.argv
    try:
        sys.argv = [str(root / "BracketMotion_D3B_FDI11_Replay.py"), "--", str(baseline)]
        runpy.run_path(sys.argv[0], run_name="__main__")
    finally:
        sys.argv = previous_args
    open_scene(baseline)
    crown = add_height_control()
    set_height(crown, 0.0)
    assert all(tuple(a) == tuple(b) for a,b in zip(restored, bpy.data.objects[record["bracket"]["object"]].matrix_world))
    save("returned_default")
