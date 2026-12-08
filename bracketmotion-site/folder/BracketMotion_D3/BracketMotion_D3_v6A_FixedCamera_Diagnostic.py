"""
BracketMotion D3 v6A — fixed-camera placement diagnostic
Blender 5.3+

Purpose
-------
Place the frozen D2 standard twin bracket on the real BracketMotion
public-case-1 FDI 11 crown using a clean geometric placement model:

1) derive a stable facial frame from the real upper arch,
2) identify incisal vs gingival crown ends from crown width,
3) derive a crown long axis from end-band centers,
4) choose an explicit bracket height on that crown axis,
5) ray-cast onto the actual FDI 11 enamel mesh at that exact 2D target,
6) align the bracket to the local hit normal + crown long axis,
7) seat the central bonding surface on enamel,
8) render front / oblique / profile / occlusal proof views.

No large-patch averaging is used. Changing BRACKET_HEIGHT_FROM_INCISAL
must visibly move the bracket.

Clinical boundary
-----------------
This is a visual placement proof on a photo-derived research crown.
The reconstruction units are unverified. This is not a manufacturer
prescription, indirect-bonding guide, mm-calibrated placement system,
or clinical manufacturing model.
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

# ---------------------------------------------------------------------------
# PLACEMENT PARAMETERS
# ---------------------------------------------------------------------------

# Visual bracket-size rule retained from the approved D3 proof work.
BRACKET_TO_CROWN_WIDTH = 0.42

# Explicit crown-axis height:
# 0.00 = incisal end
# 0.50 = exact clinical-crown midpoint
# 1.00 = gingival end
#
# Use 0.52 for a slightly gingival-of-midpoint central-incisor placement.
BRACKET_HEIGHT_FROM_INCISAL = 0.52

# Small visual sink so the curved bonding base does not appear to float.
CONTACT_SINK_RATIO = 0.010

# Robust crown bounds / end bands.
BOUND_LOW = 0.04
BOUND_HIGH = 0.96
END_BAND_FRACTION = 0.16

# Safety: cap mesh-derived in-plane crown-axis correction relative to the
# stable arch-derived vertical. Prevents noisy crown asymmetry from spinning it.
MAX_LONG_AXIS_CORRECTION_DEG = 8.0


# ---------------------------------------------------------------------------
# SCENE / MESH UTILITIES
# ---------------------------------------------------------------------------

def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)

    for datablocks in (
        bpy.data.meshes,
        bpy.data.curves,
        bpy.data.cameras,
        bpy.data.lights,
    ):
        for block in list(datablocks):
            if block.users == 0:
                datablocks.remove(block)


def world_vertices(obj):
    mw = obj.matrix_world
    return [mw @ v.co for v in obj.data.vertices]


def world_center(obj):
    pts = world_vertices(obj)
    c = Vector((0.0, 0.0, 0.0))
    for p in pts:
        c += p
    return c / max(1, len(pts))


def quantile(values, q):
    vals = sorted(values)
    if not vals:
        raise RuntimeError("Quantile requested from an empty list.")
    idx = int(round((len(vals) - 1) * q))
    idx = max(0, min(len(vals) - 1, idx))
    return vals[idx]


def robust_span(values, q0=0.04, q1=0.96):
    return quantile(values, q1) - quantile(values, q0)


def median(values):
    return quantile(values, 0.5)


def find_mesh(name):
    exact = [
        o for o in bpy.context.scene.objects
        if o.type == 'MESH' and o.name == name
    ]
    if exact:
        return exact[0]

    pref = [
        o for o in bpy.context.scene.objects
        if o.type == 'MESH' and o.name.startswith(name)
    ]
    if len(pref) == 1:
        return pref[0]

    raise RuntimeError(
        f"Could not uniquely find mesh '{name}'. "
        f"Candidates: {[o.name for o in pref]}"
    )


def look_at(obj, target):
    direction = target - obj.location
    if direction.length < 1e-8:
        return
    obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()


# ---------------------------------------------------------------------------
# LOAD REAL CASE + PASSED D2 BRACKET
# ---------------------------------------------------------------------------

def import_case():
    if not CASE_GLB.is_file():
        raise FileNotFoundError(
            f"Missing {CASE_GLB}\n"
            "Keep NEW-photo-fit-case1.glb directly inside Desktop/BracketMotion_D3."
        )
    bpy.ops.import_scene.gltf(filepath=str(CASE_GLB))


def append_d2_standard():
    if not D2_BLEND.is_file():
        raise FileNotFoundError(
            f"Missing {D2_BLEND}\n"
            "Keep the passed D2 folder on the Desktop."
        )

    before = set(bpy.data.objects)

    with bpy.data.libraries.load(str(D2_BLEND), link=False) as (data_from, data_to):
        candidates = [
            n for n in data_from.objects
            if n and n.startswith("BM_Twin_Standard_D2")
        ]
        if not candidates:
            raise RuntimeError(
                "D2 blend does not contain BM_Twin_Standard_D2."
            )
        data_to.objects = [candidates[0]]

    added = [
        o for o in bpy.data.objects
        if o not in before and o.name.startswith("BM_Twin_Standard_D2")
    ]
    if not added:
        added = [
            o for o in bpy.data.objects
            if o.name.startswith("BM_Twin_Standard_D2")
        ]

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
# STABLE ARCH FRAME
# ---------------------------------------------------------------------------

def compute_arch_frame():
    tooth11 = find_mesh(TARGET_NAME)
    tooth12 = find_mesh(RIGHT_LATERAL)
    tooth21 = find_mesh(LEFT_CENTRAL)

    upper = [
        o for o in bpy.context.scene.objects
        if o.type == 'MESH' and o.name.startswith("upper-")
    ]
    if len(upper) < 10:
        raise RuntimeError(
            f"Expected the reconstructed upper arch; found only {len(upper)} upper meshes."
        )

    c11 = world_center(tooth11)
    c12 = world_center(tooth12)
    c21 = world_center(tooth21)

    arch_center = Vector((0, 0, 0))
    for o in upper:
        arch_center += world_center(o)
    arch_center /= len(upper)

    # Facial / labial direction.
    outward = c11 - arch_center
    if outward.length < 1e-8:
        raise RuntimeError("Could not derive the FDI 11 facial direction.")
    outward.normalize()

    # Mesiodistal direction from neighboring anterior teeth.
    tangent = c21 - c12
    tangent -= outward * tangent.dot(outward)
    if tangent.length < 1e-8:
        raise RuntimeError("Could not derive the FDI 11 mesiodistal direction.")
    tangent.normalize()

    # Stable arch-derived vertical reference.
    vertical = tangent.cross(outward)
    if vertical.length < 1e-8:
        raise RuntimeError("Could not derive the FDI 11 vertical reference.")
    vertical.normalize()

    # Re-orthogonalize.
    outward = vertical.cross(tangent).normalized()

    return tooth11, tangent, outward, vertical


# ---------------------------------------------------------------------------
# CROWN COORDINATE MODEL
# ---------------------------------------------------------------------------

def crown_coordinates(tooth, tangent, outward, vertical):
    pts = world_vertices(tooth)

    records = []
    for p in pts:
        records.append({
            "p": p,
            "u": p.dot(tangent),     # mesiodistal
            "v": p.dot(vertical),    # crown-height direction
            "w": p.dot(outward),     # facial depth
        })

    us = [r["u"] for r in records]
    vs = [r["v"] for r in records]
    ws = [r["w"] for r in records]

    u0 = quantile(us, BOUND_LOW)
    u1 = quantile(us, BOUND_HIGH)
    v0 = quantile(vs, BOUND_LOW)
    v1 = quantile(vs, BOUND_HIGH)

    crown_width = u1 - u0
    crown_height = v1 - v0
    crown_depth = robust_span(ws, BOUND_LOW, BOUND_HIGH)

    if crown_width <= 0 or crown_height <= 0 or crown_depth <= 0:
        raise RuntimeError("FDI 11 crown dimensions are degenerate.")

    # Compare mesiodistal width near both vertical ends.
    band = END_BAND_FRACTION * crown_height

    low = [r for r in records if r["v"] <= v0 + band]
    high = [r for r in records if r["v"] >= v1 - band]

    def band_width(rows):
        if len(rows) < 8:
            return 0.0
        return robust_span([r["u"] for r in rows], 0.08, 0.92)

    low_width = band_width(low)
    high_width = band_width(high)

    # For an incisor crown the incisal end is normally the broader end.
    # If the reconstructed widths are nearly equal, use the lower-v end
    # consistently; the explicit height fraction still remains functional.
    if high_width > low_width * 1.03:
        incisal_v = v1
        gingival_v = v0
        incisal_band = high
        gingival_band = low
    else:
        incisal_v = v0
        gingival_v = v1
        incisal_band = low
        gingival_band = high

    # Crown-axis centerline from end-band midpoints.
    incisal_u = median([r["u"] for r in incisal_band]) if incisal_band else 0.5 * (u0 + u1)
    gingival_u = median([r["u"] for r in gingival_band]) if gingival_band else 0.5 * (u0 + u1)

    # Explicit target on the clinical-crown centerline.
    f = max(0.0, min(1.0, BRACKET_HEIGHT_FROM_INCISAL))
    target_v = incisal_v + f * (gingival_v - incisal_v)
    target_u = incisal_u + f * (gingival_u - incisal_u)

    # Mesh-derived crown long axis in the facial plane.
    axis = (
        tangent * (gingival_u - incisal_u)
        + vertical * (gingival_v - incisal_v)
    )
    axis -= outward * axis.dot(outward)

    if axis.length < 1e-8:
        axis = vertical.copy()
    axis.normalize()

    # Orient axis in the same general direction as the stable vertical.
    if axis.dot(vertical) < 0:
        axis.negate()

    # Clamp excessive correction from noisy reconstructed anatomy.
    dotv = max(-1.0, min(1.0, axis.dot(vertical)))
    angle = math.acos(dotv)
    max_angle = math.radians(MAX_LONG_AXIS_CORRECTION_DEG)

    if angle > max_angle:
        sign = 1.0 if axis.dot(tangent) >= 0 else -1.0
        axis = (
            vertical * math.cos(max_angle)
            + tangent * sign * math.sin(max_angle)
        ).normalized()

    return {
        "records": records,
        "crown_width": crown_width,
        "crown_height": crown_height,
        "crown_depth": crown_depth,
        "incisal_v": incisal_v,
        "gingival_v": gingival_v,
        "incisal_u": incisal_u,
        "gingival_u": gingival_u,
        "target_u": target_u,
        "target_v": target_v,
        "long_axis": axis,
        "max_w": max(ws),
    }


# ---------------------------------------------------------------------------
# EXACT ENAMEL HIT: OBJECT-LEVEL RAY CAST
# ---------------------------------------------------------------------------

def raycast_to_facial_surface(tooth, coords, tangent, outward, vertical):
    target_u = coords["target_u"]
    target_v = coords["target_v"]
    crown_depth = coords["crown_depth"]
    max_w = coords["max_w"]

    # Construct an exact world-space point on the requested 2D crown coordinate,
    # safely outside the facial surface.
    start_world = (
        tangent * target_u
        + vertical * target_v
        + outward * (max_w + 2.5 * crown_depth)
    )
    direction_world = -outward

    mw = tooth.matrix_world
    inv = mw.inverted()
    normal_matrix = mw.to_3x3().inverted().transposed()

    start_local = inv @ start_world
    direction_local = (inv.to_3x3() @ direction_world).normalized()

    depsgraph = bpy.context.evaluated_depsgraph_get()

    hit, loc_local, normal_local, face_index = tooth.ray_cast(
        start_local,
        direction_local,
        distance=max(1.0, 6.0 * crown_depth),
        depsgraph=depsgraph,
    )

    if not hit:
        # Professional fallback: closest point on THIS crown only.
        candidate_world = (
            tangent * target_u
            + vertical * target_v
            + outward * max_w
        )
        candidate_local = inv @ candidate_world

        hit2, loc_local, normal_local, face_index = tooth.closest_point_on_mesh(
            candidate_local,
            distance=max(1.0, 2.0 * crown_depth),
            depsgraph=depsgraph,
        )
        if not hit2:
            raise RuntimeError(
                "Could not intersect or find the nearest facial point on FDI 11."
            )

    hit_world = mw @ loc_local
    normal_world = (normal_matrix @ normal_local).normalized()

    if normal_world.dot(outward) < 0:
        normal_world.negate()

    return hit_world, normal_world, face_index


# ---------------------------------------------------------------------------
# BRACKET GEOMETRY / SEATING
# ---------------------------------------------------------------------------

def bracket_local_bounds(bracket):
    xs, ys, zs = [], [], []
    for v in bracket.data.vertices:
        xs.append(v.co.x)
        ys.append(v.co.y)
        zs.append(v.co.z)

    return (
        (min(xs), max(xs)),
        (min(ys), max(ys)),
        (min(zs), max(zs)),
    )


def representative_bonding_y(bracket, xb, zb):
    # Central bonding region, not deepest curved-pad edge.
    half_w = (xb[1] - xb[0]) * 0.5
    half_h = (zb[1] - zb[0]) * 0.5

    candidates = [
        v.co.y
        for v in bracket.data.vertices
        if abs(v.co.x) <= 0.28 * half_w
        and abs(v.co.z) <= 0.28 * half_h
    ]

    if not candidates:
        raise RuntimeError("Could not isolate the central D2 bonding surface.")

    return min(candidates)


def place_bracket(bracket, tooth, hit_point, hit_normal, tangent, long_axis, crown_width):
    xb, yb, zb = bracket_local_bounds(bracket)

    bracket_width = xb[1] - xb[0]
    if bracket_width <= 0:
        raise RuntimeError("D2 bracket width is degenerate.")

    scale = (BRACKET_TO_CROWN_WIDTH * crown_width) / bracket_width

    # Project the crown long axis onto the ACTUAL local enamel tangent plane.
    local_long = long_axis - hit_normal * long_axis.dot(hit_normal)
    if local_long.length < 1e-8:
        raise RuntimeError("Crown long axis collapsed at the enamel tangent plane.")
    local_long.normalize()

    # Local bracket X = mesiodistal, Y = facial, Z = crown long axis.
    md_axis = hit_normal.cross(local_long)
    if md_axis.length < 1e-8:
        raise RuntimeError("Could not derive bracket mesiodistal axis.")
    md_axis.normalize()

    if md_axis.dot(tangent) < 0:
        md_axis.negate()
        local_long.negate()

    # Rebuild exact orthonormal frame.
    local_long = md_axis.cross(hit_normal).normalized()

    rot3 = Matrix((
        (md_axis.x, hit_normal.x, local_long.x),
        (md_axis.y, hit_normal.y, local_long.y),
        (md_axis.z, hit_normal.z, local_long.z),
    ))

    bonding_y = representative_bonding_y(bracket, xb, zb)
    sink = CONTACT_SINK_RATIO * crown_width

    # Exact surface hit drives position. No neighborhood averaging.
    origin = (
        hit_point
        - hit_normal * (bonding_y * scale)
        - hit_normal * sink
    )

    bracket.matrix_world = (
        Matrix.Translation(origin)
        @ rot3.to_4x4()
        @ Matrix.Scale(scale, 4)
    )

    # Carry bracket with tooth if the tooth is later corrected.
    world_copy = bracket.matrix_world.copy()
    bracket.parent = tooth
    bracket.matrix_world = world_copy

    return scale, sink, md_axis, local_long


# ---------------------------------------------------------------------------
# REVIEW MATERIAL / CAMERAS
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
    # D3 proof shows only FDI 11 + bracket.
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

    d = max(crown_width * 2.2, 1.0)

    light_specs = (
        (
            "Key",
            anchor + normal*d + tangent*(0.55*d) + vertical*(0.55*d),
            850,
            d*0.55,
        ),
        (
            "Fill",
            anchor + normal*(0.8*d) - tangent*(0.65*d),
            500,
            d*0.50,
        ),
        (
            "Rim",
            anchor - normal*(0.35*d) + vertical*(0.75*d),
            650,
            d*0.40,
        ),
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
        "front":
            anchor + normal*d + vertical*(0.05*d),

        "oblique":
            anchor + normal*(0.82*d)
            + tangent*(0.55*d)
            + vertical*(0.08*d),

        "profile":
            anchor + tangent*d + normal*(0.22*d),

        "occlusal":
            anchor + vertical*d + normal*(0.30*d),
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


# ---------------------------------------------------------------------------
# METADATA
# ---------------------------------------------------------------------------

def save_metadata(
    hit_point,
    hit_normal,
    tangent,
    long_axis,
    coords,
    scale,
    sink,
    face_index,
):
    data = {
        "task": "BracketMotion D3 v6A fixed-camera placement diagnostic",
        "research_only": True,
        "public_case": 1,
        "fdi": 11,
        "crown_node": TARGET_NAME,
        "asset": "BM_Twin_Standard_D2",
        "units": "reconstruction units unverified",

        "placement_method": {
            "frame": "upper-arch-derived facial frame",
            "height": "explicit fraction along reconstructed crown centerline",
            "surface_contact": "FDI11 object-level mesh ray cast",
            "large_patch_averaging": False,
        },

        "height_rule": {
            "fraction_from_incisal": BRACKET_HEIGHT_FROM_INCISAL,
            "target_u": coords["target_u"],
            "target_v": coords["target_v"],
        },

        "scale_rule": {
            "type": "crown_relative",
            "bracket_base_width_fraction_of_fdi11_width": BRACKET_TO_CROWN_WIDTH,
            "computed_scale": scale,
        },

        "contact_rule": {
            "visual_sink_fraction_of_crown_width": CONTACT_SINK_RATIO,
            "computed_sink": sink,
            "raycast_face_index": face_index,
        },

        "crown_width_raw": coords["crown_width"],
        "crown_height_raw": coords["crown_height"],
        "crown_depth_raw": coords["crown_depth"],

        "hit_point_world": list(hit_point),
        "hit_normal_world": list(hit_normal),
        "mesiodistal_world": list(tangent),
        "crown_long_axis_world": list(long_axis),

        "clinical_bonding_accuracy": "NOT_ESTABLISHED",
        "manufacturer_prescription": "NONE",
    }

    path = D3_ROOT / "D3_FDI11_placement.json"
    path.write_text(
        json.dumps(data, indent=2) + "\n",
        encoding="utf-8",
    )

    return path


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------

def _run_one_height(height_value):
    global BRACKET_HEIGHT_FROM_INCISAL
    BRACKET_HEIGHT_FROM_INCISAL = height_value

    clear_scene()
    import_case()

    tooth, tangent, outward, vertical = compute_arch_frame()

    coords = crown_coordinates(
        tooth,
        tangent,
        outward,
        vertical,
    )

    hit_point, hit_normal, face_index = raycast_to_facial_surface(
        tooth,
        coords,
        tangent,
        outward,
        vertical,
    )

    # Fixed review anchor: independent of requested bracket height.
    review_anchor = world_center(tooth)

    # Numerical diagnostic requested by Agent De.
    v_inc = coords["incisal_v"]
    v_gin = coords["gingival_v"]
    long_ax = coords["long_axis"]

    print("\n=== BM D3 v6A placement diagnostic ===")
    print(f"BRACKET_HEIGHT_FROM_INCISAL      : {BRACKET_HEIGHT_FROM_INCISAL:.4f}")
    print(f"incisal_v .. gingival_v          : {v_inc:.6f} .. {v_gin:.6f}")
    print(f"target_v                         : {coords['target_v']:.6f}")
    print(
        "hit_point (world)                : "
        f"({hit_point.x:.6f}, {hit_point.y:.6f}, {hit_point.z:.6f})"
    )
    print(f"hit_point . vertical             : {hit_point.dot(vertical):.6f}")
    print(f"hit_point . crown_long_axis      : {hit_point.dot(long_ax):.6f}")
    print(
        "review_anchor (fixed)            : "
        f"({review_anchor.x:.6f}, "
        f"{review_anchor.y:.6f}, "
        f"{review_anchor.z:.6f})"
    )
    print("========================================\n")

    bracket = append_d2_standard()

    scale, sink, md_axis, local_long = place_bracket(
        bracket,
        tooth,
        hit_point,
        hit_normal,
        tangent,
        coords["long_axis"],
        coords["crown_width"],
    )

    prepare_review(
        tooth,
        bracket,
        review_anchor,
        hit_normal,
        md_axis,
        local_long,
        coords["crown_width"],
    )

    # Render to temporary normal filenames first.
    outputs = render_views(
        review_anchor,
        hit_normal,
        md_axis,
        local_long,
        coords["crown_width"],
    )

    # Rename outputs so 0.30 and 0.70 can be compared side-by-side.
    suffix = f"h{int(round(height_value * 100)):02d}"
    renamed = {}
    for key, old_path in outputs.items():
        old = Path(old_path)
        new = D3_ROOT / f"D3_FDI11_{key}_{suffix}.png"
        if new.exists():
            new.unlink()
        old.replace(new)
        renamed[key] = str(new)

    # Save a height-specific blend for direct inspection.
    blend_path = D3_ROOT / f"BracketMotion_D3_FDI11_Proof_{suffix}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    return {
        "height": height_value,
        "target_v": coords["target_v"],
        "hit_point": hit_point.copy(),
        "hit_vertical": hit_point.dot(vertical),
        "hit_long": hit_point.dot(long_ax),
        "review_anchor": review_anchor.copy(),
        "renders": renamed,
        "blend": str(blend_path),
    }


def main():
    a = _run_one_height(0.30)
    b = _run_one_height(0.70)

    delta_world = (b["hit_point"] - a["hit_point"]).length
    delta_vertical = b["hit_vertical"] - a["hit_vertical"]
    delta_long = b["hit_long"] - a["hit_long"]
    delta_target = b["target_v"] - a["target_v"]
    anchor_delta = (b["review_anchor"] - a["review_anchor"]).length

    report = [
        "BracketMotion D3 v6A — fixed-camera diagnostic",
        "",
        f"height A: 0.30",
        f"height B: 0.70",
        f"target_v delta: {delta_target:.6f}",
        f"hit-point world displacement: {delta_world:.6f}",
        f"hit-point vertical delta: {delta_vertical:.6f}",
        f"hit-point crown-long-axis delta: {delta_long:.6f}",
        f"review-anchor delta: {anchor_delta:.12f}",
        "",
        "Expected:",
        "- review-anchor delta = 0",
        "- target_v delta clearly non-zero",
        "- hit-point displacement clearly non-zero if placement math is responding",
        "",
        "Renders:",
    ]

    for label, result in (("0.30", a), ("0.70", b)):
        report.append(f"  height {label}:")
        for key, path in result["renders"].items():
            report.append(f"    {key}: {path}")

    report_path = D3_ROOT / "D3_v6A_fixed_camera_diagnostic.txt"
    report_path.write_text("\n".join(report) + "\n", encoding="utf-8")

    print("\n=== BM D3 v6A COMPARISON ===")
    print(f"target_v delta                  : {delta_target:.6f}")
    print(f"hit-point world displacement   : {delta_world:.6f}")
    print(f"hit-point vertical delta       : {delta_vertical:.6f}")
    print(f"hit-point crown-long-axis delta: {delta_long:.6f}")
    print(f"review-anchor delta            : {anchor_delta:.12f}")
    print(f"report                          : {report_path}")
    print("\nCompare h30 and h70 renders directly.\n")


main()
