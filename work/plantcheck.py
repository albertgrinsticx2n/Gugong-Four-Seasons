import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cinema import *
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
g=load_selection(s,lambda k:k in ('S01','S05','S21','S11','S12','S13','S14','S15','S18','S19','S32N','S33N','S38','LY1','LP1') or k[0] in 'AWE')
ted=[]
for k in ('LY1','LP1'):
    for o in g[k].objects:
        if 'T' in o.name and '叶片'not in o.name and '花与蕾'not in o.name:
            ted.append((o.name,*o.matrix_basis.translation,o.dimensions.z))
    g[k].hide_viewport=True
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get();dg.update()
ray=Vector((0,0,-1))
def cast(x,y):
    result=s.ray_cast(dg,Vector((x,y,35)),ray)
    return (round(result[1].z,3),result[4].name) if result[0] else (-99,'')
U=range(-25,26);C=np.arange(-25,26,dtype=np.float32)*.42
tables=[];locs=[]
for nm,x,y,z,h in ted:
    h0,n=cast(x,y)
    ring=min(cast(x+r*cos(a*pi/4),y+r*sin(a*pi/4))[0] for r in (1.21,) for a in range(8))
    high=max(cast(x+r*cos(a*pi/4),y+r*sin(a*pi/4))[0] for r in (1.75,) for a in range(8))
    print(nm,round(x,2),round(y,2),round(z,2),round(h,1),h0,n,ring,high,flush=True)
    if y<0:continue
    tables.append(np.array([[cast(x+d,y+e)[0]for d in C]for e in C]))
    locs.append([nm,x,y,z,h])
np.save(ROOT/'heightcheck.npy',np.stack(tables))
store('locs',locs)
