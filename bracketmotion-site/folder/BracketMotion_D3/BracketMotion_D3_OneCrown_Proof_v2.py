"""
BracketMotion D3 — one-crown placement proof
Blender 5.3+

Goal
----
Use the frozen D2 standard twin bracket and the verified public-case-1
five-photo reconstruction to prove scale, facial-surface seating and local
orientation on exactly one crown: FDI 11.

This is a visual appliance-placement proof only. The reconstructed crown uses
unverified research units; bracket scale is crown-relative, not a claim of mm,
manufacturer prescription, bonding accuracy or treatment mechanics.
"""

import bpy
import json
import math
from pathlib import Path
from mathutils import Vector, Matrix

# ---------------------------------------------------------------------------
# PATHS
# ---------------------------------------------------------------------------

DESKTOP = Path.home() / "Desktop"
D2_BLEND = DESKTOP / "BracketMotion_D2" / "BracketMotion_D2_Master.blend"
D3_ROOT = DESKTOP / "BracketMotion_D3"
CASE_GLB = D3_ROOT / "NEW-photo-fit-case1.glb"

D3_ROOT.mkdir(parents=True, exist_ok=True)

TARGET_NAME = "upper-right-central-incisor"
RIGHT_LATERAL = "upper-right-lateral-incisor"
LEFT_CENTRAL = "upper-left-central-incisor"

# Visual scale rule: standard bracket base width = 42% of FDI 11 crown width.
# This is deliberately mesh-relative because the reconstruction units are
# unverified. It is not a clinical bracket-size prescription.
BRACKET_TO_CROWN_WIDTH = 0.42

# A tiny crown-relative sink avoids a visibly floating base on noisy/curved
# photo-reconstructed enamel without pretending this is bonding accuracy.
CONTACT_SINK_RATIO = 0.010


# ---------------------------------------------------------------------------
# BASICS
# ---------------------------------------------------------------------------

def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
        for block in list(datablocks):
            if block.users == 0:
                datablocks.remove(block)


def world_vertices(obj):
    mw = obj.matrix_world
    return [mw @ v.co for v in obj.data.vertices]


def world_center(obj):
    vs = world_vertices(obj)
    c = Vector((0.0, 0.0, 0.0))
    for v in vs:
        c += v
    return c / max(1, len(vs))


def find_mesh(name):
    exact = [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.name == name]
    if exact:
        return exact[0]
    pref = [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.name.startswith(name)]
    if len(pref) == 1:
        return pref[0]
    raise RuntimeError(f"Could not uniquely find mesh '{name}'. Found {[o.name for o in pref]}")


def robust_span(values, low=0.03, high=0.97):
    vals = sorted(values)
    if len(vals) < 4:
        return max(vals) - min(vals)
    i0 = max(0, min(len(vals)-1, int((len(vals)-1) * low)))
    i1 = max(0, min(len(vals)-1, int((len(vals)-1) * high)))
    return vals[i1] - vals[i0]


def look_at(obj, target, up_hint=Vector((0, 0, 1))):
    direction = target - obj.location
    if direction.length < 1e-8:
        return
    obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()


# ---------------------------------------------------------------------------
# LOAD CASE + D2 STANDARD BRACKET
# ---------------------------------------------------------------------------

def import_case():
    if not CASE_GLB.is_file():
        raise FileNotFoundError(
            f"Missing {CASE_GLB}\n"
            "Put the recovered NEW-photo-fit-case1.glb inside Desktop/BracketMotion_D3 and run again."
        )
    bpy.ops.import_scene.gltf(filepath=str(CASE_GLB))


