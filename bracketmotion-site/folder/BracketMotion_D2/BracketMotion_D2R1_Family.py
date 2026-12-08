"""Bake the same restrained gingival corner relief into the three frozen D2 meshes.
Run in Blender background mode. Optional: -- <unused revision directory>.
"""
from pathlib import Path
import json
import math
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix


ROOT = Path.home() / "Desktop" / "BracketMotion_D2"
SOURCE = ROOT / "BracketMotion_D2_Master.blend"
OUTPUT = Path(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else ROOT / "D2R1_gingival_contour"
VARIANTS = ("Standard", "HookLeft", "HookRight")


def smoothstep(value):
    t = max(0.0, min(1.0, value))
    return t * t * (3.0 - 2.0 * t)


def soften_gingival_corners(mesh):
    # Fixed D2 local coordinates. At the approved FDI 11 pose -Z is gingival.
    # The base ends below Y=1.7. The slot lips are around |Z|=2.8.
    for vertex in mesh.vertices:
        x, y, z = vertex.co
        if z >= -10.8 or y <= 4.8 or abs(x) <= 7.0:
            continue
        across = max(0.0, min(1.0, (abs(x) - 7.0) / 5.2))
        edge = smoothstep((-z - 10.8) / 2.3)
        facial = smoothstep((y - 4.8) / 0.8)
        vertex.co.z += 0.95 * across ** 2 * edge * facial
    mesh.update()


def coordinates(mesh):
    p = np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get("co", p)
    return p.reshape(-1, 3)


def indices(seq, field, count=1):
    a = np.empty(len(seq) * count, np.int32)
    seq.foreach_get(field, a)
    return a.tobytes()


def connectivity(mesh):
    return (indices(mesh.edges, "vertices", 2), indices(mesh.loops, "vertex_index"),
            indices(mesh.polygons, "loop_total"))


def mesh_health(mesh):
    mesh.calc_loop_triangles()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    result = dict(vertices=len(mesh.vertices), triangles=len(mesh.loop_triangles),
                  nonmanifold=sum(not e.is_manifold for e in bm.edges),
                  loose_vertices=sum(not v.link_edges for v in bm.verts),
                  inconsistent_winding=sum(e.is_manifold and not e.is_contiguous for e in bm.edges))
    bm.free()
    return result


def build():
    out = OUTPUT.resolve()
    out.mkdir(parents=True, exist_ok=False)
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE), load_ui=False, use_scripts=False)
    # Expose the revision builder in this copy of the master.
    for block in list(bpy.data.texts):
        bpy.data.texts.remove(block)
    revision_text = bpy.data.texts.new("BracketMotion_D2R1_Family.py")
    revision_text.write(Path(__file__).read_text(encoding="utf-8-sig"))
    report = {}
    for variant in VARIANTS:
        obj = bpy.data.objects[f"BM_Twin_{variant}_D2"]
        mesh = obj.data
        before = coordinates(mesh)
        topology = connectivity(mesh)
        health = mesh_health(mesh)
        soften_gingival_corners(mesh)
        after = coordinates(mesh)
        changed = np.any(after != before, axis=1)
        assert np.all(after[:, :2] == before[:, :2])
        protected = (before[:, 2] >= -10.8) | (before[:, 1] <= 4.8) | (abs(before[:, 0]) <= 7)
        assert np.array_equal(before[protected], after[protected])
        assert np.any(changed) and connectivity(mesh) == topology and mesh_health(mesh) == health
        assert health["nonmanifold"] == health["loose_vertices"] == 0
        obj.name += "R1"
        obj["bracketmotion_asset_stage"] = "D2R1"
        original_matrix = obj.matrix_world.copy()
        obj.matrix_world = Matrix.Identity(4)
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.context.view_layer.update()
        bpy.ops.export_scene.gltf(filepath=str(out / f"BracketMotion_Twin_{variant}_D2R1.glb"),
                                  export_format="GLB", use_selection=True, export_apply=True)
        obj.matrix_world = original_matrix
        report[variant] = dict(**health, moved_vertices=int(sum(changed)),
                               max_z_relief=float((after-before)[:,2].max()),
                               changed_before_min=before[changed].min(0).tolist(),
                               changed_before_max=before[changed].max(0).tolist())
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "BracketMotion_D2R1_Master.blend"))
    (out / "mesh_QA.json").write_text(json.dumps(report,indent=2)+"\n")


if __name__ == "__main__":
    build()

