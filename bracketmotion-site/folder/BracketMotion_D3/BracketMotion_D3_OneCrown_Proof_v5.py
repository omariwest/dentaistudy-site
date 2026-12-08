"""
BracketMotion D3 — one-crown placement proof v5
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

    outward = c11 - arch_center
    if outward.length < 1e-8:
        raise RuntimeError("Could not derive outward facial direction from upper arch.")
    outward.normalize()

    # FDI 11 local mesiodistal tangent: neighboring 12 -> contralateral 21,
    # orthogonalized against the facial direction.
    tangent = c21 - c12
    tangent -= outward * tangent.dot(outward)
    if tangent.length < 1e-8:
        raise RuntimeError("Could not derive FDI 11 mesiodistal tangent.")
    tangent.normalize()

    vertical = tangent.cross(outward)
    if vertical.length < 1e-8:
        raise RuntimeError("Could not derive FDI 11 occlusogingival axis.")
    vertical.normalize()

    # Re-orthogonalize facial axis for a stable right-handed frame.
    outward = vertical.cross(tangent).normalized()

    return tooth11, tangent, outward, vertical


def facial_surface_anchor(tooth, tangent, outward, vertical):
    mesh = tooth.data
    mw = tooth.matrix_world
    normal_matrix = mw.to_3x3().inverted().transposed()

    face_data = []
    for poly in mesh.polygons:
        wn = (normal_matrix @ poly.normal).normalized()
        score = wn.dot(outward)
        if score <= 0.30:
            continue
        wc = mw @ poly.center
        face_data.append((wc, wn, score))

    if len(face_data) < 20:
        raise RuntimeError(f"Too few facial triangles isolated on FDI 11: {len(face_data)}")

    tvals = sorted(p[0].dot(tangent) for p in face_data)
    zvals = sorted(p[0].dot(vertical) for p in face_data)
    target_t = tvals[len(tvals)//2]

    all_world = world_vertices(tooth)
    crown_width = robust_span([v.dot(tangent) for v in all_world])
    crown_height = robust_span([v.dot(vertical) for v in all_world])
    if crown_width <= 0 or crown_height <= 0:
        raise RuntimeError("FDI 11 crown span is degenerate.")

    # Robust crown ends along the original stable vertical axis.
    # For a maxillary central incisor, the broader end is the incisal end;
    # the narrower end is cervical/gingival. Use this only to choose the
    # vertical bracket level, not to change the seating plane.
    z_lo = zvals[max(0, int(0.05 * (len(zvals) - 1)))]
    z_hi = zvals[min(len(zvals) - 1, int(0.95 * (len(zvals) - 1)))]

    band = 0.16 * max(1e-8, (z_hi - z_lo))
    low_band = [p[0].dot(tangent) for p in face_data if p[0].dot(vertical) <= z_lo + band]
    high_band = [p[0].dot(tangent) for p in face_data if p[0].dot(vertical) >= z_hi - band]

    low_width = robust_span(low_band, 0.10, 0.90) if len(low_band) >= 6 else 0.0
    high_width = robust_span(high_band, 0.10, 0.90) if len(high_band) >= 6 else 0.0

    if abs(low_width - high_width) < 0.05 * crown_width:
        # Ambiguous reconstruction: stay neutral.
        target_z = 0.5 * (z_lo + z_hi)
    else:
        incisal_z = z_lo if low_width > high_width else z_hi
        gingival_z = z_hi if low_width > high_width else z_lo

        # About 58% of clinical-crown height from the incisal end:
        # intentionally pushed more toward the middle/gingival direction for the D3 proof,
        # without changing contact, scale, or facial-plane seating.
        target_z = incisal_z + 0.58 * (gingival_z - incisal_z)

    def score_face(item):
        p, n, facing = item
        dt = (p.dot(tangent) - target_t) / crown_width
        dz = (p.dot(vertical) - target_z) / crown_height
        # Prefer central facial surface and stronger outward-facing triangles.
        return dt*dt + dz*dz + 0.10 * (1.0 - facing)

    seed = min(face_data, key=score_face)[0]

    radius = 0.18 * max(crown_width, crown_height)
    nearby = []
    for p, n, facing in face_data:
        planar = (p - seed) - outward * (p - seed).dot(outward)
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

    # Keep the smooth local normal on the same facial hemisphere as the arch-derived vector.
    if normal.dot(outward) < 0:
        normal.negate()

    # Rebuild a local tangent around the fitted surface normal.
    local_tangent = tangent - normal * tangent.dot(normal)
    local_tangent.normalize()
    local_vertical = local_tangent.cross(normal).normalized()
    normal = local_vertical.cross(local_tangent).normalized()

    return anchor, normal, local_tangent, local_vertical, crown_width, crown_height


def estimate_crown_long_axis_in_facial_plane(tooth, tangent, outward, vertical_ref):
    """
    Conservative crown-axis estimate used ONLY for in-plane bracket rotation.

    Important:
    - keeps the original D3 facial normal/contact plane
    - never tilts the bracket into/out of the tooth
    - only rotates around the facial normal
    """
    pts = world_vertices(tooth)

    # Project onto the original facial tangent plane defined by tangent/vertical_ref.
    coords = [(p.dot(tangent), p.dot(vertical_ref)) for p in pts]
    mx = sum(x for x, z in coords) / len(coords)
    mz = sum(z for x, z in coords) / len(coords)

    cxx = sum((x-mx)*(x-mx) for x, z in coords) / len(coords)
    cxz = sum((x-mx)*(z-mz) for x, z in coords) / len(coords)
    czz = sum((z-mz)*(z-mz) for x, z in coords) / len(coords)

    # Dominant eigenvector in 2D.
    vx, vz = 0.0, 1.0
    for _ in range(24):
        nx = cxx*vx + cxz*vz
        nz = cxz*vx + czz*vz
        mag = math.hypot(nx, nz)
        if mag < 1e-12:
            break
        vx, vz = nx/mag, nz/mag

    axis = (tangent * vx + vertical_ref * vz)
    axis -= outward * axis.dot(outward)
    if axis.length < 1e-8:
        return vertical_ref.copy()
    axis.normalize()

    if axis.dot(vertical_ref) < 0:
        axis.negate()

    # Safety clamp: reconstructed crown asymmetry must not spin the bracket wildly.
    # Max correction = 4 degrees relative to the original stable vertical.
    dotv = max(-1.0, min(1.0, axis.dot(vertical_ref)))
    angle = math.acos(dotv)
    max_angle = math.radians(4.0)

    if angle > max_angle:
        # Slerp-like limited rotation in the tangent plane.
        sign = 1.0 if tangent.dot(axis) >= 0 else -1.0
        axis = (vertical_ref * math.cos(max_angle) + tangent * (sign * math.sin(max_angle))).normalized()

    return axis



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

    # Keep D3-v1's successful facial normal and contact geometry.
    # Only correct bracket rotation IN the facial plane.
    long_axis = estimate_crown_long_axis_in_facial_plane(
        tooth, tangent, normal, vertical
    )

    # Mesiodistal axis stays perpendicular to crown long axis inside the same facial plane.
    md_axis = normal.cross(long_axis)
    if md_axis.length < 1e-8:
        md_axis = tangent.copy()
    md_axis.normalize()

    if md_axis.dot(tangent) < 0:
        md_axis.negate()
        long_axis.negate()

    # Rebuild a clean frame while preserving the original facial normal.
    long_axis = md_axis.cross(normal).normalized()
    if long_axis.dot(vertical) < 0:
        long_axis.negate()
        md_axis.negate()

    rot3 = Matrix((
        (md_axis.x, normal.x, long_axis.x),
        (md_axis.y, normal.y, long_axis.y),
        (md_axis.z, normal.z, long_axis.z),
    ))

    # Preserve v1's good contact behavior using the central bonding surface.
    bonding_y = representative_bonding_y(bracket, xb, zb)
    sink = CONTACT_SINK_RATIO * crown_width
    origin = anchor - normal * (bonding_y * scale) - normal * sink

    world = Matrix.Translation(origin) @ rot3.to_4x4() @ Matrix.Scale(scale, 4)
    bracket.matrix_world = world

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
            "surface": "central facial triangle patch",
            "normal_source": "local area-weighted facial mesh normals",
            "visual_sink_fraction_of_crown_width": CONTACT_SINK_RATIO,
            "computed_sink": sink,
        },
        "crown_width_raw": crown_width,
        "crown_height_raw": crown_height,
        "anchor_world": list(anchor),
        "normal_world": list(normal),
        "mesiodistal_world": list(tangent),
        "occlusogingival_world": list(vertical),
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
