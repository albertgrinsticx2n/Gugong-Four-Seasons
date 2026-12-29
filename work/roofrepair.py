import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cinema import *
from mathutils.bvhtree import BVHTree
def repair(only=False):
    coll=bpy.data.collections.get('W00 · 六院原位')
    families=collections.defaultdict(list)
    for o in coll.all_objects:
        if o.type=='MESH' and any(v in o.name for v in ('望板与连檐','檩桁与瓜柱','椽与飞椽','板瓦','筒瓦')):families[o.name.split(' ')[0]].append(o)
    count=0
    for name,f in families.items():
        boards=[o for o in f if '望板与连檐'in o.name]
        beams=[o for o in f if '檩桁与瓜柱'in o.name]
        if not boards or not beams:continue
        vv=[];ff=[]
        for o in boards:
            st=len(vv)
            ff.extend([tuple(i+st for i in p.vertices) for p in o.data.polygons])
            vv.extend([tuple(o.matrix_world@v.co) for v in o.data.vertices])
        tree=BVHTree.FromPolygons(vv,ff)
        for beam in beams:
            m=beam.matrix_world;mi=m.inverted_safe()
            edits=[]
            for v in beam.data.vertices:
                x,y,z=m@v.co
                hit=tree.ray_cast(Vector((x,y,30.0)),Vector((0,0,-1)))
                if not hit[0]:continue
                dz=z-hit[0].z+.091
                if dz>.0:
                    edits.append((v.index,(x,y,z),dz))
            if edits:
                if name=='YK2':print(name,'max deviations',sorted(edits,key=lambda v:-v[2])[:4])
                count+=len(edits)
                if not only:
                    if beam.data.users>1:beam.data=beam.data.copy()
                    for idx,xyz,dz in edits:
                        beam.data.vertices[idx].co=mi@(V(xyz)-Vector((0,0,min(dz,1.15))))
                    beam.data.update()
    print('梁架避让屋面',count,len(families))
def diag():
    sc=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();dg.update()
    for y in [302.37,302.87,303.02,303.21,303.41,303.6,303.7,303.8,304.10,304.37]:
        h=sc.ray_cast(dg,V((-98.78,y,30)),V((0,0,-1)))
        o=h[4];print(round(y,3),o.name,round(h[1].z,3),o.material_slots[o.data.polygons[h[3]].material_index].name,flush=True)
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    g=load_selection(sc,lambda k:k=='W00',link=False)
    bpy.context.view_layer.update()
    diag();repair();diag()
