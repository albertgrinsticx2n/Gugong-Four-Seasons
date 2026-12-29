import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cinema import *
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
g=load_selection(s,lambda k:k in ('E07','S21','S01','S30','S32N','S33N','S14','S20','S37','S22','S12','S13','E01','E02','W00'))
dg=bpy.context.evaluated_depsgraph_get()
dg.update()
for c in ['S21','E07']:
    for o in list(g[c].all_objects)[:5]:
        print(o.name,len(o.data.polygons),o.data.name,[m.name for m in o.data.materials])
for y in (216,236,252,283,312):
    print('Y',y)
    prev=''
    for x in np.arange(117.7,123.9,.075):
        v=s.ray_cast(dg,V((x,y,4.51)),V((0,0,-1)))
        if not v[0]:continue
        o=v[4]
        idx=o.data.polygons[v[3]].material_index if 0<=v[3]<len(o.data.polygons) else -1
        obs=(o.name,round(v[1].z,3),o.material_slots[idx].name if idx>=0 else None)
        if obs!=prev:print('   ',round(x,2),obs)
        prev=obs
