from craft import *
from math import degrees,asin
from time import perf_counter
def progress(*a):
    print('%09.3f'%perf_counter(),*a,flush=True)
def begin(width=960,samples=8,name='四时 · 宫阙',motion=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.name=name
    MATS.clear()
    c=bpy.context.preferences.addons['cycles'].preferences
    c.compute_device_type='OPTIX';c.refresh_devices()
    for d in c.devices:d.use=d.type=='OPTIX'
    s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
    s.render.engine='CYCLES';s.cycles.device='GPU'
    s.cycles.samples=samples
    s.cycles.max_bounces=4
    s.cycles.diffuse_bounces=2
    s.cycles.glossy_bounces=2
    s.cycles.transparent_max_bounces=5
    s.cycles.transmission_bounces=4
    s.cycles.sample_clamp_indirect=5.
    s.cycles.blur_glossy=1.1
    s.cycles.use_denoising=True
    s.cycles.denoiser='OPTIX'
    s.cycles.use_adaptive_sampling=False
    s.cycles.use_animated_seed=False
    s.cycles.seed=1277
    s.render.use_persistent_data=True
    s.render.resolution_x=width;s.render.resolution_y=round(width*9/16)
    s.render.resolution_percentage=100
    s.render.fps=60;s.render.fps_base=1
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.render.image_settings.color_depth='8'
    s.render.image_settings.compression=12
    s.render.film_transparent=False
    s.render.use_compositing=False
    s.render.use_sequencer=False
    s.render.use_motion_blur=motion;s.render.motion_blur_shutter=.39
    s.render.use_file_extension=True
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=0
    s.render.dither_intensity=1.0
    ds=bpy.data.cameras.new('全画幅 · 飞行镜头')
    o=bpy.data.objects.new('飞行相机 · 向北',ds)
    s.collection.objects.link(o);s.camera=o
    ds.type='PERSP';ds.lens=20.;ds.sensor_fit='HORIZONTAL';ds.sensor_width=36;ds.clip_start=.05;ds.clip_end=8500
    o.rotation_mode='QUATERNION'
    return s
def look(s,eye,point,lens=20,roll=0):
    camera=s.camera
    camera.location=V(eye)
    camera.rotation_quaternion=(V(point)-V(eye)).to_track_quat('-Z','Y')@mathutils.Quaternion((0,0,1),radians(roll))
    camera.data.lens=lens
def light(c,name,kind,loc,color,strength,size,aim=None):
    d=bpy.data.lights.new(name,kind);o=bpy.data.objects.new(name,d);c.objects.link(o)
    d.energy=strength;d.color=color
    if kind=='AREA':
        if isinstance(size,tuple):d.shape='RECTANGLE';d.size=size[0];d.size_y=size[1]
        else:d.shape='DISK';d.size=size
    elif kind=='SUN':d.angle=radians(size)
    else:d.shadow_soft_size=size
    o.location=loc
    if aim!=None:o.rotation_euler=(V(aim)-V(loc)).to_track_quat('-Z','Y').to_euler()
    return o
def sun(c,az,el,strength,color,size=1.,name='太阳'):
    a=radians(az);e=radians(el)
    p=V((cos(a)*cos(e),sin(a)*cos(e),sin(e)))
    return light(c,name,'SUN',p*205,color,strength,size,(0,0,0))
def node(nt,t,name,x=None,y=None):
    q=nt.nodes.new(t);q.name=q.label=name
    if x!=None:q.location=(x,y)
    return q
def world(s,hdri='sunflowers',az=-30,sky=.37,strength=3.5,color=(1,.84,.64),el=None,ang=1.15,boost=1,pack=False):
    w=bpy.data.worlds.new('四时天光 · '+hdri);w.use_nodes=True;s.world=w
    nt=w.node_tree;nt.nodes.clear();wire=nt.links.new
    m=read('sky')[hdri]
    a=node(nt,'ShaderNodeTexCoord','天球方向',-1100,160)
    b=node(nt,'ShaderNodeVectorRotate','日照方位',-880,160);b.rotation_type='Z_AXIS'
    b.inputs['Angle'].default_value=radians(m['az']-az)
    wire(a.outputs['Generated'],b.inputs[0])
    hpath=next((ROOT/'sky').glob(hdri+'_*4k.hdr'))
    q=node(nt,'ShaderNodeTexEnvironment','全景 · '+hdri,-645,160);q.image=bpy.data.images.load(str(hpath),check_existing=True)
    if pack:q.image.pack()
    wire(b.outputs[0],q.inputs[0])
    # separate the solar disc to keep soft shadows stable
    g=node(nt,'ShaderNodeVectorMath','云层高光上限',-350,120);g.operation='MINIMUM'
    g.inputs[1].default_value=[m['quant'][2]*5.9]*3
    wire(q.outputs[0],g.inputs[0])
    view=node(nt,'ShaderNodeLightPath','相机与光源',-640,570)
    mix=node(nt,'ShaderNodeMixRGB','可见天幕',-15,160)
    wire(view.outputs['Is Camera Ray'],mix.inputs[0]);wire(g.outputs[0],mix.inputs[1]);wire(q.outputs[0],mix.inputs[2])
    bg=node(nt,'ShaderNodeBackground','穹顶亮度',230,160);wire(mix.outputs[0],bg.inputs[0])
    bg.inputs[1].default_value=sky/m['quant'][2]
    out=node(nt,'ShaderNodeOutputWorld','世界输出',490,160)
    wire(bg.outputs[0],out.inputs[0])
    sl=sun(s.collection,az,m['el'] if el is None else el,strength,color,ang)
    return sl
def load_selection(s,sel,link=True):
    allg={}
    for i in range(len(LIBS)):
        if not libpath(i).exists():continue
        r=load_groups(i,sel,link)
        if not r:continue
        parent=newcol('%02d · '%(i+1)+LIBS[i],s.collection)
        for k in sorted(r):
            c=r[k];parent.children.link(c);allg[k]=c
        progress('已装配',i, len(r))
    return allg
def render(s,name):
    os.makedirs(str((ROOT/name).parent),exist_ok=True)
    s.render.filepath=str(ROOT/name)
    start=perf_counter()
    bpy.ops.render.render(write_still=True)
    progress('渲染',s.render.filepath,'%.3fs'%(perf_counter()-start))
def clay(s):
    mat=bpy.data.materials.new('白模 · 漫反射')
    mat.use_nodes=True
    b=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(.46,.46,.46,1)
    b.inputs['Roughness'].default_value=.79
    s.view_layers[0].material_override=mat
