import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from make import *
import make,mathutils
def light():
    world=S.world=bpy.data.worlds.new('North skylight');world.use_nodes=True
    bg=world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value=(.691,.825,1,1);bg.inputs['Strength'].default_value=.71
    c=bpy.data.collections.new('98 | Photography');S.collection.children.link(c)
    def lamp(name,kind,loc,strength,color,width):
        li=bpy.data.lights.new(name,kind)
        ob=bpy.data.objects.new(name,li);c.objects.link(ob);ob.location=loc
        ob.rotation_euler=(-V(loc)).to_track_quat('-Z','Y').to_euler()
        li.energy=strength;li.color=color
        if kind=='SUN':li.angle=width
        elif kind=='AREA':li.shape='DISK';li.size=width
        return ob
    lamp('Late summer','SUN',(-44,-38,66),5.1,(1,.885,.74),.089)
    lamp('Bounce','AREA',(15,14,38),5900,(.973,.917,.813),26)
    lamp('Warm sky','AREA',(2,-11,23),5100,(1,.82,.641),20)
    for i in range(0,36,2):
        for z in (2.035,5.201,8.319,11.396):
            lamp('Corridor light','POINT',P(i*da,16.191,z),38,(1,.576,.282),1.6).data.shadow_soft_size=.606
    lamp('Sanctum','POINT',(0,.624,2.773),158,(1,.528,.21),1).data.shadow_soft_size=.677
    lamp('Entrance','POINT',(0,-20.3,2.013),75,(1,.613,.274),1).data.shadow_soft_size=.71
    lamp('Hall bounce','AREA',(0,-4.8,3.049),248,(1,.764,.493),4)
    init('99 | Backdrop','Cyclorama',stage=True)
    block('Studio',(0,0,-.89),(2800,2800,.34));finish()
    S.render.engine='CYCLES'
    S.cycles.max_bounces=6;S.cycles.diffuse_bounces=3;S.cycles.use_denoising=True;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.026
    S.cycles.sample_clamp_indirect=7
    S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
    S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
    S.view_settings.exposure=-.32
    views=[('01_Hean',(17,-71,78),(0,0,1.6),47),('02_Courtyard',(7.2,-11.18,8.91),(0,.62,3.12),20.5),('03_Portal',(3.6,-35,3.68),(0,-22,3.04),38),('04_Axial',(0,-.03,102),(0,0,6),46),('05_Gallery',(11.61,-11.862,4.79),(14.225,-.13,4.71),22),('06_CourtEye',(-7.28,-10.85,2.34),(0,1.45,3.89),24)]
    for name,loc,target,focal in views:
        cam=bpy.data.cameras.new(name);obj=bpy.data.objects.new(name,cam);c.objects.link(obj)
        obj.location=loc;obj.rotation_euler=(V(target)-V(loc)).to_track_quat('-Z','Y').to_euler()
        cam.lens=focal;cam.clip_end=600;cam.dof.use_dof=False
    S.camera=bpy.data.objects[views[0][0]]
    S.render.resolution_x=2400;S.render.resolution_y=1800;S.cycles.samples=36
    return [v[0] for v in views]
def gpu():
    try:
        cfg=bpy.context.preferences.addons['cycles'].preferences;cfg.compute_device_type='OPTIX';cfg.get_devices()
        for d in cfg.devices:d.use=d.type=='OPTIX'
        S.cycles.device='GPU' if any(d.use for d in cfg.devices) else 'CPU'
    except Exception as ex:print(ex);S.cycles.device='CPU'
def shoot(names,size,samples,folder,numbers,tag=''):
    gpu()
    S.cycles.samples=samples;S.render.resolution_x=size;S.render.resolution_y=round(size*.75)
    for i in numbers:
        n=names[int(i)-1]
        S.camera=bpy.data.objects[n];S.render.filepath=str(folder/(tag+n+'.png'))
        say('rendering',n)
        bpy.ops.render.render(write_still=True)
def night():
    L=bpy.data.lights
    L['Late summer'].energy=1.015;L['Late summer'].color=(.462,.613,1.)
    L['Bounce'].energy=850;L['Bounce'].color=(.46,.658,1.)
    L['Warm sky'].energy=1452;L['Warm sky'].color=(.39,.56,1)
    L['Hall bounce'].energy=184;L['Hall bounce'].color=(1,.446,.19)
    L['Sanctum'].energy=308
    for li in L:
        if li.name.startswith('Corridor light'):
            li.energy=132;li.color=(1,.375,.129)
    bg=S.world.node_tree.nodes['Background']
    bg.inputs['Strength'].default_value=.233;bg.inputs['Color'].default_value=(.25,.385,.851,1)
    for k,n in [('Silk',2.66),('Paper',1.51)]:
        M[k].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=n
    S.view_settings.exposure=.238
    S.view_settings.look='AgX - Medium High Contrast'
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    build(int(args[0]))
    names=light()
    if (work/'garden.py').exists():
        from garden import garden
        garden()
    if args[-1]=='night':night()
    shoot(names,int(args[1]),int(args[2]),work,args[3],args[4] if len(args)>4 else '')
    say('finished')




