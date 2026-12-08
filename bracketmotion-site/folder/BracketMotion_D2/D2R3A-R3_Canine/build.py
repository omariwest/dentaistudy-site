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
out = d2 / "D2R3A-R3_Canine"
script_path = out / "build.py"
proof = project / "BracketMotion_D3" / "D5B_FDI13"
placement_path = proof / "FDI13_Placement.json"
ref = json.loads(placement_path.read_text(encoding="utf-8-sig"))
comparison_path = d2 / "D2R3A-R2_Canine_Proposal" / "Canine_Right.glb"
for required in (script_path, proof / ref["scene"], comparison_path):
    if not required.is_file():
        raise FileNotFoundError(required)
qa = dict(gate="D2R3A-R3 / pending founder visual approval",
          resolved_fdi13_placement=str(placement_path))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0

def mesh(name, verts, faces):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(data)
    bm.free()
    o = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(o)
    return o

def activate(o):
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o

def unite(a,b):
    activate(a)
    mod = a.modifiers.new('Continuous metal', 'BOOLEAN')
    mod.operation='UNION'
    mod.solver='EXACT'
    mod.object=b
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(b,do_unlink=True)

# Rounded footprint, with intersecting diagonal channels physically cut into
# the bonding surface. Both longitudinal and transverse cambers are continuous.
def basal(x,z):
    return -1.82 - .0105*x*x - .0032*z*z + .018*z - .0018*x*z

def pad():
    n,m=104,120
    verts=[]
    faces=[]
    for layer in range(2):
        for j in range(m+1):
            v=2*j/m-1
            z=13.4*v
            w=11.35
            if abs(z)>10.8:
                w-=2.6-math.sqrt(max(0,2.6**2-(abs(z)-10.8)**2))
            for i in range(n+1):
                u=2*i/n-1
                x=u*w+.034*z
                # Rounded perimeter rim retains a clean outline.
                fade=min(1,(1-abs(u))*14,(1-abs(v))*17)
                channels=max(((1+cos(2*pi*(x+s*.66*z)/2.05))/2)**4 for s in (-1,1))
                y=basal(x,z)+(.36*channels*fade if layer==0 else 1.18+.018*z)
                verts.append((x,y,z))
    stride=(m+1)*(n+1)
    for j in range(m):
        for i in range(n):
            a=j*(n+1)+i
            face=[a,a+1,a+n+2,a+n+1]
            faces.extend([face,[k+stride for k in reversed(face)]])
    boundary=list(range(n+1))+[j*(n+1)+n for j in range(1,m+1)]+list(range(stride-2,m*(n+1)-1,-1))+[j*(n+1) for j in range(m-1,0,-1)]
    for a,b in zip(boundary,boundary[1:]+boundary[:1]):
        faces.append([a,b,b+stride,a+stride])
    return mesh('Compound pad',verts,faces)

def loft(name,rings):
    n=len(rings[0])
    faces=[list(reversed(range(n)))]
    for k in range(len(rings)-1):
        for i in range(n):
            j=(i+1)%n
            faces.append([k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i])
    if name=='Tapered pedestal':
        # The pedestal foot follows the convex pad. A fan through the ridge
        # keeps every chord buried in the pad without crossing its lands.
        center_index=len(rings)*n
        faces[:1]=[[center_index,(i+1)%n,i] for i in range(n)]
        rings=rings+[[(0,basal(0,0)+.78,0)]]
        top_index=(len(rings)-2)*n
    else:
        top_index=(len(rings)-1)*n
    faces.append(list(range(top_index,top_index+n)))
    return mesh(name,[p for ring in rings for p in ring],faces)

# Give the head its new internal angle, then bring its reference edges
# back to the R2 FACC heading about the slot center. The pad stays fixed.
r2_tip=math.atan(.061)
r3_tip=math.radians(5.5)
shear=math.tan(r3_tip)
head_frame=Matrix.Rotation(r2_tip-r3_tip,4,'Y')
def ring(cx,half,low,high,r,y,shape=0):
    pts=[]
    for dx,dz,angle in [(1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)]:
        for k in range(9):
            t=math.radians(angle+90*k/8)
            x=cx+dx*(half-r)+r*cos(t)
            z=(high-r if dz==1 else low+r)+r*sin(t)
            weight=max(0,min(1,(z-low)/(high-low)))
            if shape==1:
                z-=weight*1.02*((x-cx)/half)**2
            if shape==-1:
                z+=(1-weight)*.16*((x-cx)/half)**2
            pts.append((x+shear*z,y(x,z) if callable(y) else y,z))
        # Sample the long crest itself so gingival convexity survives meshing.
        if angle in (0,180):
            for f in np.linspace(0,1,17)[1:-1]:
                x=cx+dx*(half-r)*(1-2*f)
                z=high if dz==1 else low
                if shape==1 and dz==1:
                    z-=1.02*((x-cx)/half)**2
                if shape==-1 and dz==-1:
                    z+=.16*((x-cx)/half)**2
                pts.append((x+shear*z,y(x,z) if callable(y) else y,z))
    return [tuple(head_frame @ Vector(p)) for p in pts]

