"""Blender 5.3: blender -b --factory-startup --python-exit-code 1 --python build.py"""
import bpy, bmesh, json, math, hashlib
import numpy as np
from pathlib import Path
from mathutils import Vector, Matrix
from math import sin, cos, pi

# A Blender Text Editor run can expose a virtual __file__ inside a .blend.
# Use the canonical project tree for both background and interactive runs.
project = Path(r"D:\Business\BracketMotion\BracketMotion")
d2 = project / "BracketMotion_D2"
out = d2 / "D2R3A-R7_Canine"
script_path = out / "build.py"
proof = project / "BracketMotion_D3" / "D5B_FDI13"
placement_path = proof / "FDI13_Placement.json"
ref = json.loads(placement_path.read_text(encoding="utf-8-sig"))
comparison_path = d2 / "D2R3A-R5_Canine" / "Canine_Right.glb"
for required in (script_path, proof / ref["scene"], comparison_path):
    if not required.is_file():
        raise FileNotFoundError(required)
qa = dict(gate="D2R3A-R7 / pending founder visual approval",
          resolved_fdi13_placement=str(placement_path))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0

def activate(o):
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o

def load(f):
    bpy.ops.import_scene.gltf(filepath=str(f))
    return next(o for o in bpy.context.selected_objects if o.type == 'MESH')

def basal(x, z):
    return -1.82 - .0105*x*x - .0032*z*z + .018*z - .0018*x*z

# Import the accepted native mesh as the only starting geometry.
master = comparison_path.parent / 'Canine_Master.blend'
with bpy.data.libraries.load(str(master), link=False) as (available, selected):
    selected.objects = ['Canine patient Right D2R3A-R5']
right = selected.objects[0]
bpy.context.collection.objects.link(right)
right.matrix_world = Matrix.Identity(4)
bpy.context.view_layer.update()

def ray(o, p, d):
    ok, point, _, _ = o.ray_cast(p, d)
    assert ok, (p, d)
    return point

# Direct side-wall measurements on the approved mesh establish the new stem axis.
body_axis = (ray(right, (-30, 8, 8), (1, 0, 0)) - ray(right, (-30, 8, -8), (1, 0, 0))).normalized()
old_frame = Matrix.Rotation(math.atan(.061) - math.radians(5.5), 3, 'Y')
new_frame = Matrix.Rotation(math.atan2(body_axis.x, body_axis.z), 3, 'Y')
old_inverse = old_frame.transposed()
inv = new_frame.transposed()
anchor = old_frame @ Vector((8.65 + (math.tan(math.radians(5.5)) - .061)*9.85, 8.2, 9.85))

# Slender cylindrical post + wide low-profile mushroom dome cap.
stem_length = 7.9
stem_radius = 1.18
button_radius = 2.34
button_radius_y = 2.02
collar_start = 2.30
neck_flare_z = 6.72
cap_eq_z = 7.18

# Pivot the new shaft at the exposed collar to keep its centerline continuous.
shaft_origin = anchor + (old_frame.col[2] - new_frame.col[2]) * collar_start

def local(co):
    return old_inverse @ (co - anchor)

def axial(co):
    return inv @ (co - shaft_origin)

# Measure the R5 button equator and apical tip landmark before editing vertices.
# Parameterize the existing cap by shaft-frame latitude. The topological
# pole is the highest axial latitude; the R5 clinical tip is highest in +Z.
hook_verts_old = [(v.co.copy(),axial(v.co)) for v in right.data.vertices
                  if axial(v.co).z>6.5 and math.hypot(axial(v.co).x,axial(v.co).y)<2.05]
apex_co_old=max(hook_verts_old,key=lambda item:item[0].z)[0]
apex_axial=axial(apex_co_old)
z_apex_old=max(q.z for _,q in hook_verts_old)
_,equator=max(hook_verts_old,key=lambda item:math.hypot(item[1].x,item[1].y))
z_eq_old=equator.z
bm = bmesh.new()
bm.from_mesh(right.data)

