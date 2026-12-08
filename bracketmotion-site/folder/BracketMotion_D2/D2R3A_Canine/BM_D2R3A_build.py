"""Build the D2R3A canine family and its review evidence in Blender 5.3."""
import bpy
import bmesh
import hashlib
import json
import math
import sys
from pathlib import Path
from mathutils import Matrix, Vector
import numpy as np

root = Path("D:/Business/BracketMotion")
d2 = root / "BracketMotion_D2"
d5 = root / "BracketMotion_D3/D5B_FDI13"
out = Path(sys.argv[sys.argv.index("--")+1])
src = d2 / "D2R2_incisal_contour/BracketMotion_D2R2_Master.blend"
out.mkdir(exist_ok=True)
bpy.context.preferences.filepaths.save_version = 0

def smooth(t):
    t = min(1, max(0, t))
    return t*t*(3-2*t)

def deform(mesh):
    for v in mesh.vertices:
        x,y,z = v.co
        # Leave enamel-contact surface and slot floor unchanged. Gently narrow
        # the wing assembly and lengthen it beyond the slot lips.
        face = smooth((y-1.8)/3)
        v.co.x = x*(1-0.06*face)
        length = 1+0.055*face*smooth((abs(z)-3)/6)
        edge = face*smooth((abs(z)-9)/3)
        if z > 0:
            # Soft fall-off from crest to shoulder on the hooked side.
            relief = 1.55*(min(abs(x),12)/12)**2
            v.co.z = (z-edge*relief)*length
        else:
            # Bring the incisal shoulders closer to the central crest.
            fill = max(0,13.2-abs(z))*0.77
            v.co.z = (z-edge*fill)*length
    mesh.update()

def profile(obj):
    result = {}
    for label,sg in [('gingival',1),('incisal',-1)]:
        values = []
        for x in [0,2,4,5.5,6.4]:
            hit,pt,_,_ = obj.ray_cast((x,7,sg*30),(0,0,-sg))
            assert hit
            values.append(round(sg*pt.z,4))
        result[label] = values
    return result

def coords(mesh):
    a = np.empty(len(mesh.vertices)*3, dtype=np.float32)
    mesh.vertices.foreach_get("co",a)
    return a.reshape(-1,3)

def health(mesh):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    mesh.calc_loop_triangles()
    result = dict(vertices=len(bm.verts), triangles=len(mesh.loop_triangles),
                  nonmanifold=sum(not e.is_manifold for e in bm.edges),
                  loose=sum(not v.link_edges for v in bm.verts),
                  winding=sum(e.is_manifold and not e.is_contiguous for e in bm.edges),
                  zero_area_faces=sum(f.calc_area()<1e-10 for f in bm.faces))
    bm.free()
    return result

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def render(path, w,h):
    sc = bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.samples=12
    sc.cycles.use_denoising=True
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.resolution_percentage=100
    sc.render.filepath=str(out/path)
    sc.render.image_settings.file_format='PNG'
    bpy.ops.render.render(write_still=True)

bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False)
bpy.context.preferences.filepaths.save_version=0
baseline=bpy.data.objects['BM_Twin_HookRight_D2R2']
for obj in list(bpy.context.scene.objects):
    if obj != baseline:
        bpy.data.objects.remove(obj,do_unlink=True)
baseline.matrix_world=Matrix.Identity(4)
right=baseline.copy()
right.data=baseline.data.copy()
bpy.context.collection.objects.link(right)
right.name='BM_Canine_Right_D2R3A'
deform(right.data)
bpy.context.view_layer.update()
p=profile(right)
assert p['gingival'][0]-p['gingival'][-1] > 3*(p['incisal'][0]-p['incisal'][-1]) > 0
left=right.copy()
left.data=right.data.copy()
bpy.context.collection.objects.link(left)
left.name='BM_Canine_Left_D2R3A'
left.data.transform(Matrix.Diagonal(Vector((-1,1,1,1))))
left.data.flip_normals()
left.data.update()
original=coords(baseline.data)
revised=coords(right.data)
contact=original[:,1]<=1.8
assert np.array_equal(original[contact],revised[contact])
report=dict(source_sha256=digest(src),axes='Blender +Y facial, +Z gingival, right +X distal; GLB -Z facial, +Y gingival',
            profile_abs_z_at_y7_x=[0,2,4,5.5,6.4],old=profile(baseline),new=p,
            unchanged_pad_vertices=int(contact.sum()),source_mesh=health(baseline.data), hands={})
