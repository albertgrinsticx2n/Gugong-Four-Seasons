import sys,os,gc,time,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from atmosphere import *
from shotdefs import *
def shotpath(j):
    return (SHOTS/('%02d_'%(j+1)+NAMES[j]+'.blend')) if j>=0 else PROJECT/'宫阙四时_总装.blend'
def folder(s,logical,j,slow):
    # One library for each work package, linked in global meter coordinates.
    # Keep the master navigable with high-density clusters disabled only for viewport display.
    members={}
    for lib in range(len(IDS)):
        if not libpath(lib).is_file():raise FileNotFoundError(libpath(lib))
        use=load_groups(lib,lambda k:valid(j,k))
        if not use:continue
        parent=newcol('%02d  %s'%(lib+1,LIBS[lib]),s.collection)
        for code,cl in sorted(use.items()):
            if slow and code.startswith(('S4','S36C','S36D','S39A','S39B','S08','S20','D03','D05','D04','LP','LY','LX','LM','S46')):
                parent2=next((n for n in parent.children if n.name.startswith('细节')),None)
                if not parent2:
                    parent2=newcol('细节 · '+LIBS[lib],parent)
                    parent2.hide_viewport=True
                parent2.children.link(cl)
            else:parent.children.link(cl)
            members[code]=cl
        logical.update(members)
        progress('载入',lib,len(use),len(bpy.data.objects))
def settings(s,j):
    if j<0:
        route_obj(s).hide_viewport=True
        from mastersound import audio_track
        audio_track(s)
        s['声音']='总装内含完整立体声混音。进入视频序列编辑器可调整或静音。按段渲染 PNG 时音频不影响画面。'
    s.render.filepath=('//渲染/宫阙_' if j<0 else '//../渲染/宫阙_')+'#####'
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.compression=18
    s.render.image_settings.color_mode='RGB'
    s.render.use_placeholder=False
    s.render.use_overwrite=True
    s.frame_step=1
    s.view_layers[0].name='宫阙 · 摄影'
    s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
    s['计量单位']='1 Blender 单位＝1 米。东 +X，北 +Y，Z 向上。'
    s['时间轴']='60 帧/秒 · 116 秒 · 6960 帧。主相机单条连续路径。'
    s['使用方法']='全程使用相对路径。请保持构件库、天光及分镜与母工程的相对位置。详见工程随附说明。'
    s['范围']='原始六项资料在米制基址上装配。补建部分按台基与建筑类型推演，细节并非逐件测绘。'
    s['镜段']='总装'if j<0 else NAMES[j]
    for ar in bpy.context.screen.areas:
        if ar.type!='VIEW_3D':continue
        v=ar.spaces.active;v.clip_start=.05;v.clip_end=8500
        v.shading.type='SOLID'
        v.shading.color_type='MATERIAL';v.shading.light='STUDIO'
        v.shading.show_object_outline=False
        v.shading.show_specular_highlight=False
        v.shading.show_cavity=True;v.shading.cavity_type='SCREEN'
        v.overlay.show_overlays=False
        v.region_3d.view_distance=145.
        v.region_3d.view_perspective='CAMERA'
        v.region_3d.view_camera_zoom=9.9
        v.region_3d.view_camera_offset=(0,0)
        v.camera=s.camera
    if bpy.context.view_layer and s.camera:
        bpy.context.view_layer.objects.active=s.camera
        s.camera.select_set(True)
    s.camera.data.passepartout_alpha=1.
def textmemo(s,j):
    lines=['宫阙四时  /  '+('总装'if j<0 else NAMES[j]),'','全片为连续飞行的米制三维场景。1 单位＝1 米，东为 +X，北为 +Y。','镜头时基 60 fps，1920 × 1080，1–6960 帧。','以宫城春景基址为坐标基准，六份资料均保留原始文件。','结构区分原始实模、配合基址调整的构件、按类型补建的院落与造景。','测绘数据缺口、原模型的研究推定及艺术处理见同目录说明。','','打开时为材质色实体视图。渲染使用 Cycles，建议用分镜文件逐段重渲。','需要修改链接构件时，打开同名构件库，存盘后重新载入主文件。','为降低浏览负担，总装的树木、精雕等集合默认关闭视口显示，渲染时开启。','原工程光照和出图用剖切、图板、相机不与影片镜头混用。','','镜头索引','帧       秒       内容']
    lines.extend(['%04d     %06.2f    %s'%(frame(t),t,nm) for t,nm in CUES])
    t=bpy.data.texts.new('00  宫阙四时 · 阅读与索引')
    t.write(chr(10).join(lines));t.use_fake_user=True