def append_d2_standard():
    if not D2_BLEND.is_file():
        raise FileNotFoundError(
            f"Missing {D2_BLEND}\n"
            "Keep your passed D2 folder on the Desktop."
        )

    before = set(bpy.data.objects)
    with bpy.data.libraries.load(str(D2_BLEND), link=False) as (data_from, data_to):
        candidates = [n for n in data_from.objects if n and n.startswith("BM_Twin_Standard_D2")]
        if not candidates:
            raise RuntimeError("D2 blend does not contain BM_Twin_Standard_D2")
        data_to.objects = [candidates[0]]

    added = [o for o in bpy.data.objects if o not in before and o.name.startswith("BM_Twin_Standard_D2")]
    if not added:
        # Library-loaded object may exist in bpy.data but not scene collection.
        added = [o for o in bpy.data.objects if o.name.startswith("BM_Twin_Standard_D2")]
    bracket = added[-1]
    if bracket.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(bracket)

    bracket.parent = None
    bracket.location = (0, 0, 0)
    bracket.rotation_euler = (0, 0, 0)
    bracket.scale = (1, 1, 1)
    bracket.name = "BM_D3_FDI11_StandardBracket"
    return bracket


# ---------------------------------------------------------------------------
# FACIAL FRAME FROM THE REAL CASE-1 ARCH / CROWN
# ---------------------------------------------------------------------------

def _principal_axis_2d(points, axis_a, axis_b):
    """Principal direction of projected crown points in the facial tangent plane."""
    coords = [(p.dot(axis_a), p.dot(axis_b)) for p in points]
    ma = sum(a for a, b in coords) / len(coords)
    mb = sum(b for a, b in coords) / len(coords)

    c00 = sum((a-ma)*(a-ma) for a, b in coords) / len(coords)
    c01 = sum((a-ma)*(b-mb) for a, b in coords) / len(coords)
    c11 = sum((b-mb)*(b-mb) for a, b in coords) / len(coords)

    # Power iteration for the dominant eigenvector of the 2x2 covariance matrix.
    x, y = 1.0, 0.0
    for _ in range(24):
        nx = c00*x + c01*y
        ny = c01*x + c11*y
        mag = math.hypot(nx, ny)
        if mag < 1e-12:
            break
        x, y = nx/mag, ny/mag

    return (axis_a * x + axis_b * y).normalized()


def compute_frame():
    tooth11 = find_mesh(TARGET_NAME)
    tooth12 = find_mesh(RIGHT_LATERAL)
    tooth21 = find_mesh(LEFT_CENTRAL)

    upper = [
        o for o in bpy.context.scene.objects
        if o.type == 'MESH' and o.name.startswith("upper-")
    ]
    if len(upper) < 10:
        raise RuntimeError(f"Expected the reconstructed upper arch; found only {len(upper)} upper meshes.")

    c11 = world_center(tooth11)
    c12 = world_center(tooth12)
    c21 = world_center(tooth21)

    arch_center = Vector((0, 0, 0))
    for o in upper:
        arch_center += world_center(o)
    arch_center /= len(upper)

    # Facial direction comes from arch context.
    outward = c11 - arch_center
    if outward.length < 1e-8:
        raise RuntimeError("Could not derive outward facial direction from upper arch.")
    outward.normalize()

    # Mesiodistal reference from neighboring crowns.
    md_ref = c21 - c12
    md_ref -= outward * md_ref.dot(outward)
    if md_ref.length < 1e-8:
        raise RuntimeError("Could not derive FDI 11 mesiodistal reference.")
    md_ref.normalize()

    # Old arch-derived vertical is retained only to choose the correct sign.
    vertical_ref = md_ref.cross(outward).normalized()

    # True local crown frame: derive the dominant crown axis from FDI 11 itself,
    # projected into the facial tangent plane.
    crown_points = world_vertices(tooth11)
    long_axis = _principal_axis_2d(crown_points, md_ref, vertical_ref)

    # The crown's long axis should be the direction with larger projected span.
    md_span = robust_span([p.dot(md_ref) for p in crown_points])
    la_span = robust_span([p.dot(long_axis) for p in crown_points])
    if la_span < md_span:
        # Swap to the orthogonal tangent direction if PCA converged on crown width.
        long_axis = outward.cross(md_ref).normalized()

    # Keep occlusogingival sign consistent with the arch reference.
    if long_axis.dot(vertical_ref) < 0:
        long_axis.negate()

    # Rebuild a clean orthonormal frame around the crown long axis.
    tangent = outward.cross(long_axis)
    if tangent.length < 1e-8:
        raise RuntimeError("Could not derive FDI 11 mesiodistal axis from crown long axis.")
    tangent.normalize()
    if tangent.dot(md_ref) < 0:
        tangent.negate()

    outward = long_axis.cross(tangent).normalized()
    if outward.dot(c11 - arch_center) < 0:
        outward.negate()
        tangent.negate()

    return tooth11, tangent, outward, long_axis


