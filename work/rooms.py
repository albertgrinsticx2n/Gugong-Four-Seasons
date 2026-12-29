"""Independent exhibit cameras. This never changes the master path, its layers or the six source files."""
from pathlib import Path
import sys,math,os,hashlib,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from roomdata import *
from assembly import begin, prepare_paths
from filmlight import *
TEST=ROOT/'rooms'
TEST.mkdir(exist_ok=True)
def place_lighting(s,h):
    base=V(ORIGIN[h])
    w=world(s,'kloppenheim_06',az=-126,sky=.36,strength=3.4,color=(1,.854,.675),el=28.2,ang=1.57)
    for d in bpy.data.images:
        if d.library or d.source!='FILE'or d.packed_file or not d.filepath:continue
        path=PROJECT/'天光'/Path(d.filepath).name
        assert path.is_file()
        d.filepath=str(path)
    warm=(1.,.734,.446);cool=(.735,.831,1.);honey=(1,.6,.32)
    s.view_settings.exposure={'T':.31,'Z':.45,'B':-.34,'J':.33}[h]
    if h=='T':
        throneroom(s,.34)
        return
    col=newcol('内檐 · 反射与天光',s.collection)
    def card(nm,a,b,watts,sz,color):
        return light(col,nm,'AREA',base+V(a),color,watts,sz,base+V(b))
    if h=='B':
        card('南牖天光',(.46,-7.38,3.42),(-.6,3.62,3.68),522,(6.24,5.5),cool)
        card('西窗夕照',(-5.67,-6.89,3.39),(.58,3.5,2.46),624,(4.09,3.85),warm)
        card('东窗天光',(6.65,-6.81,3.15),(1.47,3.61,6.77),316,(3.53,3.63),cool)
        card('后屏与龙纹',(-2.25,.41,6.62),(.6,6.5,3.54),221,3.55,warm)
        card('御座侧光',(2.45,1.46,3.83),(-.24,4.,3.26),139,(1.91,3.4),cool)
        card('殿顶地面反射',(.3,-1.28,4.05),(-.66,-.09,9.57),285,6.4,(1.,.78,.49))
        for side in (-1,1):
            card('东西暖阁 · 迎光',(side*10.26,-6.81,3.55),(side*13.89,.861,4.69),475,(3.09,3.21),warm if side>0 else cool)
            card('暖阁 · 侧光',(side*8.22,5.84,4.89),(side*10.37,.496,3.16),298,(1.59,3.84),cool)
            card('暖阁 · 顶部漫反射',(side*10.2,-2.6,3.22),(side*12.6,.24,9.59),171,(5.65,5.4),warm)
            card('明间后檐',(side*5.62,7.33,4.9),(side*2.74,1.9,3.51),211,(2.1,3.48),honey)
    else:
        r=.805 if h=='J'else 1.
        def soft(name,eye,to,power,size,color):
            card(name,(eye[0]*r,eye[1]*r,eye[2]),(to[0]*r,to[1]*r,to[2]),power*r*r,size,color)
        soft('明间迎光',(-.48,-6.69,2.23),(.34,2.09,2.68),180,(4.19,3.07),cool)
        soft('窗棂 · 初阳',(-5.68,-6.79,3.36),(.14,2.19,1.67),328,(3.61,2.94),warm)
        soft('御座金色反光',(-2.33,.72,4.51),(0,3.01,1.38),61,1.96,(1.,.814,.546))
        soft('天花底光',(.85,-1.54,2.46),(.21,1.18,5.97),133,4.25,warm)
        for sign in (-1,1):
            soft('后檐边光',(sign*3.18,6.54,3.65),(sign*4.56,1.39,2.91),142,(2.21,3.45),warm if sign<0 else cool)
            soft('次间槛窗',(sign*6.79,-2.55,2.93),(sign*3.55,2.6,1.56),193,(1.65,3.36),cool)
            soft('次间陈设',(sign*3.46,-2.43,3.93),(sign*5.19,1.78,2.13),63,(1.7,2.64),warm)
