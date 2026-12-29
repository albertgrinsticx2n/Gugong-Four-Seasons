"""Check the animated hail, petals, birds and windblown leaves against the evaluated camera track."""
import sys,math,os,collections,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from craft import *
from shotdefs import *
from mathutils.kdtree import KDTree
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
interests={'LP2','LY2','LP3','LM1','LX1'}
cs=load_groups(9,lambda k:k in interests)
for c in cs.values():s.collection.children.link(c)
s.frame_set(100)
a=np.load(ROOT/'collision'/'dense.npy')
ts=a[:,0]*60+1
p=a[:,1:4]
report={}
def coords(me):
    v=np.empty(len(me.vertices)*3,'f')
    me.vertices.foreach_get('co',v)
    return v.reshape(-1,3).astype('d')
def maxrad(o,vs):
    if o.data.shape_keys:
        r=0.
        for b in o.data.shape_keys.key_blocks:
            pts=np.array([tuple(v.co)for v in b.data])
            if b==o.data.shape_keys.reference_key:r+=np.linalg.norm(pts,axis=1).max()
            else:r+=np.linalg.norm(pts-vs,axis=1).max()
        return r
    return np.linalg.norm(vs,axis=1).max()
for key,group in cs.items():
    active=np.zeros(len(ts),bool)
    for j in range(11):
        if valid(j,key):
            f,g=bounds(j); active|=(ts>=f-.4)&(ts<=g+.4)
    rows=[]
    for obj in group.all_objects:
        assert obj.type=='MESH'and not obj.parent and len(obj.constraints)==0
        vs=coords(obj.data)
        anim=obj.animation_data
        fc={ (ch.data_path,ch.array_index):ch for ch in anim.action.layers[0].strips[0].channelbag(anim.action_slot).fcurves }
        vis=fc['hide_render',0]
        kfs=[tuple(k.co) for k in vis.keyframe_points]
        start=min(t for t,v in kfs if not v)
        end=max(t for t,v in kfs)
        ii=np.flatnonzero(active & (ts>=start-.4)& (ts<=end+.4))
        if not len(ii):continue
        t=ts[ii]
        def sample(path):
            if not (path,0)in fc:
                return np.broadcast_to(np.array(getattr(obj,path)),(len(t),3))
            return np.stack([np.fromiter(map(fc[path,j].evaluate,t),float,count=len(t))for j in range(3)],axis=1)
        pos=sample('location');sz=sample('scale')
        relative=p[ii]-pos
        if key=='LX1':
            assert np.all(sz==1.) and vs.shape[0]%6==0
            vp=vs.reshape(-1,6,3)
            centre=(vp[:,0,:]+vp[:,1,:])*.5
            rad=np.linalg.norm(vp-centre[:,None,:],axis=2).max(axis=1)
            tree=KDTree(len(centre))
            for i,xyz in enumerate(centre):tree.insert(xyz,i)
            tree.balance()
            hits=[tree.find(q)for q in relative]
            dist=np.array([r[-1]for r in hits])-rad.max()
            typ='snow'
        elif '积叶'in obj.name:
            mat=np.array(obj.matrix_world)
            vv=vs@mat[:3,:3].T+mat[:3,3]
            dist=p[ii,2]-vv[:,2].max()
            typ='fallen'
        else:
            dist=np.linalg.norm(relative,axis=1)-np.abs(sz).max(axis=1)*maxrad(obj,vs)
            typ='flying'
        x=int(dist.argmin())
        rows.append([round(float(dist[x]),5),round(float((t[x]-1)/60),5),obj.name,len(ii),typ])
    rows.sort();report[key]=dict(total=len(rows),evaluations=sum(r[-2]for r in rows),near=[r for r in rows if r[0]<.15],closest=rows[:3])
    print(key,len(rows),report[key]['evaluations'],rows[:2],len(report[key]['near']),flush=True)
store('checks/airborne',report)
