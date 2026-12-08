"""Build D2R3B with Blender 5.3: blender -b -t 4 --factory-startup --python-exit-code 1 --python build.py"""
from pathlib import Path
import hashlib
import json
import math
from collections import Counter
import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

out = Path(__file__).resolve().parent
if not (out / 'build.py').is_file():
    out = Path(r'D:\Business\BracketMotion\BracketMotion\BracketMotion_D2\D2R3B_Premolar')
d2 = out.parent
d3 = d2.parent / 'BracketMotion_D3'
case = d3 / 'NEW-photo-fit-case1.glb'
r7 = d2 / 'D2R3A-R7_Canine'
source = d2 / 'D2R2_incisal_contour' / 'BracketMotion_D2R2_Master.blend'
ref = json.loads((d3/'D5B_FDI13'/'FDI13_Placement.json').read_text(encoding='utf-8-sig'))
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
assert sha(case) == ref['case_sha256']
qa = dict(gate='D2R3B / founder review pending', case_sha256=sha(case), body_source_sha256=sha(source),
          units='Body and hook in bracket-local units. Seating in uncalibrated case units.', proof={}, exports={})
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
sc = bpy.context.scene

def native(path, name):
    with bpy.data.libraries.load(str(path)) as (_, dst):
        dst.objects = [name]
    obj = dst.objects[0]
    sc.collection.objects.link(obj)
    obj.matrix_world = Matrix.Identity(4)
    bpy.context.view_layer.update()
    return obj

def active(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

def xyz(obj):
    return np.array([v.co[:] for v in obj.data.vertices])

def hit(obj, p, d):
    ok, q, _, _ = obj.ray_cast(p, d)
    assert ok, (obj.name, p, d)
    return q

def load_glb(path):
    bpy.ops.import_scene.gltf(filepath=str(path))
    return [o for o in bpy.context.selected_objects if o.type=='MESH']

def erase(obj):
    bpy.data.objects.remove(obj, do_unlink=True)

right = native(source, 'BM_Twin_Standard_D2R2')
right.name = 'Common premolar patient right'
# Turn the incisor local frame to gingival-up. Maintain material and original
# slot floor, wings, base relief and undercuts as one connected casting.
right.data.transform(Matrix.Diagonal((-.91,.96,-.91,1)))
right.data.update()
bpy.context.view_layer.update()
# Relax the four sub-unit folded corners of the native central bridge.
bridge=bmesh.new()
bridge.from_mesh(right.data)
corners=[v for v in bridge.verts if abs(v.co.x)<1.1 and 3.3<abs(v.co.z)<5.6 and 8.24<v.co.y<8.35]
for _ in range(4):
    bmesh.ops.smooth_vert(bridge,verts=corners,factor=.32,use_axis_x=True,use_axis_y=True,use_axis_z=True)
bridge.to_mesh(right.data)
bridge.free()
right.data.update()
# Common shallow compound camber for the entire premolar family. Fade the
# deformation through the pedestal so the slot and wing references stay square.
for v in right.data.vertices:
    x,y,z=v.co
    weight=max(0,min(1,(3-y)/4))
    # Reduce the incisor pad's raised perimeter and retention relief, then
    # blend in the shared transverse and vertical premolar curvature.
    common=-1.40+.24*y-.0170*x*x-.0048*z*z+.0019*x*z-.007*z
    v.co.y += weight*(common-y)
right.data.update()
right.data.name='Premolar right casting'
for key in list(right.keys()):
    del right[key]
right['family']='Common premolar D2R3B'
body = xyz(right)
canine = native(r7/'Canine_Master.blend', 'Canine patient Right D2R3A-R7')
can = xyz(canine)
# The canine pad sets the occlusogingival body bounds. Cut above the pad
# only on the hook side, keeping the complete base and all other wings.
can_body = can[(can[:,2]<12.0) | (can[:,1]<3) | (can[:,0]<0)]
extent = lambda points: np.ptp(points,axis=0)[[0,2,1]]
qa['body_WHD'] = dict(premolar=extent(body).tolist(), canine=extent(can_body).tolist(),
                       percent_change=((extent(body)/extent(can_body)-1)*100).tolist())
canine.hide_render = True
canine.hide_set(True)
# Match the R7 free shaft, short underside flare and convex elliptical button.
# The first ring starts inside the wing; the collar emerges from its deck.
cx, cy = 8.0, 7.9
deck = hit(right,(cx,cy,30),(0,0,-1)).z
rings = [(-1.2,1.48,1.42),(.12,1.35,1.31),(.38,1.22,1.21),(.55,1.18,1.18),(4.62,1.18,1.18)]
for u in np.linspace(.1,1,10):
    f = 1-(1-u)**2.2
    rings.append((4.62+.46*u**.78,1.18+1.16*f,1.18+.84*f))
for t in np.linspace(0,math.pi/2,17)[1:-1]:
    rings.append((5.08+1.58*math.sin(t),2.34*math.cos(t),2.02*math.cos(t)))
n = 64
verts = [(cx+rx*math.cos(2*math.pi*i/n),cy+ry*math.sin(2*math.pi*i/n),deck+h)
         for h,rx,ry in rings for i in range(n)]
faces = [list(reversed(range(n)))]
for k in range(len(rings)-1):
    for i in range(n):
        a=k*n+i
        b=k*n+(i+1)%n
        faces.append((a,b,b+n,a+n))
top = len(verts)
verts.append((cx,cy,deck+6.66))
for i in range(n):
    faces.append((top-n+i,top-n+(i+1)%n,top))
mesh=bpy.data.meshes.new('Post with button')
mesh.from_pydata(verts,[],faces)
mesh.update()
for p in mesh.polygons:
    p.use_smooth=True
post=bpy.data.objects.new('Hook casting tool',mesh)
sc.collection.objects.link(post)
active(right)
tri=right.modifiers.new('Resolve body surfaces','TRIANGULATE')
tri.quad_method='FIXED'
bpy.ops.object.modifier_apply(modifier=tri.name)
mod=right.modifiers.new('Integrated distal hook','BOOLEAN')
mod.object=post
mod.operation='UNION'
mod.solver='EXACT'

bpy.ops.object.modifier_apply(modifier=mod.name)
erase(post)
# Triangulate once so handed exports have corresponding physical surfaces.
mod=right.modifiers.new('Casting triangles','TRIANGULATE')
bpy.ops.object.modifier_apply(modifier=mod.name)
# D2R2 contains coincident bridge vertices at the triangulated seams.
bm=bmesh.new()
bm.from_mesh(right.data)
bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00002)
boundary=[e for e in bm.edges if e.is_boundary]
if boundary:
    bmesh.ops.holes_fill(bm,edges=boundary,sides=3)
