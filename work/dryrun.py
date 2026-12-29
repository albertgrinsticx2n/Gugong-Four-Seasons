import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from filmlight import *
args=sys.argv[sys.argv.index('--')+1:];n,lab,w,spp,length=args[:5]
s=begin(int(w),int(spp),motion='nomotion'not in args)
def pick(k):
    if k in ['S01','S06','S11','S21','S22','S31','S30','S34','S36B','A11','S39','S03','S05','S32S','S33S','S35','S37','A19','A01','A02','S36DS']:return True
    if n=='t':
        return k[0] in 'TZ' or k in ('S10','S36CS','S36AS','S36DM','S36CM','A12','S12')
    return (k.startswith('T')and k[1:] in ['01','02','03','04','05','06','15','16','17','18','19','20','22'])or k in ('G03','G04','G06')
g=load_selection(s,pick)
profile(s,'summer',grade='noair' not in args)
if n=='t':throneroom(s);ts=37.6;s.view_settings.exposure=.24
else:bounce(s,'tm');ts=17.86
if 'den' in args:s.cycles.denoiser='OPENIMAGEDENOISE'
for i in range(-1,int(length)+2,1):
    if n=='t':look(s,(.21-.006*i,-100.+.046*i,11.73+.005*i),(0,-86,14.01),19+.012*i,1+i*.02)
    else:look(s,(.18+.016*i,-396+.301*i,2.53+.006*i),(0,-305,6.6),20+.012*i,1+i*.21)
    o=s.camera
    o.keyframe_insert(data_path='location',frame=frame(ts)+i)
    o.keyframe_insert(data_path='rotation_quaternion',frame=frame(ts)+i)
    o.data.keyframe_insert(data_path='lens',frame=frame(ts)+i)
s.frame_start=frame(ts);s.frame_end=frame(ts)+int(length)-1
s.frame_set(s.frame_start)
s.render.filepath=str(ROOT/'dryrun'/lab)+'_'
progress('渲染前',len(bpy.data.objects))
start=perf_counter()
def timeit(sc,*v):
    global start
    progress('耗时',sc.frame_current,perf_counter()-start)
    start=perf_counter()
bpy.app.handlers.render_write.append(timeit)
bpy.ops.render.render(animation=True)
progress('渲染完成')