def install(s,h,prototype=False):
    # Reuse the delivered collections at their original world transforms, including common base S10.
    if h=='J':
        with bpy.data.libraries.load(str(libpath(6)),link=not prototype)as(src,dst):
            dst.collections=[c for c in src.collections if c.startswith('054  ')and c.endswith(' · 校订')]
        assert len(dst.collections)==1
        c=dst.collections[0];s.collection.children.link(c)
        if prototype:
            from precision_time import improve
            MATS.clear()
            MATS.update({m['工种']:m for m in bpy.data.materials if not m.library and '工种'in m})
            progress('试装',improve(c))
        use={h:c}
    else:
        # The stepped marble terrace, ridges and Zhonghe Hall appear through Taihe Hall’s open north doors.
        through_door={'S01','S06','S10','S21','S32N','S36B','S36AS','S36AN','D01','D02','DB','DE','DW'}
        use=load_selection(s,lambda k:k.startswith(h) or (h=='Z' and k=='S10') or (h=='T' and (k in through_door or k.startswith('Z'))))
    progress('链接',h,len(s.objects))
    place_lighting(s,h)
    cam=s.camera
    cl=newcol('00 · 内檐镜位',s.collection)
    cl.objects.link(cam);s.collection.objects.unlink(cam)
    s.frame_start=1;s.frame_end=len(POSITIONS[h]);s.frame_step=1
    for i,(name,eye,at,lens,stop)in enumerate(POSITIONS[h],1):
        if i>1:
            ob=cam.copy();ob.data=cam.data.copy();cl.objects.link(ob)
        else:ob=cam
        ob.name=f'{i:02d} · '+HALLS[h]+' · '+name
        ob.data.name=ob.name+' · 镜头'
        s.camera=ob
        look(s,V(eye)+V(ORIGIN[h]),V(at)+V(ORIGIN[h]),lens)
        ob.data.passepartout_alpha=1.;ob.data.dof.use_dof=True
        ob.data.dof.aperture_fstop=stop;ob.data.dof.aperture_blades=9
        ob.data.dof.focus_distance=(V(eye)-V(at)).length
        s.timeline_markers.new(name,frame=i).camera=ob
    s.frame_set(1);s.camera=cam
    s.render.filepath='//出图/'+HALLS[h]+'_###'
    s['镜位']='静帧细览，每帧切换一个固定机位。按左右方向键依次查看，F12 渲染当前角度。'
    s['坐标']='与总装共用同一米制坐标，日光与内檐反射光为本组静帧单独布设。'
    s['来源']='交泰殿的陈设、器具和部分构造为拟配。'if h=='J' else'直接引用构件库中的各殿实模。'
    s['片名']='宫阙四时 · 殿内细览'
    s.view_layers[0].name='内檐'
    s.render.use_motion_blur=False
    s.render.use_sequencer=False
    s.cycles.max_bounces=6
    s.cycles.diffuse_bounces=3
    s.cycles.glossy_bounces=3
    s.cycles.sample_clamp_indirect=9.
    s.cycles.blur_glossy=.5
    s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.018;s.cycles.adaptive_min_samples=45
    s.cycles.use_animated_seed=False;s.cycles.seed=791
    s.view_settings.look='AgX - Medium High Contrast'
    for ar in bpy.context.screen.areas:
        if ar.type!='VIEW_3D':continue
        v=ar.spaces.active;v.clip_start=.04;v.clip_end=2300
        v.shading.type='SOLID';v.shading.color_type='MATERIAL';v.shading.light='STUDIO'
        v.shading.show_object_outline=False;v.shading.show_specular_highlight=False
        v.shading.show_cavity=True;v.shading.cavity_type='SCREEN'
        v.overlay.show_overlays=False
        v.region_3d.view_distance=5.
        v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=9.9
        v.region_3d.view_camera_offset=(0,0);v.camera=cam
    bpy.context.view_layer.objects.active=cam
    cam.select_set(True)
    return use
def review(h,source=None):
    root=(source or GALLERY).resolve()
    f=root/roomfile(h).name
    bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
    s=bpy.context.scene;d=bpy.data
    assert s.render.resolution_x==1920 and s.render.resolution_y==1080
    assert not any(o.is_missing for seq in (d.objects,d.images,d.collections,d.meshes,d.materials,d.libraries,d.curves,d.node_groups)for o in seq)
    deps=[]
    for li in d.libraries:
        path=Path(bpy.path.abspath(li.filepath,library=li.parent)).resolve()
        assert path.is_file()and path.is_relative_to(root.parent)and li.filepath.startswith('//'),(li.filepath,path)
        deps.append(path.name)
    for im in d.images:
        if im.source=='FILE'and not im.packed_file and im.filepath:
            p=Path(bpy.path.abspath(im.filepath,library=im.library)).resolve()
            assert p.is_file()and p.is_relative_to(root.parent)and im.filepath.startswith('//'),p
            deps.append(p.name)
    assert len(s.timeline_markers)==len(POSITIONS[h])
    for i,(name,eye,at,lens,stop)in enumerate(POSITIONS[h],1):
        s.frame_set(i)
        assert s.camera.name.endswith(name),s.camera.name
        assert (s.camera.location-V(ORIGIN[h])-V(eye)).length<.0001
        assert abs(s.camera.data.lens-lens)<.0001
    report=dict(project=f.name,objects=len(s.objects),deps=deps,markers=len(s.timeline_markers),copy=source is not None)
    progress('内檐复核',report)
    store('rooms/'+('copy' if source else 'gallery')+h,report)
    return s
def create(h,mode,indices):
    if mode=='verify':return review(h,ROOT/'checks'/'relocate'/PROJECT.name/GALLERY.name)
    if mode=='render':
        s=review(h)
        c=bpy.context.preferences.addons['cycles'].preferences
        c.compute_device_type='OPTIX';c.refresh_devices()
        for d in c.devices:d.use=d.type=='OPTIX'
        s.cycles.device='GPU'
    else:
        s=begin(1920,156,HALLS[h]+' · 内檐细览',motion=False)
        bpy.context.preferences.filepaths.save_version=0
        use=install(s,h,mode=='test')
        if mode in ('make','all'):
            GALLERY.mkdir(exist_ok=True)
            prepare_paths(roomfile(h),{v.library for v in use.values()})
            bpy.ops.wm.save_as_mainfile(filepath=str(roomfile(h)),relative_remap=False,check_existing=False,compress=True)
            s=review(h)
            if mode=='make':return
        elif mode in ('preview','test'):
            s.render.resolution_x=704;s.render.resolution_y=396;s.render.threads_mode='FIXED';s.render.threads=2
            s.cycles.device='CPU';s.cycles.samples=7;s.cycles.use_adaptive_sampling=False
            s.cycles.denoising_use_gpu=False;s.cycles.max_bounces=3;s.cycles.diffuse_bounces=2
        else:raise ValueError(mode)
    s.render.use_persistent_data=True
    for n in indices or range(1,len(POSITIONS[h])+1):
        s.frame_set(n)
        assert s.camera.name.endswith(POSITIONS[h][n-1][0]),s.camera.name
        p=(TEST/((('new_' if h=='J' else '')+h)+str(n)+'.png'))if mode in ('preview','test')else picture(h,n-1)
        progress('图录',p.name,s.cycles.device,s.camera.name)
        s.render.filepath=str(p)
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for k in args[1]:
        create(k,args[0],list(map(int,args[2:])))
    progress('内檐完成',args)
