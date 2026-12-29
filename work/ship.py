import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from make import *
import numpy as np
level=int(sys.argv[-1])
build(level)
models=dst/'Models'
bpy.context.view_layer.update()
if level==0:
    # Carry source transforms + embedded maps, one object per architectural part
    bpy.ops.export_scene.fbx(filepath=str(models/'Hean_Detail.fbx'),object_types={'MESH'},axis_forward='-Z',axis_up='Y',use_mesh_modifiers=True,add_leaf_bones=False,bake_anim=False,mesh_smooth_type='FACE',path_mode='COPY',embed_textures=True,use_custom_props=False)
    say('FBX')
if level:
    for im in bpy.data.images:
        if not im.filepath or im.source!='FILE' or 'Turf' in im.name:continue
        w,h=im.size[:];mx=1024 if level==1 else 512
        if w>mx:
            im.scale(mx,mx)
            im.filepath_raw=str(work/f't{level}_{im.name}')
            im.file_format='PNG';im.save()
# Join by functional set to reduce material batches. The gate door pivots stay separate.
bpy.context.view_layer.update()
for obj in list(S.objects):
    if obj.modifiers:
        bpy.context.view_layer.objects.active=obj
        for mod in list(obj.modifiers):bpy.ops.object.modifier_apply(modifier=mod.name)
for j,col in enumerate(list(S.collection.children)):
    objs=[o for o in col.objects if not o.name.startswith('Door /')]
    if not objs:continue
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objs:ob.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]
    if len(objs)>1:bpy.ops.object.join()
    obj=bpy.context.view_layer.objects.active;obj.name='L%d_%s'%(level,col.name.replace(' | ','_').replace(' ','_'))
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.update()
def score():
    zeroG=zeroU=nt=nv=no=ns=0
    for ob in S.objects:
        me=ob.data
        if me.validate(verbose=False,clean_customdata=False):raise ValueError('Invalid geometry '+ob.name)
        me.calc_loop_triangles()
        n=len(me.loop_triangles);nt+=n;nv+=len(me.vertices)
        no+=1;ns+=len(me.materials)
        tri=np.empty(3*n,np.int32);me.loop_triangles.foreach_get('vertices',tri)
        p=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',p)
        assert np.isfinite(p).all()
        a,b,c=p.reshape(-1,3)[tri.reshape(n,3)].transpose(1,0,2)
        zeroG+=int((np.linalg.norm(np.cross(b-a,c-a),axis=1)<1e-9).sum())
        uv=np.empty(2*len(me.loops),np.float32);me.uv_layers.active.data.foreach_get('uv',uv)
        assert np.isfinite(uv).all()
        me.loop_triangles.foreach_get('loops',tri)
        a,b,c=uv.reshape(-1,2)[tri.reshape(n,3)].transpose(1,0,2)
        q=b-a;r=c-a
        zeroU+=int((np.abs(q[:,0]*r[:,1]-q[:,1]*r[:,0])<1e-12).sum())
    return {'triangles':nt,'vertices':nv,'objects':no,'slots':ns,'zero_area':zeroG,'zero_uv':zeroU}
for ob in S.objects:
    bpy.context.view_layer.objects.active=ob
    md=ob.modifiers.new("Prepare tangent normals","TRIANGULATE")
    md.min_vertices=5
    bpy.ops.object.modifier_apply(modifier=md.name)
summary=score()
say('score',summary)
(work/f'score{level}.json').write_text(json.dumps(summary),encoding='utf-8')
bpy.ops.export_scene.gltf(filepath=str(models/f'Hean_LOD{level}.glb'),export_format='GLB',export_apply=True,export_normals=True,export_texcoords=True,export_animations=False,export_cameras=False,export_lights=False,export_tangents=True,export_yup=True,export_materials='EXPORT')
say('GLB done')