right=pad()
# Underbody terminates inside the contoured pad, leaving its underside intact.
core=loft('Tapered pedestal',[
    ring(0,8.75,-8.9,8.8,1.9,lambda x,z:basal(x+shear*z,z)+.72),
    ring(0,8.85,-9.0,8.9,1.8,1.05),
    ring(0,9.55,-7.7,7.8,1.0,4.45),
    ring(0,9.45,-7.55,7.65,.9,4.8)])
unite(right,core)
for side in (-1,1):
    cx=6.15*side
    for sign in (-1,1):
        rings=[]
        for y,half,inner,outer,r in [(4.31,3.70,2.62,7.35,.48),(5.40,3.82,2.62,8.10,.52),
                                     (6.86,4.12,2.62,10.95,.64),(7.48,4.28,2.62,11.75,.69),
                                     (8.70,4.28,2.62,11.75,.69),(9.13,4.12,2.78,11.58,.68),
                                     (9.31,3.86,3.02,11.30,.67)]:
            low,high=(inner,outer) if sign==1 else (-outer,-inner)
            rings.append(ring(cx,half,low,high,r,y,sign))
        unite(right,loft('Tie wing',rings))

# Restrained canine gingival-distal post/button hook.
# It is deliberately compact so the bracket still reads like the approved twin family.
def add_uv_sphere(name, loc, scale):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=loc)
    o=bpy.context.object
    o.name=name
    o.scale=scale
    activate(o)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return o

hook_x = 8.65 + (shear-.061)*9.85
hook_y = 8.20
hook_z0 = 9.85
stem_length = 6.2
stem_radius = .84
button_radius = 1.52
button_height = .54
# Small blended root so the post does not look glued onto the wing.
root=add_uv_sphere('Canine hook root',(hook_x,hook_y,hook_z0+.25),(1.05,.95,.78))
root.matrix_world=head_frame @ root.matrix_world
unite(right,root)

bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=stem_radius, depth=stem_length, location=(hook_x,hook_y,hook_z0+stem_length/2))
stem=bpy.context.object
stem.name='Canine hook stem'
stem.matrix_world=head_frame @ stem.matrix_world
unite(right,stem)

button=add_uv_sphere('Canine hook button',(hook_x,hook_y,hook_z0+stem_length+.30),(button_radius,button_radius,button_height))
button.matrix_world=head_frame @ button.matrix_world
unite(right,button)

# The sampled stem and button share meridians. Weld coincident Boolean
# intersections at their seam before triangulation and GLB export.
bm=bmesh.new()
bm.from_mesh(right.data)
head_inverse=head_frame.inverted()
seam=[v for v in bm.verts if abs((head_inverse @ v.co).z-hook_z0-stem_length)<.35]
bmesh.ops.remove_doubles(bm, verts=seam, dist=0.00001)
bm.to_mesh(right.data)
bm.free()
right.data.update()

reference=d2/'D2R2_incisal_contour/BracketMotion_Twin_HookRight_D2R2.glb'
def load(f):
    bpy.ops.import_scene.gltf(filepath=str(f))
    return next(o for o in bpy.context.selected_objects if o.type=='MESH')
sample=load(reference)
right.data.materials.clear()
right.data.materials.append(sample.active_material)
for poly in right.data.polygons:
    poly.material_index=0
bpy.data.objects.remove(sample,do_unlink=True)
# Angle-based shading keeps the slot lips crisp and blends round edges.
activate(right)
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(32))
for poly in right.data.polygons:
    if poly.normal.y > .99999 and poly.center.y > 4.7:
        poly.use_smooth=False
right.name='Canine patient Right D2R3A-R3'
left=right.copy()
left.data=right.data.copy()
bpy.context.collection.objects.link(left)
left.data.transform(Matrix.Diagonal((-1,1,1,1)))
left.data.flip_normals()
left.name='Canine patient Left D2R3A-R3'
def coords(o):
    a=np.empty(len(o.data.vertices)*3,np.float32)
    o.data.vertices.foreach_get('co',a)
    return a.reshape(-1,3)
