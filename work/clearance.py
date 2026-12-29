import sys,os,json,gc
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cinema import *
from shotdefs import valid,bounds,NAMES
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:]
A=np.load(ROOT/'flight.npy')[9:-9]
def resample(arr,ds=.052):
    gap=np.linalg.norm(np.diff(arr[:,1:4],axis=0),axis=1)
    n=np.maximum(1,np.ceil(gap/ds)).astype(int)
    starts=np.r_[0,np.cumsum(n)]
    idx=np.interp(np.arange(starts[-1]+1),starts,np.arange(len(starts)))
    return np.stack([np.interp(idx,np.arange(len(arr)),arr[:,j]) for j in range(4)],axis=1)
tt=resample(A)
p=tt[:,1:4];t=tt[:,0]
maxd=.92
rng=np.arange(0,len(p),120,dtype=int)
mins=np.minimum.reduceat(p,rng,axis=0)-maxd
maxs=np.maximum.reduceat(p,rng,axis=0)+maxd
def select(tag,k):
    if tag=='out':return k.startswith('D0')
    if tag in ('DT','DW','DB','DE','DS'):return k==tag
    if tag=='basement':return k in ('S08','S20')
    if tag=='flora':return k.startswith('S4') and ('御苑' in k or '环城' in k or '花' in k)
    if tag=='L':return k.startswith('L') and k not in ('LP2','LY2','LP3','LM1','LX1','L15')
    if tag=='stands':return k=='L15'
    if tag=='sm':return k[0]=='S'and not k.startswith(('S4','S36C','S36D','S39A','S39B','S08','S20'))
    if tag=='sd':return k.startswith(('S36C','S36D','S39A','S39B'))
    if tag=='sp':return k.startswith('S4')and '环城'not in k and '花' not in k and '御苑' not in k
    if tag=='zbt':return k[0]in 'ZBT'
    if tag=='el':return k[0] in 'EL'
    return k[0]in tag
def scan(tag):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    gc.collect()
    sc=bpy.context.scene
    sc.frame_set(6752 if tag=="stands" else 101)
    g=load_selection(sc,lambda k:select(tag,k))
    sc.frame_set(6752 if tag=='stands' else 101)
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    dg.update()
    results=[];spent=0;nob=0;nt=0;nb=0;ct=0;near=np.full(len(p),maxd)
    active=np.ones(len(t),dtype=bool)
    if tag in ('DT','DW','DB','DE','DS'):
        # Stand-ins only exist outside their corresponding native hall in these files.
        # Respect each shot's camera shutter and the neighbouring handle frames.
        active[:]=False
        for si in range(len(NAMES)):
            if valid(si,tag):
                a,b=bounds(si)
                active|=(t*60+1>=a-3)&(t*60+1<=b+3)
    if tag=='stands':active=t>70.65
    progress('检视',tag,len(p),len(g),int(active.sum()))
    for inst in dg.object_instances:
        o=inst.object
        if o.type not in ('MESH','CURVE','FONT','SURFACE','CURVES') or o.hide_render:continue
        nob+=1
        mat=inst.matrix_world.copy()
        bb=[mat@Vector(b) for b in o.bound_box]
        coords=list(zip(*bb));lo=np.array([min(v)for v in coords]);hi=np.array([max(v) for v in coords])
        pos=np.flatnonzero(np.all((maxs>=lo)&(mins<=hi),axis=1))
        if not len(pos):continue
        I=np.hstack([np.arange(rng[i],min(rng[i]+120,len(p)),dtype=int) for i in pos])
        I=I[active[I]&np.all((p[I]>=lo-maxd)&(p[I]<=hi+maxd),axis=1)]
        if not len(I):continue
        nb+=1
        mi=mat.inverted_safe();ms=min(max(abs(v),.0001) for v in mat.to_scale())
        if o.type=='MESH'and not len(o.data.polygons):continue
        # Use evaluated mesh with all visible modifiers applied. For uneven scales evaluate actual world vertices.
        world=False
        if o.type!='MESH' or max(map(abs,mat.to_scale()))/ms>1.01:
            m=o.to_mesh()
            if not m:continue
            if len(m.polygons)<280000:
                bvh=BVHTree.FromPolygons([mat@v.co for v in m.vertices],[tuple(f.vertices)for f in m.polygons])
                world=True;ms=1.
            o.to_mesh_clear()
        if not world:bvh=BVHTree.FromObject(o.original,dg)
        if not bvh:continue
        nearest=maxd;time=-99;hits=[];cc=0
        for j in I:
            pt=V(p[j])
            u=pt if world else mi@pt
            hit=bvh.find_nearest(u,maxd/ms)
            nt+=1
            if hit[0] is None:continue
            d=hit[3]*ms
            if d<near[j]:near[j]=d
            if d<nearest:
                nearest=d;time=t[j]
            if d<.064 and j<len(t)-1:
                v=V(p[j+1]);v=v if world else mi@v
                vv=v-u
                if vv.length>1e-8:
                    cc+=1
                    if bvh.ray_cast(u,vv.normalized(),vv.length+1e-5)[0] is not None:hits.append(t[j])
        ct+=cc
        del bvh
        if nearest<maxd:
            record=[round(nearest,5),round(time,4),o.name,len(hits),[round(v,4) for v in hits[:10]],list(np.round(lo,3)),list(np.round(hi,3))]
            results.append(record)
            if nearest<=.35:print('NEAR',record[:5],flush=True)
        if nb%300==0:progress('检查物件',nb,nob)
    results.sort();store('collision/'+tag,results)
    store('collision/stat_'+tag,dict(group=tag,objects=nob,checked=nb,points=int(active.sum()),hits=sum(x[3] for x in results),nearest=results[0]if results else None))
    if not nob:raise RuntimeError(('empty check',tag))
    np.save(ROOT/'collision'/(tag+'.npy'),near)
    progress('clear',tag,len(results),nob,nb,nt,ct,sum(x[3] for x in results))
    for x in results[:7]:print(x[:5])
(ROOT/'collision').mkdir(exist_ok=True)
np.save(ROOT/'collision'/'dense.npy',tt)
for tag in args:scan(tag)
