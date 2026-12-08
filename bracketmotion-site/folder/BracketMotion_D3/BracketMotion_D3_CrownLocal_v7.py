"""
BracketMotion D3 v7 — crown-local FACC placement proof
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
BRACKET_HEIGHT_FROM_INCISAL = 0.50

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

    arch_center = Vector((0.0, 0.0, 0.0))
    for o in upper:
        arch_center += world_center(o)
    arch_center /= len(upper)

    # Labial / facial direction.
    outward = c11 - arch_center
    if outward.length < 1e-8:
        raise RuntimeError("Could not derive the FDI 11 facial direction.")
    outward.normalize()

    # Mesiodistal reference from 12 -> 21.
    tangent = c21 - c12
    tangent -= outward * tangent.dot(outward)
    if tangent.length < 1e-8:
        raise RuntimeError("Could not derive the FDI 11 mesiodistal direction.")
    tangent.normalize()

    # IMPORTANT v7 polarity correction:
    # use incisal -> gingival as +Z reference, not the opposite sign.
    vertical = -tangent.cross(outward)
    if vertical.length < 1e-8:
        raise RuntimeError("Could not derive the FDI 11 vertical reference.")
    vertical.normalize()

    outward = tangent.cross(vertical).normalized()
    return tooth11, tangent, outward, vertical


# ---------------------------------------------------------------------------
# CROWN-LOCAL FACC COORDINATE SYSTEM
# ---------------------------------------------------------------------------

def build_crown_local_frame(tooth, tangent, outward, vertical):
    mw = tooth.matrix_world
    nmat = mw.to_3x3().inverted().transposed()
    verts_world = [mw @ v.co for v in tooth.data.vertices]

    # Isolate the labial clinical-crown half using face normals + depth.
    all_w = [p.dot(outward) for p in verts_world]
    w_mid = median(all_w)

    labial_indices = set()
    labial_polys = []

    for poly in tooth.data.polygons:
        n_world = (nmat @ poly.normal).normalized()
        c_world = mw @ poly.center

        if n_world.dot(outward) > 0.20 and c_world.dot(outward) >= w_mid:
            labial_polys.append((c_world, n_world, poly.area))
            for vi in poly.vertices:
                labial_indices.add(vi)

    labial_pts = (
        [verts_world[i] for i in labial_indices]
        if labial_indices
        else verts_world
    )

    records = [
        {
            "p": p,
            "u": p.dot(tangent),   # mesiodistal
            "s": p.dot(vertical),  # incisal -> gingival
            "w": p.dot(outward),   # labial depth
        }
        for p in labial_pts
    ]

    us = [r["u"] for r in records]
    ss = [r["s"] for r in records]
    ws = [r["w"] for r in records]

    u0, u1 = quantile(us, 0.02), quantile(us, 0.98)
    s_incisal = quantile(ss, 0.015)
    s_gingival = quantile(ss, 0.985)

    crown_width = u1 - u0
    crown_height = s_gingival - s_incisal
    crown_depth = robust_span(
        [p.dot(outward) for p in verts_world],
        BOUND_LOW,
        BOUND_HIGH,
    )

    if crown_width <= 0 or crown_height <= 0 or crown_depth <= 0:
        raise RuntimeError("FDI 11 clinical crown dimensions are degenerate.")

    # Confirm polarity from crown morphology.
    band = END_BAND_FRACTION * crown_height
    inc_band = [
        r["u"] for r in records
        if r["s"] <= s_incisal + band
    ]
    gin_band = [
        r["u"] for r in records
        if r["s"] >= s_gingival - band
    ]

    if len(inc_band) >= 6 and len(gin_band) >= 6:
        inc_w = robust_span(inc_band, 0.05, 0.95)
        gin_w = robust_span(gin_band, 0.05, 0.95)

        # Upper central incisal portion should not be dramatically narrower.
        # If it is, reverse the vertical reference once and rebuild coordinates.
        if inc_w < gin_w * 0.80:
            vertical = -vertical

            records = [
                {
                    "p": p,
                    "u": p.dot(tangent),
                    "s": p.dot(vertical),
                    "w": p.dot(outward),
                }
                for p in labial_pts
            ]

            us = [r["u"] for r in records]
            ss = [r["s"] for r in records]
            ws = [r["w"] for r in records]

            u0, u1 = quantile(us, 0.02), quantile(us, 0.98)
            s_incisal = quantile(ss, 0.015)
            s_gingival = quantile(ss, 0.985)

            crown_width = u1 - u0
            crown_height = s_gingival - s_incisal

    # Build the Facial Axis of the Clinical Crown from geometric slice midpoints.
    # Bounding midpoints are insensitive to uneven mesh triangle density.
    s_start = s_incisal + 0.15 * crown_height
    s_end = s_gingival - 0.15 * crown_height
    num_slices = 10
    step = (s_end - s_start) / num_slices

    slice_pts = []
    for i in range(num_slices):
        lo = s_start + i * step
        hi = lo + step
        su = [r["u"] for r in records if lo <= r["s"] <= hi]

        if len(su) >= 4:
            u_geom_mid = 0.5 * (min(su) + max(su))
            s_geom_mid = 0.5 * (lo + hi)
            slice_pts.append((s_geom_mid, u_geom_mid))

    if len(slice_pts) >= 2:
        s_bar = sum(p[0] for p in slice_pts) / len(slice_pts)
        u_bar = sum(p[1] for p in slice_pts) / len(slice_pts)
        denom = sum((p[0] - s_bar) ** 2 for p in slice_pts)

        slope = (
            sum((p[0] - s_bar) * (p[1] - u_bar) for p in slice_pts)
            / denom
            if denom > 1e-10
            else 0.0
        )
    else:
        s_bar = 0.5 * (s_incisal + s_gingival)
        u_bar = 0.5 * (u0 + u1)
        slope = 0.0

    max_slope = math.tan(math.radians(MAX_LONG_AXIS_CORRECTION_DEG))
    slope = max(-max_slope, min(max_slope, slope))

    u_incisal = u_bar + slope * (s_incisal - s_bar)
    u_gingival = u_bar + slope * (s_gingival - s_bar)

    # Smooth middle-third facial direction, avoiding a raw single-triangle normal.
    mid_normal = Vector((0.0, 0.0, 0.0))
    for c_w, n_w, area in labial_polys:
        frac = (c_w.dot(vertical) - s_incisal) / crown_height
        if 0.25 <= frac <= 0.75:
            mid_normal += n_w * area

    crown_facial = (
        mid_normal.normalized()
        if mid_normal.length > 1e-8
        else outward.copy()
    )

    # Crown-local orthonormal frame.
    raw_long = (
        tangent * (u_gingival - u_incisal)
        + vertical * crown_height
    ).normalized()

    long_axis = raw_long - crown_facial * raw_long.dot(crown_facial)
    if long_axis.length < 1e-8:
        long_axis = vertical.copy()
    long_axis.normalize()

    if long_axis.dot(vertical) < 0:
        long_axis.negate()

    # +X = mesial -> distal, +Y = lingual -> labial, +Z = incisal -> gingival.
    md_axis = crown_facial.cross(long_axis)
    if md_axis.length < 1e-8:
        md_axis = -tangent
    md_axis.normalize()

    if md_axis.dot(-tangent) < 0:
        md_axis.negate()

    crown_facial = long_axis.cross(md_axis).normalized()

    # FACC incisal origin.
    w_surface = quantile(ws, 0.85)
    incisal_origin = (
        tangent * u_incisal
        + vertical * s_incisal
        + outward * w_surface
    )

    rot_crown = Matrix((
        (md_axis.x, crown_facial.x, long_axis.x),
        (md_axis.y, crown_facial.y, long_axis.y),
        (md_axis.z, crown_facial.z, long_axis.z),
    ))

    crown_frame = (
        Matrix.Translation(incisal_origin)
        @ rot_crown.to_4x4()
    )

    f = max(0.0, min(1.0, BRACKET_HEIGHT_FROM_INCISAL))

    target_point = crown_frame @ Vector(
        (0.0, 0.0, f * crown_height)
    )

    midpoint_anchor = crown_frame @ Vector(
        (0.0, 0.0, 0.50 * crown_height)
    )

    return {
        "crown_frame": crown_frame,
        "crown_width": crown_width,
        "crown_height": crown_height,
        "crown_depth": crown_depth,

        "incisal_v": s_incisal,
        "gingival_v": s_gingival,
        "incisal_u": u_incisal,
        "gingival_u": u_gingival,

        "target_u": target_point.dot(tangent),
        "target_v": target_point.dot(vertical),
        "target_point": target_point,
        "midpoint_anchor": midpoint_anchor,

        "md_axis": md_axis,
        "facial_axis": crown_facial,
        "long_axis": long_axis,
        "labial_polys": labial_polys,
    }


# ---------------------------------------------------------------------------
# EXACT ENAMEL HIT + SMOOTHED LOCAL NORMAL
# ---------------------------------------------------------------------------

def raycast_to_facial_surface(tooth, coords):
    target_point = coords["target_point"]
    facial_axis = coords["facial_axis"]
    crown_depth = coords["crown_depth"]
    crown_width = coords["crown_width"]

    start_world = (
        target_point
        + facial_axis * (2.5 * crown_depth)
    )
    direction_world = -facial_axis

    mw = tooth.matrix_world
    inv = mw.inverted()
    normal_matrix = mw.to_3x3().inverted().transposed()

    start_local = inv @ start_world
    direction_local = (
        inv.to_3x3() @ direction_world
    ).normalized()

    depsgraph = bpy.context.evaluated_depsgraph_get()

    hit, loc_local, normal_local, face_index = tooth.ray_cast(
        start_local,
        direction_local,
        distance=max(1.0, 6.0 * crown_depth),
        depsgraph=depsgraph,
    )

    if not hit:
        hit2, loc_local, normal_local, face_index = tooth.closest_point_on_mesh(
            inv @ target_point,
            distance=max(1.0, 2.0 * crown_depth),
            depsgraph=depsgraph,
        )

        if not hit2:
            raise RuntimeError(
                "Could not intersect or find nearest facial point on FDI 11."
            )

    hit_world = mw @ loc_local
    raw_normal = (
        normal_matrix @ normal_local
    ).normalized()

    if raw_normal.dot(facial_axis) < 0:
        raw_normal.negate()

    # Smooth the low-poly reconstruction normal over a small local neighborhood.
    smooth_radius = 0.18 * crown_width
    sigma_sq = (0.5 * smooth_radius) ** 2
    accum = Vector((0.0, 0.0, 0.0))

    for c_w, n_w, area in coords["labial_polys"]:
        dist_sq = (c_w - hit_world).length_squared

        if (
            dist_sq <= smooth_radius ** 2
            and n_w.dot(facial_axis) > 0
        ):
            weight = area * math.exp(
                -dist_sq / max(sigma_sq, 1e-12)
            )
            accum += n_w * weight

    normal_world = (
        accum.normalized()
        if accum.length > 1e-8
        else raw_normal
    )

    return hit_world, normal_world, face_index


# ---------------------------------------------------------------------------
# BRACKET GEOMETRY / SEATING
# ---------------------------------------------------------------------------

def bracket_local_bounds(bracket):
    xs = [v.co.x for v in bracket.data.vertices]
    ys = [v.co.y for v in bracket.data.vertices]
    zs = [v.co.z for v in bracket.data.vertices]

    return (
        (min(xs), max(xs)),
        (min(ys), max(ys)),
        (min(zs), max(zs)),
    )


def representative_bonding_y(bracket, xb, zb):
    half_w = (xb[1] - xb[0]) * 0.5
    half_h = (zb[1] - zb[0]) * 0.5

    candidates = [
        v.co.y
        for v in bracket.data.vertices
        if abs(v.co.x) <= 0.28 * half_w
        and abs(v.co.z) <= 0.28 * half_h
    ]

    if not candidates:
        raise RuntimeError(
            "Could not isolate the central D2 bonding surface."
        )

    return min(candidates)


def place_bracket(bracket, tooth, hit_point, hit_normal, coords):
    xb, yb, zb = bracket_local_bounds(bracket)

    bracket_width = xb[1] - xb[0]
    if bracket_width <= 0:
        raise RuntimeError("D2 bracket width is degenerate.")

    crown_width = coords["crown_width"]
    scale = (
        BRACKET_TO_CROWN_WIDTH
        * crown_width
        / bracket_width
    )

    # Project the FACC long axis into the real local enamel tangent plane.
    crown_long = coords["long_axis"]
    local_long = (
        crown_long
        - hit_normal * crown_long.dot(hit_normal)
    )

    if local_long.length < 1e-8:
        raise RuntimeError(
            "Crown long axis collapsed at the enamel tangent plane."
        )

    local_long.normalize()

    # Right-handed frame:
    # X = mesial->distal
    # Y = lingual->labial
    # Z = incisal->gingival
    md_axis = hit_normal.cross(local_long)
    if md_axis.length < 1e-8:
        raise RuntimeError(
            "Could not derive bracket mesiodistal axis."
        )
    md_axis.normalize()

    if md_axis.dot(coords["md_axis"]) < 0:
        md_axis.negate()

    local_long = md_axis.cross(hit_normal).normalized()

    if local_long.dot(crown_long) < 0:
        local_long.negate()
        md_axis = hit_normal.cross(local_long).normalized()

    rot3 = Matrix((
        (md_axis.x, hit_normal.x, local_long.x),
        (md_axis.y, hit_normal.y, local_long.y),
        (md_axis.z, hit_normal.z, local_long.z),
    ))

    bonding_y = representative_bonding_y(
        bracket,
        xb,
        zb,
    )

    sink = CONTACT_SINK_RATIO * crown_width

    origin = (
        hit_point
        - hit_normal * (bonding_y * scale + sink)
    )

    bracket.matrix_world = (
        Matrix.Translation(origin)
        @ rot3.to_4x4()
        @ Matrix.Scale(scale, 4)
    )

    world_copy = bracket.matrix_world.copy()
    bracket.parent = tooth
    bracket.matrix_world = world_copy

    bpy.context.view_layer.update()

    # Cameras use the historical tangent sense for stable composition.
    camera_tangent = -md_axis

    return scale, sink, camera_tangent, local_long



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
        "task": "BracketMotion D3 v7 crown-local FACC placement proof",
        "research_only": True,
        "public_case": 1,
        "fdi": 11,
        "crown_node": TARGET_NAME,
        "asset": "BM_Twin_Standard_D2",
        "units": "reconstruction units unverified",

        "placement_method": {
            "frame": "crown-local FACC frame with arch reference",
            "height": "explicit fraction along crown-local FACC axis",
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

def main():
    clear_scene()
    import_case()

    tooth, tangent, outward, vertical = compute_arch_frame()

    coords = build_crown_local_frame(
        tooth,
        tangent,
        outward,
        vertical,
    )

    hit_point, hit_normal, face_index = raycast_to_facial_surface(
        tooth,
        coords,
    )

    bracket = append_d2_standard()

    scale, sink, cam_tangent, local_long = place_bracket(
        bracket,
        tooth,
        hit_point,
        hit_normal,
        coords,
    )

    # FIXED review reference:
    # changing bracket height must move the bracket relative to this point.
    review_anchor = coords["midpoint_anchor"]

    prepare_review(
        tooth,
        bracket,
        review_anchor,
        coords["facial_axis"],
        cam_tangent,
        local_long,
        coords["crown_width"],
    )

    outputs = render_views(
        review_anchor,
        coords["facial_axis"],
        cam_tangent,
        local_long,
        coords["crown_width"],
    )

    metadata = save_metadata(
        hit_point,
        hit_normal,
        cam_tangent,
        local_long,
        coords,
        scale,
        sink,
        face_index,
    )

    blend_path = D3_ROOT / "BracketMotion_D3_FDI11_Proof.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    print("\n=== BRACKETMOTION D3 v7 GENERATED ===")
    print("FDI: 11")
    print("Height fraction from incisal:", BRACKET_HEIGHT_FROM_INCISAL)
    print("Target FACC u/v:", coords["target_u"], coords["target_v"])
    print("Ray-cast face:", face_index)
    print("Bracket scale:", scale)
    print("Fixed review anchor:", tuple(review_anchor))
    print("Placement metadata:", metadata)
    print("Review renders:")

    for key, value in outputs.items():
        print(" ", key, "->", value)

    print("Blend:", blend_path)
    print(
        "\nD3 remains active until the founder visually approves "
        "contact, height, polarity and long-axis orientation.\n"
    )


main()
