"""Build D4B with Blender 5.3: blender -b -P build_D4B.py -- <new output folder>.
Both hands are derived from a fresh selected-object export of the approved D4A master.
The reflection is baked into the glTF buffers to preserve the authored shading normals.
"""
from pathlib import Path
import sys, struct, json, hashlib, copy, itertools
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

OUT=Path(sys.argv[sys.argv.index('--')+1])
D4=Path.home()/'Desktop/BracketMotion_D4'
MASTER=D4/'BracketMotion_D4A_Master.blend'
GOLD=D4/'BracketMotion_D4A_Molar_Tube.glb'
ROOT='BM_Molar_Buccal_Tube_D4A'
ANCHOR='D5_Lumen_Center'
CENTER=Vector((0,6.8,0))
SIGNS={'Right':1,'Left':-1}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read_glb(path):
    data=path.read_bytes()
    magic,version,total,size,kind=struct.unpack_from('<4sIII4s',data)
    assert magic==b'glTF' and version==2 and total==len(data) and kind==b'JSON'
    doc=json.loads(data[20:20+size])
    length,kind=struct.unpack_from('<I4s',data,20+size)
    blob=bytearray(data[28+size:])
    assert kind==b'BIN\x00' and len(blob)==length
    return doc,blob

def write_glb(path,doc,blob):
    j=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode()
    j+=b' '*(-len(j)%4)
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(blob),len(j),b'JSON')+
                     j+struct.pack('<I4s',len(blob),b'BIN\0')+blob)

def arrays(doc,blob):
    prim,=doc['meshes'][0]['primitives']
    assert set(prim['attributes'])=={'POSITION','NORMAL'} and prim.get('mode',4)==4
    def buf(idx):
        acc=doc['accessors'][idx];view=doc['bufferViews'][acc['bufferView']]
        assert view['buffer']==0 and 'byteStride' not in view and 'sparse' not in acc
        width={'VEC3':3,'SCALAR':1}[acc['type']]
        dtype={5126:'<f4',5123:'<u2',5125:'<u4'}[acc['componentType']]
        return np.frombuffer(blob,dtype,acc['count']*width,view.get('byteOffset',0)+acc.get('byteOffset',0)).reshape(-1,3)
    return tuple(buf(idx) for idx in (prim['attributes']['POSITION'],prim['attributes']['NORMAL'],prim['indices']))

def load_master():
    bpy.ops.wm.open_mainfile(filepath=str(MASTER),load_ui=False,use_scripts=False)
    mesh=bpy.data.objects[ROOT]; anchor=bpy.data.objects[ANCHOR]
    assert anchor.parent==mesh and (anchor.location-CENTER).length<1e-6
    assert mesh.matrix_world==Matrix.Identity(4) and mesh.data.has_custom_normals
    return mesh,anchor