def insert_ring(h):
    # Nudge slightly if h sits directly on an existing R5 ring.
    while any(
        abs(axial(v.co).z - h) < 1e-4
        for v in bm.verts
        if math.hypot(axial(v.co).x, axial(v.co).y) < 1.40
    ):
        h += 0.015
    faces = [
        f for f in bm.faces
        if all(math.hypot(axial(v.co).x, axial(v.co).y) < 1.40 for v in f.verts)
        and min(axial(v.co).z for v in f.verts) < h < max(axial(v.co).z for v in f.verts)
    ]
    assert len(faces) == 32, (h, len(faces))
    edges = {e for f in faces for e in f.edges}
    vs = {v for e in edges for v in e.verts}
    cut = bmesh.ops.bisect_plane(
        bm,
        geom=list(vs) + list(edges) + faces,
        dist=1e-6,
        plane_co=shaft_origin + new_frame.col[2] * h,
        plane_no=new_frame.col[2],
    )
    return [v for v in cut['geom_cut'] if isinstance(v, bmesh.types.BMVert)]

# Insert clean collar and neck-flare rings along the 32-sided R5 shaft.
for h_cut in (2.48, 2.65, 6.72, 6.86, 7.02, 7.20, 7.40):
    insert_ring(h_cut)

def wing_foot_z(c, s):
    p = shaft_origin + new_frame @ Vector((1.34 * c, 1.30 * s, 1.95))
    # Outside the rounded facial deck, sample its supported edge at this
    # azimuth. Only the sampling location moves; the authored collar stays put.
    for k in range(17):
        sample=p-new_frame @ Vector((0,.025*k*s,0))
        ok,surface,n,_=right.ray_cast(sample,-new_frame.col[2])
        if ok and n.dot(new_frame.col[2])>0: break
    else: raise ValueError(("no supporting wing deck",c,s))
    return max(1.86, axial(surface).z + 0.14)

for v in bm.verts:
    q_old = axial(v.co)
    # The original wing junction bounds the first free collar ring.
    original_height=local(v.co).z
    if original_height<collar_start-.001: continue
    if abs(original_height-collar_start)<.001: q_old.z=collar_start
    r_old = math.hypot(q_old.x, q_old.y)
    if q_old.z < collar_start - 0.001 or r_old >= 2.05:
        continue

    angle = math.atan2(q_old.y, q_old.x)
    c, s = math.cos(angle), math.sin(angle)

    if q_old.z <= 2.65:
        # Compact circular base fillet seated cleanly on the tie-wing deck.
        t_col = min(1.0, max(0.0, (q_old.z - collar_start) / (2.65 - collar_start)))
        smooth = t_col * t_col * (3.0 - 2.0 * t_col)
        rx = 1.34 + (stem_radius - 1.34) * smooth
        ry = 1.30 + (stem_radius - 1.30) * smooth
        foot = wing_foot_z(c, s)
        z_base = 1.96 + (foot - 1.96)
        z_new = z_base + (2.65 - z_base) * t_col
        v.co = shaft_origin + new_frame @ Vector((rx * c, ry * s, z_new))

    elif q_old.z <= neck_flare_z:
        # Straight, slender cylindrical stem aligned to new_frame.
        v.co = shaft_origin + new_frame @ Vector((stem_radius * c, stem_radius * s, q_old.z))

    elif q_old.z <= z_eq_old:
        # Crisp low-profile outward flare forming the mushroom-cap underside.
        u = (q_old.z - neck_flare_z) / (z_eq_old - neck_flare_z)
        rad_ease = 1.0 - (1.0 - u) ** 2.2
        rx = stem_radius + (button_radius - stem_radius) * rad_ease
        ry = stem_radius + (button_radius_y - stem_radius) * rad_ease
        z_new = neck_flare_z + (cap_eq_z - neck_flare_z) * (u ** 0.78)
        v.co = shaft_origin + new_frame @ Vector((rx * c, ry * s, z_new))

    else:
        # Smooth convex mushroom dome converging onto the preserved R5 apex landmark.
        if r_old < 0.03 and q_old.z >= z_apex_old - 0.02:
            v.co = apex_co_old.copy()
            continue
        w = min(1.0, max(0.0, (q_old.z - z_eq_old) / (z_apex_old - z_eq_old)))
        dome_angle = w * (math.pi * 0.5)
        rho = math.cos(dome_angle)
        dome_h = math.sin(dome_angle)
        q_dome = Vector((
            button_radius * rho * c,
            button_radius_y * rho * s,
            cap_eq_z + (apex_axial.z - cap_eq_z) * dome_h,
        ))
        # Blend the innermost crown smoothly to the exact R5 apex center.
        apex_blend = max(0.0, (w - 0.72) / 0.28) ** 2
        q_dome.x = q_dome.x * (1.0 - apex_blend) + apex_axial.x * apex_blend
        q_dome.y = q_dome.y * (1.0 - apex_blend) + apex_axial.y * apex_blend
        v.co = shaft_origin + new_frame @ q_dome

