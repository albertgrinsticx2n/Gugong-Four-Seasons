import sys,os,gc,time,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from assembly import *
args=sys.argv[sys.argv.index('--')+1:]
j=int(args[0])
s=openunit(j,report='skip'not in args)
if 'skip'not in args:
    from verifyassembly import assess
    assess(s,j)
def device():
    c=bpy.context.preferences.addons['cycles'].preferences
    c.compute_device_type='OPTIX'
    c.refresh_devices()
    active=[]
    for d in c.devices:
        d.use=(d.type=='OPTIX')
        if d.use:active.append(d.name)
    progress('GPU',active)
    assert active
    s.cycles.device='GPU';s.render.use_persistent_data=True
    s.render.compositor_device='GPU'
device()
fn=args[1];a,b=bounds(j)
size=int(args[2]);samples=int(args[3])
s.render.resolution_x=size;s.render.resolution_y=round(size*.5625);s.render.resolution_percentage=100
s.cycles.samples=samples
if 'adaptive'in args:
    s.cycles.use_adaptive_sampling=True
    s.cycles.adaptive_threshold=.048
    s.cycles.adaptive_min_samples=max(14,samples//3)
if 'quality' in args:s.cycles.denoiser='OPENIMAGEDENOISE'
if 'still' in args:s.render.use_motion_blur=False
if 'noseed' in args:s.cycles.use_animated_seed=False
s.render.use_persistent_data=True
s.render.use_overwrite=False
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.color_depth='8'
s.render.image_settings.compression=17
s.render.dither_intensity=1.0
dest=ROOT/'footage'/fn
dest.mkdir(parents=True,exist_ok=True)
# The published run-*.jsonl files are the provenance of the released PNGs.
log=dest/('run-local-%02d.jsonl'%j)
start=perf_counter()
def note(sc,*data):
    global start
    dt=perf_counter()-start
    path=sc.render.frame_path(frame=sc.frame_current)
    item={'shot':j,'frame':sc.frame_current,'elapsed':round(dt,4),'wall':time.time(),'samples':samples,'file':os.path.basename(path)}
    progress('成像',sc.frame_current,round(dt,3))
    with log.open('a',encoding='utf8') as fd:fd.write(json.dumps(item,ensure_ascii=False,allow_nan=False)+chr(10))
    start=perf_counter()
bpy.app.handlers.render_write.append(note)
def fire(f1,f2,prefix):
    global start
    s.frame_start=f1;s.frame_end=f2;s.frame_set(f1)
    s.render.filepath=str(dest/(prefix+'#####'))
    start=perf_counter()
    progress('拍摄',f1,f2,size,samples,s.cycles.denoiser)
    bpy.ops.render.render(animation=True)
    progress('成段',f1,f2)
if args[4] in ('edge','cross'):
    indices=[a,min(6960,b+1)] if j>=0 else [1,1201,2421,3381,4111,5691,6960]
    if args[4]=='cross':
        for item in args[5:]:
            try:idx=frame(float(item))
            except:continue
            indices.append(idx)
    for f in sorted(set(indices)):
        fire(f,f,'s%02d_'%j)
elif args[4]=='poses':
    for t in args[5:]:
        try:idx=frame(float(t))
        except:continue
        fire(idx,idx,'s%02d_'%j)
elif args[4]=='all':fire(a,b,'g_')
else:
    f1=int(args[4]);f2=int(args[5])
    if f1==0:f1=a
    if f2==0:f2=b
    fire(f1,f2,'g_')
progress('OK',fn)
