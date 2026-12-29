from pathlib import Path
import os,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from assembly import *
def assess(s,j):
    cam=s.camera
    tracks={}
    for ob in (cam,cam.data):
        ad=ob.animation_data
        bag=ad.action.layers[0].strips[0].channelbag(ad.action_slot)
        for c in bag.fcurves:
            if c.data_path in ('location','rotation_quaternion','lens'):tracks[(c.data_path,c.array_index)]=c
    left,right=bounds(j)
    ff=list(range(left,right+1))
    a=np.load(ROOT/'flight.npy')[left+9:right+10]
    pos=np.asarray([[tracks['location',u].evaluate(f)for u in range(3)]for f in ff])
    rot=np.asarray([[tracks['rotation_quaternion',u].evaluate(f)for u in range(4)]for f in ff])
    lens=np.asarray([tracks['lens',0].evaluate(f)for f in ff])
    quat=np.array([tuple(Quaternion((0,0,1),-radians(h))@Quaternion((1,0,0),pi*.5+radians(e))@Quaternion((0,0,1),radians(r)))for h,e,r in a[:,4:7]])
    err=np.linalg.norm(pos-a[:,1:4],axis=1)
    angular=np.minimum(np.linalg.norm(rot-quat,axis=1),np.linalg.norm(rot+quat,axis=1))
    assert np.all((rot[1:]*rot[:-1]).sum(1)>0.99)
    length=float(np.linalg.norm(np.diff(pos,axis=0),axis=1).sum())
    report=dict(frames=len(ff),position_error=float(err.max()),quaternion_error=float(angular.max()),lens_error=float(abs(lens-a[:,7]).max()),distance=length)
    progress('全轨',j,report)
    assert err.max() <.0005 and angular.max()<.0002 and abs(lens-a[:,7]).max()<.0001
    store('checks/view%02d'%j,report)
def extract(s):
    def coords(obj):
        v=np.zeros(len(obj.data.vertices)*3,'f')
        obj.data.vertices.foreach_get('co',v)
        m=np.asarray(obj.matrix_world)
        return v.reshape(-1,3)@m[:3,:3].T+m[:3,3]
    for o in s.objects:
        if o.name.startswith('内金水河 · 水面'):
            np.save(ROOT/'checks'/'river-vertices.npy',coords(o))
            store('checks/river-faces',[list(p.vertices)for p in o.data.polygons])
            break
    report=[]
    for group in s.collection.children:
        groupobs=list(group.all_objects)
        meshset={o.data for o in groupobs if o.type=='MESH'}
        report.append([group.name,len(groupobs),len(meshset),sum(len(v.vertices)for v in meshset),sum(len(v.polygons)for v in meshset)])
    store('checks/groups',report)
    progress('构件组',report[:10])
    assert len(bpy.data.libraries)==10,len(bpy.data.libraries)
    assert len(s.timeline_markers)==len(CUES)
    assert len([d for d in bpy.data.images if d.source=='FILE'and d.filepath and not d.packed_file])==6
    for ob in bpy.data.objects:
        if ob.type=='MESH'and ob.name.startswith('太和殿')and not ob.data:raise ValueError(ob.name)
def inspect(j):
    s=openunit(j)
    assess(s,j)
    if j<0:extract(s)
if __name__=='__main__':
    for j in sys.argv[sys.argv.index('--')+1:]:inspect(int(j))
    progress('总装校验完毕')