original_positions = {tuple(v.co) for v in right.data.vertices}
edited_positions = {tuple(v.co) for v in bm.verts}
changed_positions = original_positions.symmetric_difference(edited_positions)
for xyz in changed_positions:
    point = axial(Vector(xyz))
    assert 1.70 < point.z < 8.76 and math.hypot(point.x,point.y) < 2.35, xyz
bm.to_mesh(right.data)
bm.free()
right.data.update()
bpy.context.view_layer.update()

# Check the attachment and the rest of the casting for crossings after triangulation.
from mathutils.bvhtree import BVHTree
right.data.calc_loop_triangles()
tris = [tuple(tri.vertices) for tri in right.data.loop_triangles]
tree = BVHTree.FromPolygons([v.co for v in right.data.vertices], tris, all_triangles=True)
crossings = sum(a < b and not set(tris[a]).intersection(tris[b]) for a, b in tree.overlap(tree))
assert crossings == 0, crossings
qa['nonadjacent_triangle_crossings'] = crossings

right.name = 'Canine patient Right D2R3A-R7'
left = right.copy()
left.data = right.data.copy()
bpy.context.collection.objects.link(left)
left.data.transform(Matrix.Diagonal((-1, 1, 1, 1)))
left.data.flip_normals()
left.name = 'Canine patient Left D2R3A-R7'

def coords(o):
    a = np.empty(len(o.data.vertices)*3, np.float32)
    o.data.vertices.foreach_get('co', a)
    return a.reshape(-1, 3)

def hit(o, x, y, z, d):
    ok, p, _, _ = o.ray_cast((x, y, z), d)
    assert ok, (x, y, z, d)
    return p

qa['variants'] = {}
for hand, o in [('Right', right), ('Left', left)]:
    activate(o)
    bpy.context.view_layer.update()
    bm = bmesh.new()
    bm.from_mesh(o.data)
    non = sum(not e.is_manifold for e in bm.edges)
    winding = sum(not e.is_contiguous for e in bm.edges)
    loose = sum(not v.link_faces for v in bm.verts)
    seen = set()
    stack = [bm.verts[:][0]]
    while stack:
        v = stack.pop()
        if v in seen:
            continue
        seen.add(v)
        stack.extend(e.other_vert(v) for e in v.link_edges if e.other_vert(v) not in seen)
    assert len(seen) == len(bm.verts) and not (non or winding or loose)
    bm.free()
    o.data.calc_loop_triangles()
    areas = [t.area for t in o.data.loop_triangles]
    assert min(areas) > 0
    f = out / f'Canine_{hand}.glb'
    bpy.ops.export_scene.gltf(filepath=str(f), export_format='GLB', use_selection=True)
    copy = load(f)
    copy.data.calc_loop_triangles()
    assert copy.active_material and copy.active_material.name.startswith("BracketMotion_Satin_Steel")
    qa["steel"] = dict(
        metallic=copy.active_material.node_tree.nodes.get("Principled BSDF").inputs["Metallic"].default_value,
        roughness=copy.active_material.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value,
    )
    assert min(t.area for t in copy.data.loop_triangles) > 0
    assert len(areas) == len(copy.data.loop_triangles)
    assert set(map(tuple, coords(o))) == set(map(tuple, coords(copy)))
    assert np.allclose(np.array(copy.matrix_world), np.eye(4))

    from collections import Counter
    def body_triangles(obj):
        obj.data.calc_loop_triangles()
        vertices = [tuple(v.co) for v in obj.data.vertices]
        is_hook = []
        for x, y, z in vertices:
            is_hook.append((x if hand == "Right" else -x, y, z) in changed_positions)
        triangles = Counter()
        for tri in obj.data.loop_triangles:
            if any(is_hook[j] for j in tri.vertices):
                continue
            t = tuple(vertices[j] for j in tri.vertices)
            triangles[min(t, t[1:] + t[:1], t[2:] + t[:2])] += 1
        return triangles

    old = load(comparison_path.with_name(f'Canine_{hand}.glb'))
    old_body = body_triangles(old)
    new_body = body_triangles(copy)
    assert not (old_body - new_body), hand
    for triangle in new_body - old_body:
        for x, y, z in triangle:
            p = axial(Vector((x if hand == "Right" else -x, y, z)))
            assert (p.z > 7.6 and math.hypot(p.x, p.y) < 2.16) or (1 < p.z < 2.4 and math.hypot(p.x, p.y) < 1.2), (hand, tuple(p))
    qa.setdefault('unchanged_body_triangles', {})[hand] = sum(old_body.values())
    bpy.data.objects.remove(old, do_unlink=True)
    bpy.data.objects.remove(copy, do_unlink=True)
    qa['variants'][hand] = dict(
        triangles=len(areas),
        min_triangle_area=min(areas),
        nonmanifold_edges=non,
        winding_errors=winding,
        loose_vertices=loose,
        connected_shells=1,
        round_trip_positions_triangles_identity=True,
        sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
    )

