import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from craft import *
bpy.ops.wm.read_factory_settings(use_empty=True)
g=load_groups(0,lambda k:k in ('S34','S22','S11','S36CS','S36AS','S36DS','S31','S01','S10'))
s=bpy.context.scene
for k,c in g.items():s.collection.children.link(c)
bpy.context.view_layer.update()
def calc(o):
    x=np.zeros(len(o.data.vertices)*3,dtype='f')
    o.data.vertices.foreach_get('co',x)
    mat=np.array(o.matrix_world)
    return x.reshape((-1,3))@mat[:3,:3].T +mat[:3,3]
for nm in ['内金水桥 3 · 石栏','第1重 · 三龙御路石','第2重 · 三龙御路石','第3重 · 三龙御路石','1重 · 0002 望柱','1重 · 0002 环龙柱头','001 太和门','午门 · 城台与券脸','墁地 · 10 至 18 排']:
    o=s.objects[nm];v=calc(o)
    print(nm,'bounds',v.min(0).round(4),v.max(0).round(4))
    if nm=='内金水桥 3 · 石栏' or nm=='001 太和门':
        np.save('bridge' if nm[0]=='内' else 'tmgate',v)
    if nm.startswith('第'):
        mn=v[:,1].min();ln=np.ptp(v[:,1]);q=(v[:,1]-mn)/ln
        print('z vs y',[[round(float(g),4) for g in (v[(q>=a-.0125)&(q<=a+.0125),2].min(),v[(q>=a-.0125)&(q<=a+.0125),2].max())]for a in [0,.05,.25,.5,.75,.95,1]])
for j in range(1,6):
    o=s.objects[f'内金水桥 {j} · 石栏'];v=calc(o)
    np.save('br'+str(j),v)
    print(j,np.unique(v[v[:,2]>v[:,2].max()-.34,0].round(3))[:30])