def hit(o,x,y,z,d):
    ok,p,_,_=o.ray_cast((x,y,z),d)
    assert ok,(x,y,z,d)
    return p
qa['variants']={}
for hand,o in [('Right',right),('Left',left)]:
    activate(o)
    bpy.context.view_layer.update()
    bm=bmesh.new()
    bm.from_mesh(o.data)
    non=sum(not e.is_manifold for e in bm.edges)
    winding=sum(not e.is_contiguous for e in bm.edges)
    loose=sum(not v.link_faces for v in bm.verts)
    seen=set()
    stack=[bm.verts[:][0]]
    while stack:
        v=stack.pop()
        if v in seen: continue
        seen.add(v)
        stack.extend(e.other_vert(v) for e in v.link_edges if e.other_vert(v) not in seen)
    assert len(seen)==len(bm.verts) and not(non or winding or loose)
    bm.free()
    o.data.calc_loop_triangles()
    areas=[t.area for t in o.data.loop_triangles]
    assert min(areas)>0
    f=out/f'Canine_{hand}.glb'
    bpy.ops.export_scene.gltf(filepath=str(f),export_format='GLB',use_selection=True)
    copy=load(f)
    copy.data.calc_loop_triangles()
    assert copy.active_material and copy.active_material.name.startswith("BracketMotion_Satin_Steel")
    qa["steel"]=dict(metallic=copy.active_material.node_tree.nodes.get("Principled BSDF").inputs["Metallic"].default_value,
                     roughness=copy.active_material.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value)
    assert min(t.area for t in copy.data.loop_triangles)>0
    assert len(areas)==len(copy.data.loop_triangles)
    assert set(map(tuple,coords(o)))==set(map(tuple,coords(copy)))
    assert np.allclose(np.array(copy.matrix_world),np.eye(4))
    bpy.data.objects.remove(copy,do_unlink=True)
    qa['variants'][hand]=dict(triangles=len(areas),min_triangle_area=min(areas),nonmanifold_edges=non,
        winding_errors=winding,loose_vertices=loose,connected_shells=1,round_trip_positions_triangles_identity=True,
        sha256=hashlib.sha256(f.read_bytes()).hexdigest())
assert np.array_equal(coords(left),coords(right)*[-1,1,1])
# Measure off the side wall away from the hook, at equal depth on opposite wings.
p0=hit(right,-30,8,-8,(1,0,0))
p1=hit(right,-30,8,8,(1,0,0))
# Find the true slot midline between its two lips at both twin posts.
slot=[]
for x in (-6,6):
    z_mid=sum(hit(right,x,8,0,(0,0,s)).z for s in (-1,1))/2
    slot.append(hit(right,x,30,z_mid,(0,-1,0)))
wall=p1-p0
slotdir=slot[1]-slot[0]
qa['tip']=dict(wall_points=[list(p0),list(p1)],slot_floor_points=[list(p) for p in slot],
    wall_to_slot_degrees=math.degrees(wall.angle(slotdir)),departure_from_square_deg=90-math.degrees(wall.angle(slotdir)))
assert 5 <= qa['tip']['departure_from_square_deg'] <= 6
qa['hook_local_dimensions']=dict(stem_length=stem_length,stem_diameter=2*stem_radius,button_diameter=2*button_radius)
qa['pad_land_sag_local']={'at_x_plus_minus_9_z0':basal(0,0)-basal(9,0),'at_z_plus_minus_12_mean_x0':basal(0,0)-(basal(0,12)+basal(0,-12))/2}
qa['floor_to_pad_land_depth_at_x0']={str(z):4.8-basal(0,z) for z in [-10,0,10]}
qa['slot_clearance_local_at_y8']=abs(hit(right,5.8,8,0,(0,0,1)).z-hit(right,5.8,8,0,(0,0,-1)).z)

def aim(o,p):
    o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def render(sc,path,w=760,h=760):
    sc.render.engine='CYCLES'
    sc.cycles.samples=16
    sc.cycles.use_denoising=True
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.filepath=str(out/(path+'.png'))
    bpy.ops.render.render(write_still=True)
sc=bpy.context.scene
sc.world=bpy.data.worlds.new('Studio')
sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.28,.32,.39,1)
for pos,w,size in [((16,40,44),52000,38),((-37,31,5),30000,28),((18,-32,37),53000,32),((-30,-32,-13),19000,25)]:
    bpy.ops.object.light_add(type='AREA',location=pos)
    o=bpy.context.object
    o.data.energy=w
    o.data.size=size
    aim(o,(0,0,0))