baseline_mesh=baseline.data.copy()
baseline_mesh.use_fake_user=True
bpy.data.objects.remove(baseline,do_unlink=True)
for hand,obj in [('Right',right),('Left',left)]:
    for key in list(obj.keys()):
        del obj[key]
    obj['family']='D2R3A canine'
    obj['hand']=hand
    h=health(obj.data)
    assert h['nonmanifold']==h['loose']==h['winding']==0
    a=coords(obj.data)
    tip=a[a[:,2]>a[:,2].max()-0.65].mean(0)
    assert tip[2]>17 and tip[0]*(1 if hand=='Right' else -1)>6
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    f=out/f'BracketMotion_Canine_{hand}_D2R3A.glb'
    bpy.ops.export_scene.gltf(filepath=str(f),export_format='GLB',use_selection=True)
    bpy.ops.import_scene.gltf(filepath=str(f))
    loaded=next(item for item in bpy.context.selected_objects if item.type=='MESH')
    back=coords(loaded.data)
    assert set(map(tuple,a.tolist()))==set(map(tuple,back.tolist()))
    loaded.data.calc_loop_triangles()
    assert len(loaded.data.loop_triangles)==h['triangles']
    assert np.allclose(np.array(loaded.matrix_world),np.eye(4))
    mat=obj.active_material.node_tree.nodes.get('Principled BSDF')
    assert mat
    metal=mat.inputs['Metallic'].default_value
    rough=mat.inputs['Roughness'].default_value
    floor_hit, floor,_,_=obj.ray_cast((0,30,0),(0,-1,0))
    assert floor_hit and abs(floor.y-4.8)<0.001
    report['hands'][hand]=dict(**h,tip_xyz=list(map(float,tip)),glb_sha256=digest(f),
                                  reimport_position_set_and_triangles_match=True,slot_floor=list(floor),
                                  material=obj.active_material.name,metallic=metal,roughness=rough)
    bpy.data.objects.remove(loaded,do_unlink=True)
for block in list(bpy.data.texts):
    bpy.data.texts.remove(block)
bpy.data.texts.load(__file__)
left.location.x=-17
right.location.x=17
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Canine_D2R3A_Master.blend'))

# Align both specimens to the same parallel camera, with the reference on screen left.
sc=bpy.context.scene
sc.world=bpy.data.worlds.new('Studio')
sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(0.23,0.26,0.30,1)
sc.render.film_transparent=False
left.hide_render=True
old=bpy.data.objects.new('D2R2 HookRight reference',baseline_mesh)
sc.collection.objects.link(old)
def aim(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
for pos,power,size in [((20,48,48),52000,45),((-39,30,6),32000,35),((0,-15,45),48000,42)]:
    bpy.ops.object.light_add(type='AREA',location=pos)
    lamp=bpy.context.object
    lamp.data.energy=power
    lamp.data.shape='DISK'
    lamp.data.size=size
    aim(lamp,(0,0,0))
bpy.ops.object.camera_add()
cam=bpy.context.object
sc.camera=cam
cam.data.type='ORTHO'
cam.data.ortho_scale=72
for label,vec in [('Front',(0,1,0)),('Oblique',(0.50,1,0.25))]:
    cam.location=Vector(vec).normalized()*85+Vector((0,0,2))
    aim(cam,(0,0,2))
    side=cam.rotation_euler.to_matrix() @ Vector((1,0,0))
    old.location=-17*side
    right.location=17*side
    render(f'{label}_Left-D2R2_Right-Canine.png',960,560)

record=json.loads((d5/'FDI13_Placement.json').read_text())
bpy.ops.wm.open_mainfile(filepath=str(d5/'BracketMotion_D5B_FDI13_Proof.blend'),load_ui=False)
bpy.context.preferences.filepaths.save_version=0
obj=bpy.data.objects['BM_Twin_HookRight_D2R2']
bpy.ops.import_scene.gltf(filepath=str(out/'BracketMotion_Canine_Right_D2R3A.glb'))
loaded=next(o for o in bpy.context.selected_objects if o.type=='MESH')
obj.data=loaded.data
bpy.data.objects.remove(loaded,do_unlink=True)
obj.name='BM_Canine_Right_D2R3A'
bpy.context.view_layer.update()
m=obj.matrix_world
assert np.allclose(np.array(m),record['matrix_world_rows'],atol=1e-6)
slot=m @ Vector((0,4.8,0))
assert (slot-Vector(record['slot_world'])).length<1e-5
d=m @ Vector(report['hands']['Right']['tip_xyz'])-slot
project={k:d.dot(Vector(record['frame'][k])) for k in ['distal','gingival','facial']}
assert min(project['distal'],project['gingival'])>0
report['proof']=dict(reference_sha256=digest(d5/'FDI13_Placement.json'),world_matrix=[list(r) for r in m],
                     slot_world=list(slot),hook_minus_slot_in_crown_frame=project)
sc=bpy.context.scene
sc.timeline_markers.clear()
sc.camera=bpy.data.objects['01 Facial']
bpy.ops.wm.save_as_mainfile(filepath=str(out/'FDI13_Canine_D2R3A_Proof.blend'))
for camera in ['01 Facial','02 Distofacial oblique','04 Distal profile']:
    sc.camera=bpy.data.objects[camera]
    render('FDI13_'+camera+'.png',640,520)
(out/'Mesh_Export_QA.json').write_text(json.dumps(report,indent=2))