assert np.array_equal(coords(left), coords(right) * [-1, 1, 1])

# Measure off the side wall away from the hook, at equal depth on opposite wings.
p0 = hit(right, -30, 8, -8, (1, 0, 0))
p1 = hit(right, -30, 8, 8, (1, 0, 0))
# Find the true slot midline between its two lips at both twin posts.
slot = []
for x in (-6, 6):
    z_mid = sum(hit(right, x, 8, 0, (0, 0, s)).z for s in (-1, 1)) / 2
    slot.append(hit(right, x, 30, z_mid, (0, -1, 0)))
wall = p1 - p0
slotdir = slot[1] - slot[0]
qa['tip'] = dict(
    wall_points=[list(p0), list(p1)],
    slot_floor_points=[list(p) for p in slot],
    wall_to_slot_degrees=math.degrees(wall.angle(slotdir)),
    departure_from_square_deg=90 - math.degrees(wall.angle(slotdir)),
)
assert 5 <= qa['tip']['departure_from_square_deg'] <= 6
qa['hook_local_dimensions'] = dict(
    stem_length=stem_length,
    stem_diameter=2 * stem_radius,
    button_diameter=2 * button_radius,
    button_facial_depth=2 * button_radius_y,
    flare_start_axial=neck_flare_z,
)

cap_points=[axial(v.co) for v in right.data.vertices if axial(v.co).z>neck_flare_z
            and math.hypot(axial(v.co).x, axial(v.co).y)<2.35]
qa['measured_cap_extents'] = dict(mesiodistal=max(p.x for p in cap_points)-min(p.x for p in cap_points),
                                facial=max(p.y for p in cap_points)-min(p.y for p in cap_points))
assert abs(qa['measured_cap_extents']['mesiodistal']-2*button_radius)<.001
assert abs(qa['measured_cap_extents']['facial']-2*button_radius_y)<.001
# Opposing ray hits give the centerline and diameter on the finished shaft.
centers = []
qa['measured_shaft_widths'] = {}
for height in (4.1, 5.75, 6.7):
    center = shaft_origin + new_frame @ Vector((0, 0, height))
    transverse = new_frame.col[0]
    a = ray(right, center + 3 * transverse, -transverse)
    b = ray(right, center - 3 * transverse, transverse)
    assert 2.30 < (a - b).length < 2.42, (height, (a - b).length)
    qa["measured_shaft_widths"][height] = (a - b).length
    centers.append((a + b) / 2)