def ray_metrics(obj,sign):
    mesh=obj.data
    bm=bmesh.new();bm.from_mesh(mesh)
    bm.faces.ensure_lookup_table();bm.faces.index_update()
    tree=BVHTree.FromBMesh(bm)
    def ray(origin,direction):
        return tree.ray_cast(Vector(origin),Vector(direction))[0]
    # Check all interior faces along the rectangle, with near-corner samples.
    def clear(s):
        return sum(ray((30*s,6.8+y,z),(-s,0,0)) is None for y in np.linspace(-2.96,2.96,9) for z in np.linspace(-2.6,2.6,9))
    rays=[clear(s) for s in (-1,1)]
    assert rays==[81,81]
    walls=[]
    for x in (-12,0,12):
        origin=Vector((sign*x,6.8,0))
        walls.append([round((ray(origin,d)-origin).length,5) for d in ((0,1,0),(0,-1,0),(0,0,1),(0,0,-1))])
    assert np.max(np.abs(np.array(walls)-[3.16,3.16,2.8,2.8]))<.035
    # Physical underside samples include the relief, rim, and curved pad.
    pad=[]
    for x in np.linspace(-16,16,65):
        for z in np.linspace(-8,8,33):
            hit=ray((x*sign,-25,z),(0,1,0))
            assert hit is not None
            pad.append(hit.y)
    tip_hit=ray((-13.2*sign,30,-11.65),(0,-1,0))
    other_hit=ray((13.2*sign,30,-11.65),(0,-1,0))
    assert tip_hit is not None and tip_hit.y>9 and other_hit is None
    remaining=set(bm.verts);components=0
    while remaining:
        stack=[remaining.pop()];components+=1
        while stack:
            v=stack.pop()
            for edge in v.link_edges:
                w=edge.other_vert(v)
                if w in remaining:remaining.remove(w);stack.append(w)
    intersections=sum(i<j and not set(bm.faces[i].verts).intersection(bm.faces[j].verts) for i,j in tree.overlap(tree))
    faults=dict(nonmanifold_edges=sum(not e.is_manifold for e in bm.edges),
        inconsistent_winding=sum(not e.is_contiguous for e in bm.edges),loose_vertices=sum(not v.link_faces for v in bm.verts),
        degenerate_triangles=sum(f.calc_area()<1e-9 for f in bm.faces),nonadjacent_self_intersections=intersections)
    volume=bm.calc_volume(signed=True);euler=len(bm.verts)-len(bm.edges)+len(bm.faces)
    assert not any(faults.values()) and components==1 and volume>0 and euler==0
    metrics=dict(vertices=len(bm.verts),triangles=len(bm.faces),components=components,euler=euler,signed_volume=round(volume,5),
        **faults,clear_probes_from_each_end=rays,lumen_wall_distances_plusY_minusY_plusZ_minusZ_at_distal_mid_mesial=walls,
        distal_hook_probe_hit_Blender=list(tip_hit),opposite_side_hook_probe_clear=True)
    bm.free()
    return metrics,np.array(pad)

def canonical_rows(array):
    return array[np.lexsort(tuple(array[:,i] for i in reversed(range(array.shape[1]))))]

def verify_reference(data,source):
    # The approved GLB and fresh master export must agree, independent of packing order.
    p,n,t=arrays(*data); q,m,u=arrays(*source)
    assert np.array_equal(canonical_rows(np.c_[p,n]),canonical_rows(np.c_[q,m]))
    def triangle_keys(pos,idx):
        _,rank=np.unique(pos,axis=0,return_inverse=True)
        ids=rank[idx].reshape(-1,3)
        starts=np.argmin(ids,axis=1)
        return canonical_rows(np.take_along_axis(ids,(starts[:,None]+np.arange(3))%3,axis=1))
    assert np.array_equal(triangle_keys(p,t),triangle_keys(q,u))
    assert data[0]['materials']==source[0]['materials']

def make_hand(source,side,sign):
    doc,blob=copy.deepcopy(source)
    p,n,t=arrays(doc,blob)
    if sign<0:
        p[:,0]*=-1
        n[:,0]*=-1
        t[:,[1,2]]=t[:,[2,1]]
        ai=doc['meshes'][0]['primitives'][0]['attributes']['POSITION']
        doc['accessors'][ai].update(min=p.min(axis=0).tolist(),max=p.max(axis=0).tolist())
    body,=[o for o in doc['nodes'] if 'mesh' in o]
    name='BM_Molar_Tube_'+side+'_D4B'
    body['name']=doc['meshes'][0]['name']=name
    body['extras'].update(hand=side.lower(),side_reference='patient side in canonical maxillary frame',
        local_frame='Blender local: '+('+' if sign>0 else '-')+'X mesial, +Y facial, +Z occlusal',
        shared_molar_positions=[6,7])
    path=OUT/('BracketMotion_D4B_Molar_Tube_'+side+'.glb')
    write_glb(path,doc,blob)
    final=read_glb(path);v,h,tri=arrays(*final);v0,h0,t0=arrays(*source)
    assert np.array_equal(v,v0*[sign,1,1]) and np.array_equal(h,h0*[sign,1,1])
    assert np.array_equal(tri,t0 if sign>0 else t0[:,[0,2,1]])
    assert final[0]['materials']==source[0]['materials']
    assert len(doc['nodes'])==2 and all(k not in body for k in ('matrix','scale','rotation','translation'))
    anchor=doc['nodes'][body['children'][0]]; assert anchor['name']==ANCHOR and np.allclose(anchor['translation'],[0,0,-6.8])
    return path