def facial_surface_anchor(tooth, tangent, outward, long_axis):
    """Find Andrews-style FA point: midpoint of the facial axis of the clinical crown."""
    mesh = tooth.data
    mw = tooth.matrix_world
    normal_matrix = mw.to_3x3().inverted().transposed()

    face_data = []
    for poly in mesh.polygons:
        wn = (normal_matrix @ poly.normal).normalized()
        facing = wn.dot(outward)
        if facing <= 0.30:
            continue
        wc = mw @ poly.center
        face_data.append((wc, wn, facing))

    if len(face_data) < 20:
        raise RuntimeError(f"Too few facial triangles isolated on FDI 11: {len(face_data)}")

    all_world = world_vertices(tooth)
    crown_width = robust_span([v.dot(tangent) for v in all_world])
    crown_height = robust_span([v.dot(long_axis) for v in all_world])
    if crown_width <= 0 or crown_height <= 0:
        raise RuntimeError("FDI 11 crown span is degenerate.")

    # Andrews-style facial axis point:
    # mesiodistal center + midpoint between robust incisal/gingival crown limits.
    tvals = sorted(p[0].dot(tangent) for p in face_data)
    lvals = sorted(p[0].dot(long_axis) for p in face_data)
    target_t = tvals[len(tvals)//2]

    lo_i = max(0, int(0.03 * (len(lvals)-1)))
    hi_i = min(len(lvals)-1, int(0.97 * (len(lvals)-1)))
    target_l = 0.5 * (lvals[lo_i] + lvals[hi_i])

    # Choose the facial triangle closest to the FACC midpoint, favoring a
    # strongly facial normal. This makes the bracket center follow the crown,
    # not a generic world/arch vertical.
    def score_face(item):
        p, n, facing = item
        dt = (p.dot(tangent) - target_t) / crown_width
        dl = (p.dot(long_axis) - target_l) / crown_height
        return dt*dt + dl*dl + 0.08 * (1.0 - facing)

    seed = min(face_data, key=score_face)[0]

    # Fit a small local facial patch around the FA point.
    radius = 0.16 * max(crown_width, crown_height)
    nearby = []
    for p, n, facing in face_data:
        delta = p - seed
        planar = delta - outward * delta.dot(outward)
        if planar.length <= radius:
            nearby.append((p, n, facing))

    if not nearby:
        nearby = [min(face_data, key=score_face)]

    anchor = Vector((0, 0, 0))
    normal = Vector((0, 0, 0))
    wsum = 0.0
    for p, n, facing in nearby:
        w = max(0.05, facing) ** 2
        anchor += p * w
        normal += n * w
        wsum += w
    anchor /= wsum
    normal.normalize()

    if normal.dot(outward) < 0:
        normal.negate()

    # Project the true crown long axis onto this local facial tangent plane.
    local_long = long_axis - normal * long_axis.dot(normal)
    if local_long.length < 1e-8:
        local_long = long_axis.copy()
    local_long.normalize()

    local_tangent = normal.cross(local_long)
    if local_tangent.length < 1e-8:
        local_tangent = tangent.copy()
    local_tangent.normalize()

    # Preserve the same mesiodistal direction as the arch reference.
    if local_tangent.dot(tangent) < 0:
        local_tangent.negate()

    local_long = local_tangent.cross(normal).normalized()
    if local_long.dot(long_axis) < 0:
        local_long.negate()
        local_tangent.negate()

    normal = local_long.cross(local_tangent).normalized()

    return anchor, normal, local_tangent, local_long, crown_width, crown_height



# ---------------------------------------------------------------------------
# BRACKET SCALE + SEATING
# ---------------------------------------------------------------------------

def bracket_local_bounds(bracket):
    xs, ys, zs = [], [], []
    for v in bracket.data.vertices:
        xs.append(v.co.x)
        ys.append(v.co.y)
        zs.append(v.co.z)
    return (min(xs), max(xs)), (min(ys), max(ys)), (min(zs), max(zs))


def representative_bonding_y(bracket, xb, zb):
    # Use the central bonding region rather than the deepest curved-pad edge.
    # The latter would make the center of the bracket visibly float.
    half_w = (xb[1] - xb[0]) * 0.5
    half_h = (zb[1] - zb[0]) * 0.5
    candidates = [
        v.co.y for v in bracket.data.vertices
        if abs(v.co.x) <= 0.28 * half_w and abs(v.co.z) <= 0.28 * half_h
    ]
    if not candidates:
        raise RuntimeError("Could not isolate central D2 bonding surface.")
    return min(candidates)


def place_bracket(bracket, tooth, anchor, normal, tangent, vertical, crown_width):
    xb, yb, zb = bracket_local_bounds(bracket)
    bracket_width = xb[1] - xb[0]
    if bracket_width <= 0:
        raise RuntimeError("D2 bracket width is degenerate.")

    scale = (BRACKET_TO_CROWN_WIDTH * crown_width) / bracket_width

    # Columns are local X (mesiodistal), local Y (facial/outward), local Z (vertical).
    rot3 = Matrix((
        (tangent.x, normal.x, vertical.x),
        (tangent.y, normal.y, vertical.y),
        (tangent.z, normal.z, vertical.z),
    ))

    # Representative bonding plane uses the central crosshatched base surface,
    # not the deepest curved pad edge.
    bonding_y = representative_bonding_y(bracket, xb, zb)
    sink = CONTACT_SINK_RATIO * crown_width

    # If local back surface is y=bonding_y, put it on the crown facial anchor,
    # with a tiny visual sink toward enamel.
    origin = anchor - normal * (bonding_y * scale) - normal * sink

    world = Matrix.Translation(origin) @ rot3.to_4x4() @ Matrix.Scale(scale, 4)
    bracket.matrix_world = world

    # Parent after the world transform is established so later tooth correction
    # can carry the bracket with the crown.
    world_copy = bracket.matrix_world.copy()
    bracket.parent = tooth
    bracket.matrix_world = world_copy

    return scale, sink


# ---------------------------------------------------------------------------
# REVIEW MATERIAL + RENDERS
# ---------------------------------------------------------------------------

def enamel_material():
    mat = bpy.data.materials.get("BM_D3_Enamel")
    if mat:
        return mat
    mat = bpy.data.materials.new("BM_D3_Enamel")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.90, 0.86, 0.76, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.24
    return mat


def prepare_review(tooth, bracket, anchor, normal, tangent, vertical, crown_width):
    # Keep only FDI 11 + bracket visible for the D3 proof renders.
    for o in bpy.context.scene.objects:
        if o.type == 'MESH' and o not in (tooth, bracket):
            o.hide_render = True
            o.hide_viewport = True

    tooth.data.materials.clear()
    tooth.data.materials.append(enamel_material())

    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = 900
    scene.render.resolution_y = 700
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.film_transparent = False
    scene.world.color = (0.035, 0.035, 0.035)

    # Neutral studio lights placed relative to the actual crown frame.
    d = max(crown_width * 2.2, 1.0)
    light_specs = (
        ("Key", anchor + normal*d + tangent*(0.55*d) + vertical*(0.55*d), 850, d*0.55),
        ("Fill", anchor + normal*(0.8*d) - tangent*(0.65*d), 500, d*0.50),
        ("Rim", anchor - normal*(0.35*d) + vertical*(0.75*d), 650, d*0.40),
    )
    for name, loc, energy, size in light_specs:
        bpy.ops.object.light_add(type='AREA', location=loc)
        light = bpy.context.object
        light.name = "BM_D3_" + name
        light.data.energy = energy
        light.data.shape = 'DISK'
        light.data.size = size
        look_at(light, anchor)


def add_camera(name, location, target):
    bpy.ops.object.camera_add(location=location)
    cam = bpy.context.object
    cam.name = name
    cam.data.lens = 65
    look_at(cam, target)
    return cam


def render_views(anchor, normal, tangent, vertical, crown_width):
    scene = bpy.context.scene
    d = max(crown_width * 3.0, 1.0)
    views = {
        "front": anchor + normal * d + vertical * (0.05*d),
        "oblique": anchor + normal * (0.82*d) + tangent * (0.55*d) + vertical * (0.08*d),
        "profile": anchor + tangent * d + normal * (0.22*d),
        "occlusal": anchor + vertical * d + normal * (0.30*d),
    }

    outputs = {}
    for name, pos in views.items():
        cam = add_camera("BM_D3_Camera_" + name, pos, anchor)
        scene.camera = cam
        path = D3_ROOT / f"D3_FDI11_{name}.png"
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        outputs[name] = str(path)
    return outputs


def save_metadata(anchor, normal, tangent, vertical, crown_width, crown_height, scale, sink):
    data = {
        "task": "BracketMotion D3 one-crown placement proof",
        "research_only": True,
        "public_case": 1,
        "fdi": 11,
        "crown_node": TARGET_NAME,
        "asset": "BM_Twin_Standard_D2",
        "units": "reconstruction units unverified",
        "scale_rule": {
            "type": "crown_relative",
            "bracket_base_width_fraction_of_fdi11_width": BRACKET_TO_CROWN_WIDTH,
            "computed_scale": scale,
        },
        "contact_rule": {
            "surface": "facial-axis-point local patch",
            "normal_source": "local area-weighted facial mesh normals at FACC midpoint",
            "visual_sink_fraction_of_crown_width": CONTACT_SINK_RATIO,
            "computed_sink": sink,
        },
        "crown_width_raw": crown_width,
        "crown_height_raw": crown_height,
        "anchor_world": list(anchor),
        "normal_world": list(normal),
        "mesiodistal_world": list(tangent),
        "occlusogingival_world": list(vertical),
        "placement_reference": "LACC/FACC midpoint (Andrews-style clinical crown reference)",
        "clinical_bonding_accuracy": "NOT_ESTABLISHED",
        "manufacturer_prescription": "NONE",
    }
    path = D3_ROOT / "D3_FDI11_placement.json"
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return path


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------

def main():
    clear_scene()
    import_case()

    tooth, tangent, outward, vertical = compute_frame()
    anchor, normal, tangent, vertical, crown_width, crown_height = facial_surface_anchor(
        tooth, tangent, outward, vertical
    )

    bracket = append_d2_standard()
    scale, sink = place_bracket(
        bracket, tooth, anchor, normal, tangent, vertical, crown_width
    )

    prepare_review(tooth, bracket, anchor, normal, tangent, vertical, crown_width)
    outputs = render_views(anchor, normal, tangent, vertical, crown_width)
    metadata = save_metadata(
        anchor, normal, tangent, vertical, crown_width, crown_height, scale, sink
    )

    blend_path = D3_ROOT / "BracketMotion_D3_FDI11_Proof.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    print("\n=== BRACKETMOTION D3 GENERATED ===")
    print("Crown: FDI 11 /", TARGET_NAME)
    print("Crown-relative bracket scale:", scale)
    print("Placement metadata:", metadata)
    print("Review renders:")
    for k, v in outputs.items():
        print(" ", k, "->", v)
    print("Blend:", blend_path)
    print("\nD3 is NOT passed until the founder reviews contact/orientation in these views.\n")


main()