measured = (centers[-1] - centers[0]).normalized()
qa['hook_angles_deg'] = dict(
    to_slot=math.degrees(measured.angle(slotdir)),
    to_body=math.degrees(measured.angle(wall)),
)
assert qa['hook_angles_deg']['to_body'] < .03
assert abs(qa['hook_angles_deg']['to_slot'] - 84.5) < .01
qa['pad_land_sag_local'] = {
    'at_x_plus_minus_9_z0': basal(0, 0) - basal(9, 0),
    'at_z_plus_minus_12_mean_x0': basal(0, 0) - (basal(0, 12) + basal(0, -12)) / 2,
}
qa['floor_to_pad_land_depth_at_x0'] = {str(z): 4.8 - basal(0, z) for z in [-10, 0, 10]}
qa['slot_clearance_local_at_y8'] = abs(hit(right, 5.8, 8, 0, (0, 0, 1)).z - hit(right, 5.8, 8, 0, (0, 0, -1)).z)

def aim(o, p):
    o.rotation_euler = (Vector(p) - o.location).to_track_quat('-Z', 'Y').to_euler()

def render(sc, path, w=760, h=760):
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 16
    sc.cycles.use_denoising = True
    sc.render.resolution_x = w
    sc.render.resolution_y = h
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.filepath = str(out / (path + '.png'))
    bpy.ops.render.render(write_still=True)

sc = bpy.context.scene
sc.world = bpy.data.worlds.new('Studio')
sc.world.use_nodes = True
sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.28, .32, .39, 1)
for pos, w, size in [((16, 40, 44), 52000, 38), ((-37, 31, 5), 30000, 28), ((18, -32, 37), 53000, 32), ((-30, -32, -13), 19000, 25)]:
    bpy.ops.object.light_add(type='AREA', location=pos)
    o = bpy.context.object
    o.data.energy = w
    o.data.size = size
    aim(o, (0, 0, 0))
bpy.ops.object.camera_add()
cam = bpy.context.object
sc.camera = cam
cam.data.type = 'ORTHO'
cam.data.clip_end = 300

def camera(vec, scale):
    cam.location = Vector((0, 2, 2)) + Vector(vec).normalized() * 88
    aim(cam, (0, 2, 2))
    cam.data.ortho_scale = scale

camera((.52, 1, .25), 76)
left.location.x = -16
right.location.x = 16
activate(right)
bpy.data.texts.load(str(script_path))
bpy.ops.wm.save_as_mainfile(filepath=str(out / 'Canine_Master.blend'))
left.hide_render = True
right.location.x = 0
for name, vec in [('Front', (0, 1, 0)), ('Oblique', (.54, 1, .27))]:
    camera(vec, 39)
    render(sc, name)
camera((.14,1,.12),15)
cam.location += Vector((7.5,7,14)) - Vector((0,2,2))
render(sc, 'Hook_close')
camera((1, .37, .13), 12)
cam.location += Vector((8.5, 8, 13)) - Vector((0, 2, 2))
render(sc, 'Junction_profile')
import tempfile
for rev in (5,6):
    old=load(d2/f"D2R3A-R{rev}_Canine"/"Canine_Right.glb")
    # Both panels use the same facial camera, specimen position and studio lights.
    camera((0, 1, 0), 18)
    cam.location += Vector((7.1, 7, 13.4)) - Vector((0, 2, 2))
    with tempfile.TemporaryDirectory() as tmp:
        panels = []
        for obj, other in [(old, right), (right, old)]:
            obj.hide_render = False
            other.hide_render = True
            path = Path(tmp) / str(len(panels))
            render(sc, str(path), 520, 520)
            im = bpy.data.images.load(str(path.with_suffix('.png')))
            data = np.empty(520*520*4, np.float32)
            im.pixels.foreach_get(data)
            panels.append(data.reshape(520, 520, 4))
            bpy.data.images.remove(im)
        combined = bpy.data.images.new(f"R{rev} left - R7 right", 1040, 520, alpha=True)
        combined.pixels.foreach_set(np.concatenate(panels, axis=1).ravel())
        combined.filepath_raw = str(out / f"Comparison_left_R{rev}_right_R7.png")
        combined.file_format = 'PNG'
        combined.save()
    
    bpy.data.objects.remove(old,do_unlink=True)