bm.to_mesh(right.data)
bm.free()
right.data.update()
left=right.copy()
left.data=right.data.copy()
left.data.name='Premolar left casting'
sc.collection.objects.link(left)
left.name='Common premolar patient left'
left.data.transform(Matrix.Diagonal((-1,1,1,1)))
left.data.flip_normals()
bpy.context.view_layer.update()
wall = hit(right,(-30,7,7),(1,0,0))-hit(right,(-30,7,-7),(1,0,0))
def floor(x):
    z=sum(hit(right,(x,7,0),(0,0,s)).z for s in [-1,1])/2
    return hit(right,(x,30,z),(0,-1,0))
slotdir=(floor(6)-floor(-6)).normalized()
slot=(floor(6)+floor(-6))/2
def degrees(a,b):
    return math.degrees(math.atan2(a.cross(b).length,a.dot(b)))
qa['wall_departure_deg']=abs(90-degrees(wall,slotdir))
assert qa['wall_departure_deg']<.1
def stem_section(h):
    p=Vector((cx,cy,deck+h))
    x=Vector((1,0,0))
    a,b=hit(right,p+4*x,-x),hit(right,p-4*x,x)
    return (a+b)/2,(a-b).length
a,dia=stem_section(1)
b,_=stem_section(4.5)
cap=xyz(right)
cap=cap[cap[:,2]>deck+4.61]
qa['hook']=dict(straight_shaft_diameter=dia,cylindrical_length=4.07,deck_to_apex=float(cap[:,2].max()-deck),
                cap_width_depth_height=np.ptp(cap,axis=0).tolist(),shaft_to_slot_deg=degrees(b-a,slotdir),
                axis=list((b-a).normalized()),right_anchor=[cx,cy,deck],left_anchor=[-cx,cy,deck])
assert abs(qa['hook']['shaft_to_slot_deg']-90)<.01
assert np.allclose(xyz(right)*[-1,1,1],xyz(left))
def triangles(obj):
    obj.data.calc_loop_triangles()
    return [tuple(t.vertices) for t in obj.data.loop_triangles]
def signature(obj):
    points=list(map(tuple,xyz(obj)))
    return Counter(min(t,t[1:]+t[:1],t[2:]+t[:2]) for ids in triangles(obj)
                   for t in [tuple(points[i] for i in ids)])