bpy.ops.object.camera_add()
cam=bpy.context.object
sc.camera=cam
cam.data.type='ORTHO'
cam.data.clip_end=300
def camera(vec,scale):
    cam.location=Vector((0,2,2))+Vector(vec).normalized()*88
    aim(cam,(0,2,2))
    cam.data.ortho_scale=scale
camera((.52,1,.25),76)
left.location.x=-16
right.location.x=16
activate(right)
bpy.data.texts.load(str(script_path))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Canine_Master.blend'))
left.hide_render=True
right.location.x=0
for name,vec in [('Front',(0,1,0)),('Oblique',(.54,1,.27)),('Distal_profile',(1,.025,.01)),('Bonding_base',(.53,-1,.35))]:
    camera(vec,39)
    render(sc,name)
old=load(comparison_path)
camera((0,1,0),68)
old.location.x=16
right.location.x=-16
render(sc,'Comparison_left_R2_right_R3',960,600)

bpy.ops.wm.open_mainfile(filepath=str(proof/ref['scene']),load_ui=False,use_scripts=False)
sc=bpy.context.scene
o=bpy.data.objects[ref['variant']]
new=load(out/'Canine_Right.glb')
o.data=new.data
o.name='Canine Right D2R3A-R3'
bpy.data.objects.remove(new,do_unlink=True)
bpy.context.view_layer.update()
tooth=bpy.data.objects['upper-right-canine']
facial=Vector(ref['frame']['facial'])
inverse=tooth.matrix_world.inverted()
def gaps():
    vals=[]
    missed=0
    for x in np.arange(-12.0,12.01,.3):
        for z in np.arange(-13.4,13.41,.3):
            ok,p,_,_=o.ray_cast((x,-30,z),(0,1,0))
            if not ok or p.y>basal(x,z)+.42: continue
            assert p.y>=basal(x,z)-.005, (x,z,p.y,basal(x,z))
            world=o.matrix_world@p
            ok,e,_,_=tooth.ray_cast(inverse@(world+10*facial),inverse.to_3x3()@(-facial))
            if ok: vals.append((world-tooth.matrix_world@e).dot(facial))
            else: missed+=1
    assert not missed
    return np.array(vals)
baseline=json.loads((comparison_path.parent/'QA.json').read_text())
o.matrix_world=Matrix(baseline['proof']['world_matrix'])
bpy.context.view_layer.update()
after=gaps()
assert len(after)==baseline['proof']['samples']
assert min(after)>=0 and sum(abs(after)<=.1)>=baseline['proof']['within_abs_010']
shift=0.0
before=after
slot=o.matrix_world@Vector((0,4.8,0))
delta=slot-Vector(ref['slot_world'])
tip=coords(o)[np.argmax(coords(o)[:,2])]
hook=o.matrix_world@Vector(tip)-slot
proj=lambda d:{k:d.dot(Vector(ref['frame'][k])) for k in ('distal','facial','gingival')}
qa['proof']=dict(case_sha256=ref['case_sha256'],units=ref['units'],method='Uniform 0.3 local XZ grid, first hit within bonding-surface relief envelope, signed pad minus enamel along D5B crown facial axis. R2 seated pose reused.',samples=len(after),
    preseat_min_median_max=np.percentile(before,[0,50,100]).tolist(),facial_translation=shift,
    min_p05_median_p95_max=np.percentile(after,[0,5,50,95,100]).tolist(),within_abs_010=int(sum(abs(after)<=.1)),penetrating=int(sum(after<0)),
    wing_reference_to_D5B_long_axis_deg=math.degrees((o.matrix_world.to_3x3()@wall).angle(Matrix(ref['matrix_world_rows']).to_3x3()@Vector((0,0,1)))),slot_world=list(slot),target_offset=proj(delta),hook_minus_slot=proj(hook),world_matrix=[list(r) for r in o.matrix_world],
    slot_to_arch_deg=math.degrees((o.matrix_world.to_3x3()@slotdir).angle(Vector(ref['frame']['distal']))))
assert max(abs(proj(delta)[k]) for k in ('distal','gingival'))<.00001
assert min(proj(hook)[k] for k in ('distal','gingival'))>0
(out/'QA.json').write_text(json.dumps(qa,indent=2))
sc.timeline_markers.clear()
sc.camera=bpy.data.objects['01 Facial']
bpy.ops.wm.save_as_mainfile(filepath=str(out/'FDI13_Proof.blend'))
for i,view in enumerate(ref['views']):
    sc.camera=bpy.data.objects[view['camera']]
    render(sc,'FDI13_'+['Facial','Oblique','Occlusal','Profile'][i],760,640)










