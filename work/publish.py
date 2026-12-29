import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import studio
from studio import *
from garden import garden
from mathutils import Quaternion
args=sys.argv[sys.argv.index('--')+1:]
build(0)
names=light()
garden()
def key(n):
    for l in bpy.data.lights:
        for k in ['energy','color']:l.keyframe_insert(data_path=k,frame=n)
    bg=S.world.node_tree.nodes['Background']
    for k in [bg.inputs[0],bg.inputs[1]]+[M[name].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'] for name in ['Silk','Paper']]:
        k.keyframe_insert(data_path='default_value',frame=n)
    S.view_settings.keyframe_insert(data_path='exposure',frame=n)
S.frame_start=1;S.frame_end=2
key(1);S.timeline_markers.new('Day',frame=1)
night();key(2);S.timeline_markers.new('Blue hour',frame=2)
S.frame_set(2);S.frame_set(1)
S.render.filepath='//Renders/Hean_'
for sc in bpy.data.screens:
    for ar in sc.areas:
        if ar.type=='VIEW_3D':
            s=ar.spaces.active;s.clip_end=1500;s.clip_start=.05
            s.overlay.show_overlays=False
            s.shading.type='SOLID';s.shading.color_type='MATERIAL';s.shading.light='STUDIO'
            s.shading.show_cavity=True;s.shading.cavity_type='WORLD';s.shading.curvature_ridge_factor=1.3
            rv=s.region_3d;rv.view_distance=53;rv.view_location=(0,0,4.36)
            rv.view_rotation=S.camera.rotation_euler.to_quaternion();rv.view_perspective='CAMERA';rv.view_camera_zoom=6
for ob in S.objects:
    if ob.type in ('CAMERA','LIGHT') or ob.name=='Cyclorama':ob.hide_set(True)
S.camera.hide_set(False)
bpy.context.view_layer.objects.active=None
bpy.ops.object.select_all(action='DESELECT')
bpy.context.preferences.filepaths.save_version=0
txt=bpy.data.texts.new('START HERE | 禾安樓')
txt.write("""HE'AN LOU   /   禾安樓
Original architectural interpretation of a circular Fujian tulou, 44 m earth drum.
Frame 1 • Day      Frame 2 • Blue hour
F12 renders the active camera. Unhide a camera in collection 98 and set it active to switch views.
Collections 01 to 10 contain the structure. 90, 98 and 99 are presentation only.
All textures packed. UV0 is intended for repeating materials. No second baked UV channel.
Designed for exterior and gallery views. The household rooms are facades.
展示键在第 1 帧（日景）和第 2 帧（蓝调夜景）。数字键盘 0 离开相机视图。
按 Shift+Alt+Z 或通过右上角的叠加层按钮恢复视图辅助线。
""".replace('Shift+Alt+Z','Shift+Alt+Z' if False else 'Shift+Alt+Z').replace('按 Shift+Alt+Z 或通过','通过'))
for img in bpy.data.images:
    if img.source=='FILE' and img.filepath:
        img.pack()
        img.filepath='//Textures/'+Path(img.filepath).name
        for entry in img.packed_files:
            entry.filepath=img.filepath
S.cycles.device='CPU'
bpy.ops.wm.save_as_mainfile(filepath=str(dst/'Hean_Tulou.blend'),compress=True,relative_remap=False)
say('SAVED',S.world.node_tree.nodes['Background'].inputs['Strength'].default_value)
if args[0]!='save':
    S.render.use_persistent_data=True
    for frame,numbers in [(1,args[0]),(2,args[1])]:
        S.frame_set(frame)
        say('light',frame,bpy.data.lights['Late summer'].energy)
        shoot(names,int(args[2]),int(args[3]),dst/'Gallery',numbers,'Day_' if frame==1 else 'Dusk_')
say('done')


