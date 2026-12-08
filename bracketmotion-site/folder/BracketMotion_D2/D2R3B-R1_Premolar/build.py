"""Build D2R3B-R1 with Blender 5.3: blender -b -t 4 --factory-startup --python-exit-code 1 --python build.py"""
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
    out = Path(r'D:\Business\BracketMotion\BracketMotion\BracketMotion_D2\D2R3B-R1_Premolar')
d2 = out.parent
d3 = d2.parent / 'BracketMotion_D3'
case = d3 / 'NEW-photo-fit-case1.glb'
previous = d2 / 'D2R3B_Premolar'
source = previous / 'Premolar_Master.blend'
ref = json.loads((d3/'D5B_FDI13'/'FDI13_Placement.json').read_text(encoding='utf-8-sig'))
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
assert sha(case) == ref['case_sha256']
qa = dict(gate='D2R3B-R1 / founder review pending', case_sha256=sha(case), body_source_sha256=sha(source),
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

original = native(source, 'Common premolar patient right')
prior = json.loads((previous/'QA.json').read_text())
right = original.copy()
right.data = original.data.copy()
sc.collection.objects.link(right)
right.name = 'Common premolar R1 patient right'
qa['diagnosis'] = ('Inherited paired bridge recess in the D2R2 casting. '
    'D2R3B vertex relaxation distorts its bevel corners. The defect is present '
    'in ray intersections before triangulation and export. The baseline build had zero boundary edges to fill.')
qa['bridge'] = {}
width, low, high = 1.45, 3.13, 6.78
bm = bmesh.new()
bm.from_mesh(right.data)

def repair(sign):
    def near(f):
        xs = [v.co.x for v in f.verts]
        zs = [sign*v.co.z for v in f.verts]
        return (min(v.co.y for v in f.verts)>5.5 and min(xs)<width+.0001
                and max(xs)>-width-.0001 and max(zs)>low-.0001 and min(zs)<high+.0001)

    # Split only intersected facets. All exterior fragments retain their
    # original surface. The true slot lips and floor lie below this window.
    for axis, offset in [(0,-width),(0,width),(2,sign*low),(2,sign*high)]:
        fs = [f for f in bm.faces if near(f)]
        geom = set(fs)
        for f in fs:
            geom.update(f.edges)
            geom.update(f.verts)
        point, normal = [0,0,0], [0,0,0]
        point[axis], normal[axis] = offset, 1
        bmesh.ops.bisect_plane(bm,geom=list(geom),dist=1e-6,plane_co=point,plane_no=normal)
    fs = [f for f in bm.faces if min(v.co.y for v in f.verts)>5.5
          and abs(f.calc_center_median().x)<width-1e-6
          and low+1e-6<sign*f.calc_center_median().z<high-1e-6]
    bmesh.ops.delete(bm,geom=fs,context='FACES')
    rim = {v for e in bm.edges if e.is_boundary for v in e.verts}
    lower = sorted((v for v in rim if abs(sign*v.co.z-low)<1e-5),key=lambda v:v.co.x)
    upper = sorted((v for v in rim if abs(sign*v.co.z-high)<1e-5),key=lambda v:v.co.x)
    xs = sorted({round(v.co.x,5) for v in lower+upper})
    # Register the two boundary chains at the same X stations. This splits
    # boundary edges on their existing straight lines, without moving them.
    def register(chain):
        for x in xs:
            if min(abs(x-v.co.x) for v in chain)<1e-5:
                continue
            i = next(i for i in range(len(chain)-1) if chain[i].co.x<x<chain[i+1].co.x)
            a,b = chain[i:i+2]
            _,v = bmesh.utils.edge_split(bm.edges.get((a,b)),a,(x-a.co.x)/(b.co.x-a.co.x))
            chain.insert(i+1,v)
        return chain
    register(lower)
    register(upper)
    cols = []
    for i,x in enumerate(xs):
        if i in (0,len(xs)-1):
            col = sorted((v for v in rim if abs(v.co.x-x)<1e-5),
                         key=lambda v:sign*v.co.z+v.co.y)
        else:
            # Sweep the rounded shoulders and planar lands of the intact
            # section across the seam. Follow the existing crown on the top land.
            top=upper[i].co.y
            profile=[(5.952,3.431),(5.954,3.441),(5.960,3.450),
                     (5.970,3.456),(5.981,3.458),(8.227,3.458),
                     (8.238,3.460),(8.247,3.466),(8.254,3.475),(8.256,3.485),
                     (8.256,5.433),(8.258,5.443),(8.264,5.452),
                     (8.274,5.458),(8.285,5.460),(top-.029,5.460),
                     (top-.018,5.462),(top-.009,5.468),(top-.002,5.477),(top,5.487)]
            col=[lower[i]]+[bm.verts.new((x,y,sign*z)) for y,z in profile]+[upper[i]]
        # Add matching transverse support rows at both edges of each planar
        # land. They stop a corner bevel from triangulating diagonally across
        # the full height of a neighboring land.
        for z in [3.49,3.51,3.56,3.80,4.30,4.85,5.28,5.38,5.415,5.49,5.51,5.64,6.70]:
            for j,(a,b) in enumerate(zip(col,col[1:])):
                za,zb=sign*a.co.z,sign*b.co.z
                if za+1e-5<z<zb-1e-5:
                    t=(z-za)/(zb-za)
                    if i in (0,len(xs)-1):
                        _,v=bmesh.utils.edge_split(bm.edges.get((a,b)),a,t)
                    else:
                        v=bm.verts.new(a.co.lerp(b.co,t))
                    col.insert(j+1,v)
                    break
        cols.append(col)
    # Zipper neighboring sections in increasing developed-profile order.
    # Match like points on stepped sections, including their vertical walls.
    def along(v):
        # Register the crown bevel by its local swept height so the change
        # in crown camber does not skew connectivity across its fillet.
        top=np.interp(v.co.x,[p.co.x for p in upper],[p.co.y for p in upper])
        weight=np.clip((v.co.y-8.30)/.9,0,1)
        return v.co.y+sign*v.co.z-(top-9.39)*weight
    for a,b in zip(cols,cols[1:]):
        i=j=0
        while i+1<len(a) or j+1<len(b):
            if j+1==len(b) or (i+1<len(a) and along(a[i+1])<=along(b[j+1])):
                tri=(a[i],a[i+1],b[j])
                i+=1
            else:
                tri=(a[i],b[j+1],b[j])
                j+=1
            face=bm.faces.new(tri if sign==1 else tri[::-1])
            face.smooth=True
    assert not any(e.is_boundary for e in bm.edges)
for sign in (1,-1):
    repair(sign)
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
bm.to_mesh(right.data)
bm.free()
right.data.update()
bpy.context.view_layer.update()
left=right.copy()
left.data=right.data.copy()
sc.collection.objects.link(left)
left.name='Common premolar R1 patient left'
left.data.transform(Matrix.Diagonal((-1,1,1,1)))
left.data.flip_normals()
assert np.array_equal(xyz(left),xyz(right)*[-1,1,1])
for sign in (-1,1):
    # Sweep both levels of the formerly discontinuous bridge across the seam.
    samples=[]
    for z,level in [(3.95,8.256),(4.5,8.256),(5.08,8.256),(5.75,9.408),(6.15,9.408)]:
        for obj in (right,left):
            vals=[hit(obj,(x,30,sign*z),(0,-1,0)).y for x in np.linspace(-1.4,1.4,101)]
            assert max(abs(y-level) for y in vals)<.025,(z,min(vals),max(vals))
        samples.append(dict(abs_z=z,before_center=hit(original,(0,30,sign*z),(0,-1,0)).y,
                            after_center=hit(right,(0,30,sign*z),(0,-1,0)).y))
    qa['bridge'][str(sign)]=samples
def triangles(obj):
    obj.data.calc_loop_triangles()
    return [tuple(t.vertices) for t in obj.data.loop_triangles]
def signature(obj):
    points=list(map(tuple,xyz(obj)))
    return Counter(min(t,t[1:]+t[:1],t[2:]+t[:2]) for ids in triangles(obj)
                   for t in [tuple(points[i] for i in ids)])
# Compare surviving oriented triangles exactly. For cut triangles, check the
# old and new surfaces in both directions outside the two repair windows.
def tree_for(obj):
    return BVHTree.FromPolygons([v.co for v in obj.data.vertices],triangles(obj),all_triangles=True)
def check_exterior(before,after):
    delta=signature(before)-signature(after)
    # Double precision projection avoids cancellation in Blender nearest-point
    # tests on the long, narrow bevel triangles of this casting.
    tris=np.array(list((signature(after)-signature(before)).keys()),dtype=float)
    lower=tris.min(1)-.00001
    upper=tris.max(1)+.00001
    def distance(point):
        u=np.array(point)
        candidates=tris[np.all((lower<=u)&(upper>=u),axis=1)]
        if not len(candidates):
            return float('inf')
        a,b,c=candidates.transpose(1,0,2)
        ab,ac=b-a,c-a
        normal=np.cross(ab,ac)
        norm2=(normal*normal).sum(1)
        t=(np.cross(u-a,ac)*normal).sum(1)/norm2
        s=(np.cross(ab,u-a)*normal).sum(1)/norm2
        inside=(t>=0)&(s>=0)&(s+t<=1)
        ds=[np.abs(((u-a)*normal).sum(1)[inside])/np.sqrt(norm2[inside])]
        for p,q in [(a,b),(b,c),(c,a)]:
            e=q-p
            k=np.clip(((u-p)*e).sum(1)/(e*e).sum(1),0,1)
            ds.append(np.linalg.norm(p+k[:,None]*e-u,axis=1))
        return float(np.concatenate(ds).min())
    worst=0
    for tri in delta:
        p,q,r=map(Vector,tri)
        for i in range(13):
            for j in range(13-i):
                v=p+(q-p)*(i/12)+(r-p)*(j/12)
                if abs(v.x)<=width+.00002 and low-.00002<=abs(v.z)<=high+.00002 and v.y>=5.5:
                    continue
                dist=distance(v)
                if dist>worst: worst=dist; worst_point=(list(v),tri)
    assert worst<.00003,(worst,worst_point)
    return dict(difference_triangles=sum(delta.values()),max_exterior_distance=worst)
qa['exterior']=[check_exterior(original,right),check_exterior(right,original)]
qa['identical_oriented_triangles']=sum((signature(original)&signature(right)).values())
assert np.array_equal(xyz(original).min(0),xyz(right).min(0))
assert np.array_equal(xyz(original).max(0),xyz(right).max(0))
# Every triangle reaching the archwire channel belongs to the original
# surface or a coplanar subdivision. Measure floor and lip positions as well.
slot_error=0
for x in np.linspace(-10.5,10.5,43):
    # The recessed bridge behind the tie wings is the repair site. Probe
    # the full-width working channel at the floor and the tie-wing walls
    # at the bearing stations through their full depth.
    rays=[((x,30,0),(0,-1,0))]
    for y in ([5.0,5.5,5.8] if abs(x)<2 else [5.0,5.5,5.8,6.5,7,8,9]):
        rays.extend([((x,y,0),(0,0,1)),((x,y,0),(0,0,-1))])
    for pos,direction in rays:
        for obj,baseline in [(right,original)]:
            h1=obj.ray_cast(pos,direction)
            h0=baseline.ray_cast(pos,direction)
            assert h0[0]==h1[0]
            if h1[0]: slot_error=max(slot_error,(h0[1]-h1[1]).length)
assert slot_error<.00001,slot_error
qa['max_slot_floor_lip_delta']=slot_error
qa['inherited_body_WHD']=prior['body_WHD']['premolar']
qa['inherited_hook']=prior['hook']
erase(original)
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
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Premolar_Master.blend'))
left.hide_render=True
right.location.x=0
for name,direction in [('Front',(0,1,0)),('Oblique',(.62,1,.32))]:
    camera((0,2,2),direction,36)
    render(name)
camera((0,8,0),(.13,1,.07),16.5)
render('Bridge_close',800,800)
erase(right)
erase(left)
objects=load_glb(case)
manifest=json.loads((d3/'NEW-photo-fit-case1-manifest.json').read_text())
teeth={int(t['fdi']):next(o for o in objects if o.name==t['node']) for t in manifest['teeth']}
for o in objects:
    o.hide_render=True
appliance,=load_glb(out/'Premolar_Right.glb')
def points(obj):
    return np.array([list(obj.matrix_world@v.co) for v in obj.data.vertices])
for number in (14,15):
    tooth=teeth[number]
    tooth.hide_render=False
    proof=prior['proof'][str(number)]
    mat=Matrix(proof['world_matrix'])
    appliance.matrix_world=mat
    bpy.context.view_layer.update()
    err=np.max(np.abs(np.array(mat)-np.array(appliance.matrix_world)))
    assert err<1e-7
    target=Vector(proof['enamel_target'])
    basis=mat.to_3x3()
    basis.normalize()
    for light,pos,power,size in lights:
        light.location=target+basis@pos*.30
        light.data.energy=power*.09
        light.data.size=size*.3
        aim(light,target)
    chord=Vector(points(teeth[number+1]).mean(0)-points(teeth[number-1]).mean(0))
    chord.z=0
    facial=Vector((0,0,1)).cross(chord.normalized())
    crown=points(tooth)
    center=Vector(crown.mean(0))
    center.z=(crown[:,2].min()+crown[:,2].max())/2
    camera(center,facial,13.5)
    render(f'FDI{number}_Facial',700,620)
    tooth.hide_render=True
    qa['proof'][number]=dict(world_matrix=[list(r) for r in appliance.matrix_world],max_matrix_delta=float(err),
                             export_sha256=qa['exports']['Right']['sha256'])
(out/'QA.json').write_text(json.dumps(qa,indent=2)+'\n')