def prepare_paths(out,direct):
    for li in bpy.data.libraries:
        if li not in direct and li.parent:continue
        path=bpy.path.abspath(li.filepath)
        if not os.path.isfile(path):
            path=next(p for p in PARTS.glob('*.blend')if p.name==li.filepath.replace(chr(92),'/').split('/')[-1])
        li.filepath='//'+os.path.relpath(path,out.parent).replace(chr(92),'/')
    for img in bpy.data.images:
        if img.library or img.source not in ('FILE','SEQUENCE','MOVIE')or img.packed_file or not img.filepath:continue
        path=bpy.path.abspath(img.filepath)
        if not os.path.isfile(path):raise FileNotFoundError((img.name,path))
        img.filepath='//'+os.path.relpath(path,out.parent).replace(chr(92),'/')
def make(j,samples):
    f1,f2=bounds(j)
    s=begin(1920,samples,'宫阙四时 · '+('总装' if j<0 else NAMES[j]),motion=True)
    bpy.context.preferences.filepaths.save_version=0
    s.cycles.use_denoising=True
    s.cycles.use_preview_denoising=True
    s.render.use_motion_blur=True
    load={}
    folder(s,load,j,j<0)
    progress('灯光',len(load))
    rig(s,j)
    cam=camera(s,f1,f2)
    settings(s,j);textmemo(s,j)
    if j<0:s.frame_set(frame(26.27))
    else:s.frame_set(f1)
    out=shotpath(j)
    prepare_paths(out,{cl.library for cl in load.values()})
    progress('检查',len(s.objects),len(bpy.data.objects),len(bpy.data.meshes),[(v.name,v.filepath)for v in bpy.data.libraries])
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,check_existing=False,relative_remap=False)
    progress('写入',j,str(out),os.path.getsize(out))
    return s
def openunit(j,report=True):
    file=shotpath(j)
    progress('读入',j)
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    b=bpy.data
    missing=[(d.name,d.library.filepath if d.library else None) for c in (b.objects,b.collections,b.materials,b.node_groups,b.images,b.meshes,b.curves,b.libraries)for d in c if d.is_missing]
    paths=[]
    for d in b.images:
        if d.source=='FILE'and d.filepath and not d.packed_file:
            path=bpy.path.abspath(d.filepath,library=d.library)
            paths.append(path)
            if not os.path.isfile(path):missing.append((d.name,path))
    for li in b.libraries:
        if li.parent:continue
        assert li.filepath.startswith('//'),li.filepath
        assert os.path.isfile(bpy.path.abspath(li.filepath)),li.filepath
    progress('复核资源',len(b.objects),len(b.meshes),len(paths),len(missing),missing[:6])
    assert not missing,missing[:6]
    f1,f2=bounds(j)
    assert (s.frame_start,s.frame_end)==(f1,f2)
    if j<0:
        from mastersound import sound_check
        sound_check(s)
    assert (s.render.resolution_x,s.render.resolution_y,s.render.fps,s.render.fps_base)==(1920,1080,60,1)
    if report:
        zz=0.
        poses=np.load(ROOT/'flight.npy')
        for t in sorted(set([f1,(f1+f2)//2,f2])):
            s.frame_set(t)
            pos=poses[t+9,1:4]
            zz=max(zz,float(np.linalg.norm(pos-np.array(s.camera.location))))
        assert zz<.0005,zz
        progress('复核相机',f1,f2,'最大检查点位置误差',round(zz,7))
        (ROOT/'checks').mkdir(exist_ok=True)
        store('checks/shot%02d'%j,dict(path=file.name,range=[f1,f2],objects=len(s.objects),meshes=len(b.meshes),libraries=[l.filepath for l in b.libraries],sky=[os.path.basename(p)for p in paths],missing=missing,error=zz))
    return s
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    j=int(args[0])
    if args[1]=='open':s=openunit(j)
    else:s=make(j,int(args[1]))
    progress('完成',j)
