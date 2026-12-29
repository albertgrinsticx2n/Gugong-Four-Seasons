import bpy, numpy as np, mathutils as mu, sys, json
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import Counter
s=bpy.data.scenes[0]
bpy.context.window.scene=s
def probe(n,origin,dir='z',prt=True):
    o=s.objects.get(n)
    verts=[o.matrix_world@v.co for v in o.data.vertices]
    F=[p.vertices[:] for p in o.data.polygons]
    b=BVHTree.FromPolygons(verts,F)
    D=dict(z=(0,0,-1),x=(1,0,0),y=(0,1,0))[dir]
    out=[]
    for a in origin:
        pt,norm,i,d=b.ray_cast(Vector(a),Vector(D),4000)
        w=round(pt['xyz'.index(dir)],3) if pt else -99
        out.append([a,w,o.material_slots[o.data.polygons[i].material_index].name.split(' ')[0] if pt else ''])
    if prt:print(n,' '.join(str(tuple(round(k,3) for k in pt if k not in [-999,999,0]))+'='+str(z)+m[:2] for pt,z,m in out))
    return out
probe('午门 · 城台与券脸',[(-999.,y,z) for y in [-488,-486,-478,-466] for z in [1.7]],'x')
probe('午门 · 城台与券脸',[(0,y,z)for y in [-488,-487,-484,-480,-475,-470,-464,-463] for z in [1,3,4.5,6]],'x')
probe('午门 · 城台与券脸',[(x,y,-999)for y in [-481,-475]for x in range(0,9)],'z',False)
probe('午门 · 城台与券脸',[(x,y,.7)for y in [-486,-475,-464]for x in [0,1,2,3]],'z')
probe('午门 · 城台与券脸',[(x,y,999) for y in [-487,-475,-464,-520] for x in [0,20,26,43,65]])
probe('午门 · 朱扉、门钉与铜环',[(x,-999,2.5)for x in np.arange(0,4.6,.25)],'y')
probe('001 太和门',[(0,y,999)for y in range(-318,-273)])
probe('001 太和门',[(x,y,999)for y in [-296,-304,-310,-314]for x in [2,4,7,10,13,16,18,21,23,25,27,29,30]])
for o in ['庭院 · 砖地','宫巷与甬道','御路 · 御道石','场地土体 · 浅基预留','午门 · 墩台截面','内金水桥 3']:
    probe(o,[(x,y,999)for y in [-582,-565,-519,-485,-475,-465,-461,-445,-410,-398,-390,-381,-373,-343,-277,-228,-178,-151]for x in [0,8]])
for n in ['午门 · 城台与券脸','午门 · 朱扉、门钉与铜环','001 太和门','庭院 · 砖地','场地土体 · 浅基预留']:
    o=s.objects.get(n);print('SURF',n)
    for t in o.material_slots:
        verts=[o.matrix_world@o.data.vertices[v].co for p in o.data.polygons if o.material_slots[p.material_index].name==t.name for v in p.vertices]
        if not verts:continue
        ar=np.array(verts);print(t.name, np.round(ar.min(0),2),np.round(ar.max(0),2),Counter(np.round(ar[:,2],2)).most_common(4).__repr__().replace('np.float64',''))
for n in ['午门 · 城台与券脸','午门 · 朱扉、门钉与铜环']:
    o=s.objects[n]; ar=np.array([o.matrix_world@v.co for v in o.data.vertices]);ar=ar[abs(ar[:,0])<9];print('FRONT', n, ar.min(0),ar.max(0),np.unique(ar[:,0].round(2))[:15])
for n in ['001 太和门','032 乾清门','053 乾清宫','080 储秀宫']:
    o=s.objects[n];print(n,dict(o.items()))
for o in s.objects:
    if o.type=='MESH' and o.name[:4].isdigit() and o.keys(): print(o.name, dict(o.items()));break
