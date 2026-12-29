from pathlib import Path
from mathutils import Vector
import bpy,shutil,os,json
w=Path(__file__).resolve().parent;src=w.parent/'Release';models=src/'Models'
stats={}
def check(name):
    sc=bpy.context.scene
    objects=[ob for ob in sc.objects if ob.type=='MESH' and ob.get('layer','MODEL')=='MODEL']
    tris=0
    for ob in objects:
        m=ob.data;m.calc_loop_triangles();tris+=len(m.loop_triangles)
    corners=[ob.matrix_world@Vector(x) for ob in objects for x in ob.bound_box]
    dims=[round(max(v[k] for v in corners)-min(v[k] for v in corners),3) for k in range(3)]
    images=[im for im in bpy.data.images if im.source=='FILE' and im.type=='IMAGE']
    missing=[im.name for im in images if not im.packed_file and not Path(bpy.path.abspath(im.filepath)).exists()]
    stats[name]=dict(meshes=len(objects),bounds=dims,raw_tri=tris,imgs=len(images),missing=missing,packed=len([im for im in images if im.packed_file]),no_uv=sum(not len(ob.data.uv_layers) for ob in objects))
    print('CHECK',name,stats[name],flush=True)
    (w/'verify.json').write_text(json.dumps(stats,indent=2),encoding='utf8')
bpy.ops.wm.open_mainfile(filepath=str(src/'Hean_Tulou.blend'))
check('Blend')
for frame in (1,2):
 bpy.context.scene.frame_set(frame)
 print('KEY',frame,bpy.data.lights['Late summer'].energy,flush=True)
for n in [0,1,2]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(models/f'Hean_LOD{n}.glb'))
    check('GLB'+str(n))
bpy.ops.wm.read_factory_settings(use_empty=True)
f=w/'rt.fbx';shutil.copy2(models/'Hean_Detail.fbx',f)
if hasattr(bpy.ops.wm,'fbx_import'):bpy.ops.wm.fbx_import(filepath=str(f))
else:bpy.ops.import_scene.fbx(filepath=str(f))
check('FBX')