def render(scene,side,sign):
    # Reflect review camera and lighting as a pair for equivalent mesial views.
    if sign<0:
        reflection=Matrix.Diagonal(Vector((-1,1,1,1)))
        for obj in scene.objects:
            if obj.type in ('CAMERA','LIGHT'):
                obj.matrix_world=reflection@obj.matrix_world@reflection
    for view in ('Front','Oblique','Profile'):
        scene.camera=bpy.data.objects[view]
        scene.render.filepath=str(OUT/(side+'_'+view+'.png'))
        bpy.ops.render.render(write_still=True)

def main():
    OUT.mkdir(parents=True,exist_ok=False)
    obj,anchor=load_master()
    ref,base_pad=ray_metrics(obj,1)
    bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);anchor.select_set(True)
    scratch=OUT/'source_export.glb'
    bpy.ops.export_scene.gltf(filepath=str(scratch),export_format='GLB',use_selection=True,export_extras=True,export_yup=True)
    source=read_glb(scratch)
    verify_reference(read_glb(GOLD),source);scratch.unlink()
    report=dict(master=str(MASTER),master_sha256=sha(MASTER),approved_D4A_glb_sha256=sha(GOLD),
        fresh_master_export_matches_approved_positions_normals_oriented_faces_material=True,
        side_convention='Canonical upper arch, patient side. The approved +X mesial frame is the upper-right reference. The upper-left reference has -X mesial. D5 must resolve tooth-frame handedness when assigning either asset across arches.',
        units='nominal D2R2 visual units',family='Two hands, each shared by first and second molars, unit scale.',
        reflection='Local X negated; triangle winding reversed; reflected vertex normals retained exactly. No negative node scale.',
        blender_anchor=list(CENTER),glTF_anchor=[0,0,-6.8],base_mesh=ref,hands={})
    for side,sign in SIGNS.items():
        path=make_hand(source,side,sign)
        obj,anchor=load_master()
        bpy.data.objects.remove(anchor,do_unlink=True);bpy.data.objects.remove(obj,do_unlink=True)
        bpy.ops.import_scene.gltf(filepath=str(path))
        mesh,=[o for o in bpy.context.scene.objects if o.type=='MESH']
        marker=bpy.data.objects[ANCHOR]
        assert marker.parent==mesh and mesh.matrix_world==Matrix.Identity(4) and (marker.matrix_world.translation-CENTER).length<1e-6
        metrics,pad=ray_metrics(mesh,sign)
        pad_error=float(np.max(abs(pad-base_pad)))
        assert pad_error<.0001 and abs(metrics['signed_volume']-ref['signed_volume'])<.0001
        report['hands'][side]=dict(**metrics,file=path.name,sha256=sha(path),glb_bytes=path.stat().st_size,
            blender_mesial_X_sign=sign,blender_distal_X_sign=-sign,blender_gingival_Z_sign=-1,
            physical_pad_rays=len(pad),max_pad_relief_deviation=pad_error,
            max_exported_vertex_deviation_from_expected=0,max_exported_normal_component_deviation_from_expected=0,
            all_oriented_triangles_match_expected=True,material_matches_D4A=True,anchor_node=marker.name,
            anchor_roundtrip_Blender=list(marker.matrix_world.translation),root_determinant=mesh.matrix_world.to_3x3().determinant())
        print('Verified',side,metrics,flush=True)
        render(bpy.context.scene,side,sign)
    (OUT/'D4B_Mesh_Export_QA.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':main()