bpy.ops.wm.open_mainfile(filepath=str(comparison_path.parent / 'FDI13_Proof.blend'), load_ui=False, use_scripts=False)
sc = bpy.context.scene
o = bpy.data.objects['Canine Right D2R3A-R5']
new = load(out / 'Canine_Right.glb')
o.data = new.data
o.name = 'Canine Right D2R3A-R7'
bpy.data.objects.remove(new, do_unlink=True)
bpy.context.view_layer.update()
tooth = bpy.data.objects['upper-right-canine']
facial = Vector(ref['frame']['facial'])
inverse = tooth.matrix_world.inverted()

def gaps():
    vals = []
    missed = 0
    for x in np.arange(-12.0, 12.01, .3):
        for z in np.arange(-13.4, 13.41, .3):
            ok, p, _, _ = o.ray_cast((x, -30, z), (0, 1, 0))
            if not ok or p.y > basal(x, z) + .42:
                continue
            assert p.y >= basal(x, z) - .005, (x, z, p.y, basal(x, z))
            world = o.matrix_world @ p
            ok, e, _, _ = tooth.ray_cast(inverse @ (world + 10*facial), inverse.to_3x3() @ (-facial))
            if ok:
                vals.append((world - tooth.matrix_world @ e).dot(facial))
            else:
                missed += 1
    assert not missed
    return np.array(vals)

baseline = json.loads((comparison_path.parent / 'QA.json').read_text())
assert np.allclose(np.array(o.matrix_world), baseline['proof']['world_matrix'], atol=1e-7, rtol=0)
bpy.context.view_layer.update()
after = gaps()
assert len(after) == baseline['proof']['samples']
assert min(after) >= 0 and sum(abs(after) <= .1) >= baseline['proof']['within_abs_010']
shift = 0.0
before = after
slot = o.matrix_world @ Vector((0, 4.8, 0))
delta = slot - Vector(ref['slot_world'])
tip = coords(o)[np.argmax(coords(o)[:, 2])]
hook = o.matrix_world @ Vector(tip) - slot
proj = lambda d: {k: d.dot(Vector(ref['frame'][k])) for k in ('distal', 'facial', 'gingival')}
qa['proof'] = dict(
    case_sha256=ref['case_sha256'],
    units=ref['units'],
    method='Uniform 0.3 local XZ grid, first hit within bonding-surface relief envelope, signed pad minus enamel along D5B crown facial axis. R5 proof transform retained.',
    samples=len(after),
    preseat_min_median_max=np.percentile(before, [0, 50, 100]).tolist(),
    facial_translation=shift,
    min_p05_median_p95_max=np.percentile(after, [0, 5, 50, 95, 100]).tolist(),
    within_abs_010=int(sum(abs(after) <= .1)),
    penetrating=int(sum(after < 0)),
    wing_reference_to_D5B_long_axis_deg=math.degrees((o.matrix_world.to_3x3() @ wall).angle(Matrix(ref['matrix_world_rows']).to_3x3() @ Vector((0, 0, 1)))),
    slot_world=list(slot),
    target_offset=proj(delta),
    hook_minus_slot=proj(hook),
    world_matrix=[list(r) for r in o.matrix_world],
    slot_to_arch_deg=math.degrees((o.matrix_world.to_3x3() @ slotdir).angle(Vector(ref['frame']['distal']))),
)
assert max(abs(proj(delta)[k]) for k in ('distal', 'gingival')) < .00001
assert min(proj(hook)[k] for k in ('distal', 'gingival')) > 0
qa['R5_hook_local_dimensions'] = baseline['hook_local_dimensions']
qa['R5_hook_angles_deg'] = baseline['hook_angles_deg']
assert baseline['proof']['slot_world'] == qa['proof']['slot_world']
assert baseline['proof']['hook_minus_slot'] == qa['proof']['hook_minus_slot']
(out / 'QA.json').write_text(json.dumps(qa, indent=2))
sc.timeline_markers.clear()
sc.camera = bpy.data.objects['01 Facial']
bpy.ops.wm.save_as_mainfile(filepath=str(out / 'FDI13_Proof.blend'))
for i, view in enumerate(ref['views']):
    if i == 2:
        continue
    sc.camera = bpy.data.objects[view['camera']]
    render(sc, 'FDI13_' + ['Facial', 'Oblique', 'Occlusal', 'Profile'][i], 760, 640)




