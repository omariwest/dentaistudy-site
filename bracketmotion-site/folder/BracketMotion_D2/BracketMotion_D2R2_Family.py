"""Generate the D2R2 family from the frozen D2R1 master in Blender 5.3.
Run via --background --python BracketMotion_D2R2_Family.py [-- <new output directory>].
"""
from pathlib import Path
import json
import runpy
import sys

import bpy
import numpy as np
from mathutils import Matrix


ROOT = Path.home() / "Desktop" / "BracketMotion_D2"
BASELINE = ROOT / "D2R1_gingival_contour" / "BracketMotion_D2R1_Master.blend"
OUTPUT = Path(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else ROOT / "D2R2_incisal_contour"
helpers = runpy.run_path(str(ROOT / "BracketMotion_D2R1_Family.py"))
smoothstep = helpers["smoothstep"]
coordinates = helpers["coordinates"]
connectivity = helpers["connectivity"]
mesh_health = helpers["mesh_health"]


def flatten_incisal_bridge(mesh):
    # +Z points incisally on FDI 11. Fill a little of the dip just inside
    # the wing shoulders. The shared 13.2 crest datum keeps the wing tips fixed.
    crest = 13.2
    for vertex in mesh.vertices:
        x, y, z = vertex.co
        if abs(x) >= 7.7 or y <= 4.5 or z <= 11.3 or z >= crest:
            continue
        shoulder = smoothstep((7.7 - abs(x)) / 0.4)
        height = smoothstep((z - 11.3) / 0.8)
        face = smoothstep((y - 4.5) / 0.5)
        vertex.co.z += 0.55 * (crest - z) * shoulder * height * face
    mesh.update()


def incisal_profile(obj):
    return [float(obj.ray_cast((x, 7.0, 23.0), (0, 0, -1))[1].z)
            for x in (0, 2, 4, 5.5, 6.8, 6.95)]


def main():
    OUTPUT.mkdir(parents=True, exist_ok=False)
    bpy.ops.wm.open_mainfile(filepath=str(BASELINE), load_ui=False, use_scripts=False)
    text = bpy.data.texts.new("BracketMotion_D2R2_Family.py")
    text.write((ROOT / text.name).read_text(encoding="utf-8-sig"))
    report = {}
    for variant in ("Standard", "HookLeft", "HookRight"):
        obj = bpy.data.objects[f"BM_Twin_{variant}_D2R1"]
        mesh = obj.data
        before = coordinates(mesh)
        topology = connectivity(mesh)
        health = mesh_health(mesh)
        old_profile = incisal_profile(obj)
        flatten_incisal_bridge(mesh)
        bpy.context.view_layer.update()
        after = coordinates(mesh)
        profile = incisal_profile(obj)
        protected = (before[:, 2] <= 11.3) | (abs(before[:, 0]) >= 7.7) | (before[:, 1] <= 4.5)
        assert np.array_equal(before[protected], after[protected])
        assert np.array_equal(before[:, :2], after[:, :2])
        assert topology == connectivity(mesh) and health == mesh_health(mesh)
        assert 0 < profile[0] - profile[-1] < old_profile[0] - old_profile[-1]
        changed = np.any(after != before, axis=1)
        report[variant] = dict(**health, moved_vertices=int(changed.sum()),
                               max_z_change=float((after-before)[:, 2].max()),
                               profile_local_x=[0,2,4,5.5,6.8,6.95],profile_y=7.0,
                               incisal_z_before=old_profile, incisal_z_after=profile)
        obj.name = f"BM_Twin_{variant}_D2R2"
        obj["bracketmotion_asset_stage"] = "D2R2"
        display_transform = obj.matrix_world.copy()
        obj.matrix_world = Matrix.Identity(4)
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.context.view_layer.update()
        bpy.ops.export_scene.gltf(filepath=str(OUTPUT / f"BracketMotion_Twin_{variant}_D2R2.glb"),
                                  export_format="GLB", use_selection=True, export_apply=True)
        obj.matrix_world = display_transform
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT / "BracketMotion_D2R2_Master.blend"))
    (OUTPUT / "mesh_QA.json").write_text(json.dumps(report, indent=2)+"\n")


if __name__ == "__main__":
    main()

