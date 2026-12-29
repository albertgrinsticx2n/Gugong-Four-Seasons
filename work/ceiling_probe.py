from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from craft import *
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(str(libpath(2)),link=True)as (source,dest):
    items=[n for n in source.objects if '天花 · 05间南 · 第01排' in n]
    print('对应',items,flush=True)
    if not items:print([n for n in source.objects if '天花' in n][:7],flush=True)
    dest.objects=items
o=dest.objects[0]
me=o.data
print(o.name,me.name,len(me.vertices),len(me.polygons),[m.name for m in me.materials],o.matrix_basis,flush=True)
a=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',a)
m=np.array(o.matrix_basis)
a=a.reshape((-1,3))@m[:3,:3].T+m[:3,3]
print('范围',a.min(axis=0),a.max(axis=0))
for dim in (0,1,2):
 x=a[:,dim];axis=np.unique(x)
 dist=np.diff(axis)
 print(dim,len(axis),[(round(axis[i],4),round(axis[i+1],4))for i in np.argsort(-dist)[:13]])
for n in range(len(me.materials)):
 ps=[p for p in me.polygons if p.material_index==n];ids=set(i for p in ps for i in p.vertices)
 if not ids:continue
 xx=a[list(ids)];print(n,len(ids),len(ps),np.round(xx.min(0),3),np.round(xx.max(0),3))