for obj,hand in ((right,'Right'),(left,'Left')):
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    bad=[(e.verts[0].co[:],len(e.link_faces)) for e in bm.edges if not(e.is_manifold and e.is_contiguous)]
    assert not bad,(hand,len(bad),bad[:5])
    seen=set()
    stack=[bm.verts[:][0]]
    while stack:
        v=stack.pop()
        if v not in seen:
            seen.add(v)
            stack.extend(e.other_vert(v) for e in v.link_edges)
    assert len(seen)==len(bm.verts)
    bm.free()
    tris=triangles(obj)
    tree=BVHTree.FromPolygons([v.co for v in obj.data.vertices],tris,all_triangles=True)
    crosses=sum(i<j and set(tris[i]).isdisjoint(tris[j]) for i,j in tree.overlap(tree))
    min_area=min(t.area for t in obj.data.loop_triangles)
    failpts=[[[obj.data.vertices[k].co[:] for k in tris[h]] for h in (i,j)] for i,j in tree.overlap(tree) if i<j and set(tris[i]).isdisjoint(tris[j])]
    assert min_area>0 and crosses==0,(min_area,crosses,failpts[:1])
    path=out/f'Premolar_{hand}.glb'
    active(obj)
    bpy.ops.export_scene.gltf(filepath=str(path),use_selection=True,export_format='GLB',export_extras=False)
    restored,=load_glb(path)
    assert signature(restored)==signature(obj)
    assert np.allclose(np.array(restored.matrix_world),np.eye(4))
    steel=restored.active_material
    assert steel.name.startswith('BracketMotion_Satin_Steel')
    erase(restored)
    qa['exports'][hand]=dict(sha256=sha(path),triangles=len(tris),connected_shells=1,nonmanifold=0,
                             winding_errors=0,loose_vertices=0,nonadjacent_crossings=crosses,min_area=min_area,
                             roundtrip_oriented_triangles=True,material=steel.name)

def aim(o,pt):
    o.rotation_euler=(Vector(pt)-o.location).to_track_quat('-Z','Y').to_euler()
sc.world=bpy.data.worlds.new('Studio')
sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.085,.105,.135,1)
lights=[]
for pos,power,size in [((15,39,44),52000,38),((-37,31,5),30000,28),((18,-32,37),53000,32),((-30,-32,-13),19000,25)]:
    bpy.ops.object.light_add(type='AREA',location=pos)
    light=bpy.context.object
    light.data.energy=power
    light.data.size=size
    aim(light,(0,0,0))
    lights.append((light,Vector(pos),power,size))
bpy.ops.object.camera_add()
cam=bpy.context.object
sc.camera=cam
cam.data.type='ORTHO'
cam.data.clip_end=300
sc.render.engine='CYCLES'
sc.cycles.samples=12
sc.cycles.use_denoising=True
sc.render.resolution_percentage=100
def camera(center,direction,span):
    cam.location=Vector(center)+Vector(direction).normalized()*70
    aim(cam,center)
    cam.data.ortho_scale=span
def render(name,w=640,h=640):
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
left.location.x=-16
right.location.x=16
camera((0,2,2),(.26,1,.16),68)
active(right)
bpy.data.texts.load(str(out/'build.py'))
# Keep the frozen reference out of the editable master.
sc.collection.objects.unlink(canine)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Premolar_Master.blend'))
left.hide_render=True
right.location.x=0
for name,direction in [('Front',(0,1,0)),('Oblique',(.62,1,.32)),('Profile',(1,.07,.04)),('Bonding_base',(0,-1,0))]:
    camera((0,2,2),direction,36)
    render(name)
sc.collection.objects.link(canine)
canine.hide_render=False
canine.location.x=16
right.location.x=-16
camera((0,2,2),(0,1,0),64)
render('Comparison_left_R7_right_premolar',1000,600)
erase(canine)
erase(right)
erase(left)

# Both proofs load the very same exported right mesh. Neighbor crowns contribute
# centroids to the frame only. One crown and one shared bracket are shown at a time.
objects=load_glb(case)
manifest=json.loads((d3/'NEW-photo-fit-case1-manifest.json').read_text())
teeth={int(t['fdi']):next(o for o in objects if o.name==t['node']) for t in manifest['teeth']}
for o in objects:
    o.hide_render=True
appliance,=load_glb(out/'Premolar_Right.glb')
scale=ref['scale']
def world_points(obj):
    return np.array([list(obj.matrix_world@v.co) for v in obj.data.vertices])
def enamel(tooth,p,facial):
    inv=tooth.matrix_world.inverted()
    return tooth.matrix_world@hit(tooth,inv@(p+20*facial),inv.to_3x3()@(-facial))
def grid():
    rows=[]
    for x in np.arange(-12,12.01,.3):
        for z in np.arange(-13,13.01,.3):
            ok,p,_,_=appliance.ray_cast((x,-30,z),(0,1,0))
            if ok and p.y<0:
                rows.append(p.copy())
    return rows
