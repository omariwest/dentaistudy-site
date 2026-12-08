"""Replay the approved case-1 FDI 11 calibration in a fresh Blender process.

Run with blender --background --factory-startup --python-exit-code 1 --python <this file>.
An optional output .blend path may follow --. Existing files are never replaced.
"""
import hashlib
import json
import sys
from array import array
from pathlib import Path

import bpy
from mathutils import Matrix


root = Path(__file__).resolve().parent
case = root / "NEW-photo-fit-case1.glb"
master = root.parent / "BracketMotion_D2" / "BracketMotion_D2_Master.blend"
reference = root / "BracketMotion_D3_FDI11_Founder_Approved_Manual_Reference.blend"
record = json.loads(reference.with_suffix(".json").read_text(encoding="utf-8"))
target = root / "BracketMotion_D3B_FDI11_Clean_Source_Replay.blend"
if "--" in sys.argv:
    target = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
if target.exists() or target.suffix.lower() != ".blend":
    raise ValueError(f"Expected an unused .blend output path, got {target}")


def verify_vertices(obj, expected):
    coordinates = array("f", [0]) * (3 * len(obj.data.vertices))
    obj.data.vertices.foreach_get("co", coordinates)
    if hashlib.sha256(coordinates.tobytes()).hexdigest() != expected:
        raise ValueError(f"Unexpected mesh on {obj.name}")


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=str(case))
crown = scene.objects[record["crown"]["object"]]
verify_vertices(crown, record["crown"]["mesh_vertex_coordinates_f32le_sha256"])
keep = {crown, crown.parent}
for obj in list(scene.objects):
    if obj not in keep:
        bpy.data.objects.remove(obj, do_unlink=True)

calibration = record["bracket"]
with bpy.data.libraries.load(str(master), link=False) as (_, selected):
    selected.objects = [calibration["asset"]]
bracket = selected.objects[0]
scene.collection.objects.link(bracket)
verify_vertices(bracket, calibration["mesh_vertex_coordinates_f32le_sha256"])
bracket.name = calibration["object"]

# With identity parent inverse, Blender evaluates world = crown_world @ matrix_basis.
bracket.parent = crown
bracket.matrix_parent_inverse = Matrix.Identity(4)
bracket.matrix_basis = Matrix(calibration["matrix_tooth_relative"])

# Only unparented review lights, enamel material and world come from the gold scene.
with bpy.data.libraries.load(str(reference), link=False) as (_, review_assets):
    review_assets.objects = ["BM_D3_Key", "BM_D3_Fill", "BM_D3_Rim"]
    review_assets.materials = ["BM_D3_Enamel"]
    review_assets.worlds = ["World"]
for light in review_assets.objects:
    if light.type != "LIGHT" or light.parent:
        raise ValueError("Unexpected review light")
    scene.collection.objects.link(light)
crown.data.materials.clear()
crown.data.materials.append(review_assets.materials[0])
scene.world = review_assets.worlds[0]

review = record["review"]
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = review["resolution_xy"]
scene.render.resolution_percentage = review["resolution_percentage"]
scene.render.pixel_aspect_x, scene.render.pixel_aspect_y = review["pixel_aspect_xy"]
for name, spec in review["cameras"].items():
    lens = bpy.data.cameras.new(name)
    lens.type = spec["projection"]
    lens.ortho_scale = spec["ortho_scale"]
    lens.shift_x, lens.shift_y = spec["shift"]
    lens.clip_start, lens.clip_end = spec["clip"]
    camera = bpy.data.objects.new(spec["object"], lens)
    scene.collection.objects.link(camera)
    camera.parent = crown
    camera.matrix_basis = Matrix(spec["matrix_tooth_relative"])
scene.camera = scene.objects[review["active_camera"]]
for obj in bpy.context.selected_objects:
    obj.select_set(False)
bpy.context.view_layer.objects.active = bracket
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        area.spaces.active.region_3d.view_perspective = "CAMERA"
        area.spaces.active.overlay.show_overlays = False
bpy.context.view_layer.update()
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(target))
