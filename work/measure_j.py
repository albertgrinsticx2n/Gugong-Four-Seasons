from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from craft import *
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(str(libpath(6)),link=True)as(src,dst):dst.collections=[c for c in src.collections if c.startswith('054  ')and c.endswith(' · 校订')]
col=dst.collections[0];bpy.context.scene.collection.children.link(col);bpy.context.view_layer.update()
for o in col.all_objects:
    if not (('地屏'in o.name and '当心'in o.name)or '砖墙与天花'in o.name):continue
    print(o.name,flush=True)
    me=o.data
    a=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',a)
    m=np.array(o.matrix_world);a=a.reshape((-1,3))@m[:3,:3].T+m[:3,3]-[0,257,4.1771009365]
    for n in range(len(me.materials)):
        ps=[p for p in me.polygons if p.material_index==n];ids=set(i for p in ps for i in p.vertices)
        if not ids:continue
        xx=a[list(ids)];print(me.materials[n].name,len(ids),np.round(xx.min(0),4),np.round(xx.max(0),4),flush=True)
        if '地屏'in o.name:
            pp=max(ps,key=lambda p:p.area)
            if pp.area>.13:print('面',pp.area,np.round(a[list(pp.vertices)][:4],4),flush=True)