pad=grid()
for number in (14,15):
    tooth=teeth[number]
    tooth.hide_render=False
    crown=world_points(tooth)
    distal=Vector(world_points(teeth[number+1]).mean(0)-world_points(teeth[number-1]).mean(0))
    distal.z=0
    distal.normalize()
    up=Vector((0,0,1))
    facial=up.cross(distal)
    # Mid-height mesiodistal silhouette midpoint defines facial axis;
    # intersect the centered ray before evaluating a single pad gap.
    height=(crown[:,2].min()+crown[:,2].max())/2
    # Intersect actual edges at the chosen height (independent of vertex density).
    crossings=[]
    for e in tooth.data.edges:
        p,q=crown[list(e.vertices)]
        if min(p[2],q[2])<=height<max(p[2],q[2]):
            crossings.append(p+(q-p)*(height-p[2])/(q[2]-p[2]))
    along=np.array(crossings)@np.array(distal)
    center=float((along.min()+along.max())/2)
    seed=distal*center+up*height+facial*float(crown.mean(0)@np.array(facial))
    target=enamel(tooth,seed,facial)
    # Choose a seating pitch around the arch tangent using centered enamel
    # samples. Slot direction and target center stay fixed.
    slope=(enamel(tooth,target+.8*up,facial)-enamel(tooth,target-.8*up,facial)).dot(facial)/1.6
    ging=(up+slope*facial).normalized()
    # Use a restrained yaw to follow the local facial surface, pivoting at
    # the fixed target. Keep the neighbor chord as the independent arch reference.
    across=(enamel(tooth,target+.8*distal,facial)-enamel(tooth,target-.8*distal,facial)).dot(facial)/1.6
    arch=distal.copy()
    distal=(arch+max(-.07,min(.07,across))*facial).normalized()
    normal=ging.cross(distal).normalized()
    ging=distal.cross(normal).normalized()
    basis=Matrix((distal,normal,ging)).transposed()
    transform=(basis*scale).to_4x4()
    transform.translation=target-transform.to_3x3()@slot
    def distances(mat, points):
        result=[]
        for p in points:
            w=mat@p
            result.append((w-enamel(tooth,w,facial)).dot(facial))
        return np.array(result)
    rear=[Vector(p) for p in sorted({v.co[:] for v in appliance.data.vertices if v.co.y<0})]
    unseated=min(distances(transform,pad).min(),distances(transform,rear).min())
    transform.translation+=facial*(.0002-float(unseated))
    appliance.matrix_world=transform
    bpy.context.view_layer.update()
    g=distances(appliance.matrix_world,pad)
    vertex_gaps=distances(appliance.matrix_world,rear)
    assert min(vertex_gaps)>=0
    delta=appliance.matrix_world@slot-target
    tip=appliance.matrix_world@Vector((cx,cy,deck+6.66))-appliance.matrix_world@slot
    qa['proof'][number]=dict(export_sha256=sha(out/'Premolar_Right.glb'), scale=scale,
        centering_method='Mid-height crown section mesiodistal silhouette midpoint, projected onto facial enamel along horizontal facial normal.',
        enamel_target=list(target),world_matrix=[list(r) for r in appliance.matrix_world],
        distal_center_error=delta.dot(arch),vertical_center_error=delta.dot(up),
        slot_to_arch_deg=degrees(appliance.matrix_world.to_3x3()@slotdir,arch),
        hook_distal_gingival=[tip.dot(arch),tip.dot(up)],samples=len(g),
        gap_method='0.3 local XZ grid, first base hit below Y=0, pad minus enamel along horizontal facial direction, includes retention relief.',
        min_p05_median_p95_max=np.percentile(g,[0,5,50,95,100]).tolist(),
        rear_vertices_checked=len(rear),rear_vertex_min=float(min(vertex_gaps)),within_010=int(sum(g<=.1)),penetrating=int(sum(g<0)))
    assert min(g)>=0 and max(abs(delta.dot(arch)),abs(delta.z))<1e-5 and min(tip.dot(distal),tip.z)>0
    for light,pos,power,size in lights:
        light.location=target+basis@pos*.30
        light.data.energy=power*.09
        light.data.size=size*.3
        aim(light,target)
    viewcenter=Vector(crown.mean(0))
    viewcenter.z=height
    for name,vec in [('Facial',facial),('Oblique',facial+.68*distal+.15*up),('Profile',distal+.08*facial)]:
        camera(viewcenter,vec,13.5)
        render(f'FDI{number}_{name}',700,620)
    tooth.hide_render=True
(out/'QA.json').write_text(json.dumps(qa,indent=2)+'\n')









