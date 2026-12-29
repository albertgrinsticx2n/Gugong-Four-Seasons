"""Build the validated A library in a separate directory and promote only that single generated file."""
from pathlib import Path
import sys,os,shutil,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
from job import *
DIR=ROOT/'rooms'/'approved'
SOURCE_A=ROOT/'inner'/libpath(6).name
FILE=DIR/libpath(6).name
def sha(path):
    with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def original_checks():
    assert sha(SOURCE_A)==read('inner/verification')['sha256']
    assert sha(libpath(6))in {sha(SOURCE_A),sha(FILE)if FILE.is_file()else None}
    for i in [1,2]:
        t=DIR/libpath(i).name
        if not t.is_file():shutil.copy2(libpath(i),t)
        assert sha(t)==sha(libpath(i))
def opencheck(f):
    import bpy
    bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
    bpy.context.view_layer.update()
    d=bpy.data
    missing=[(k,v.name)for k in ('objects','collections','actions','meshes','materials','node_groups','images','libraries','curves','fonts')for v in getattr(d,k) if v.is_missing]
    assert not missing,missing[:12]
    assert {Path(bpy.path.abspath(li.filepath)).resolve()for li in d.libraries}=={(f.parent/libpath(i).name).resolve()for i in(1,2)}
    assert all(li.filepath.startswith('//')for li in d.libraries)
    assert not any(im for im in d.images if im.filepath and im.source=='FILE'and not im.packed_file)
    sc=bpy.context.scene
    group=next(c for c in sc.collection.children_recursive if c.get('标记')==54)
    return sc,group
def make():
    import bpy
    from precision_time import improve,MATS
    DIR.mkdir(exist_ok=True,parents=True);original_checks()
    sc,group=opencheck(SOURCE_A)
    prev={o.name:tuple(float(k)for row in o.matrix_world for k in row)for o in sc.objects if o not in set(group.all_objects)}
    oldn=len(sc.objects)
    MATS.clear();MATS.update({m['工种']:m for m in bpy.data.materials if not m.library and '工种'in m})
    entries=improve(group)
    bpy.context.view_layer.update()
    bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
    for n,m in prev.items():
        assert tuple(float(k)for row in sc.objects[n].matrix_world for k in row)==m,n
    assert len(sc.objects)==oldn+161
    assert len(bpy.data.libraries)==2,[lib.filepath for lib in bpy.data.libraries]
    for lib in bpy.data.libraries:lib.filepath='//'+Path(bpy.path.abspath(lib.filepath)).name
    sc['交泰殿']='时器外形依馆刊文字与旧照推定。团龙天花沿用太和殿 T11 纹饰。后扆节录《交泰殿铭》。'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(FILE),compress=True,check_existing=False,relative_remap=False)
    print('更新时器',entries,len(prev),len(sc.objects),flush=True)
    check()
def check():
    import bpy,mathutils
    import numpy as np
    from mathutils.bvhtree import BVHTree
    sc,group=opencheck(FILE)
    groups={p.name[:3]:[p.name,len(p.all_objects)] for p in sc.collection.children}
    original=read('inner/aftergroups')
    assert set(groups)==set(original)
    assert all(groups[k][0]==v[0] and groups[k][1]==v[1]+(161 if k=='A12'else 0) for k,v in original.items())
    assert len(group.all_objects)==566,len(group.all_objects)
    obsv=list(group.all_objects)
    assert len([o for o in obsv if o.name.startswith('团龙天花')])==160
    selected=[o for o in obsv if '铜壶滴漏'in o.name or '大自鸣钟'in o.name]
    assert len(selected)==2
    # Confirm clearance around the now rotated towers with the existing columns, walls and coffered ceiling.
    def geo(o):
        me=o.data;arr=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',arr)
        mat=np.asarray(o.matrix_world);xyz=arr.reshape((-1,3))@mat[:3,:3].T + mat[:3,3]
        return xyz
    def box(o):
        a=np.asarray([o.matrix_world@mathutils.Vector(x)for x in o.bound_box])
        return a.min(0),a.max(0)
    def tree(o):
        return BVHTree.FromPolygons(geo(o).tolist(),[tuple(p.vertices)for p in o.data.polygons])
    stats=[];collision=[]
    for item in selected:
        assert len(item.data.polygons)>39000 and item.data.materials
        xyz=geo(item)
        assert np.isfinite(xyz).all()
        top=xyz[:,2].max()-4.1771009365;bottom=xyz[:,2].min()-4.1771009365
        assert .025<bottom<.0252 and top<5.88
        a,b=box(item);bvh=tree(item)
        for o in obsv:
            if o==item or o.type!='MESH' or not o.data.polygons:continue
            c,d=box(o)
            if (c>b).any() or (d<a).any():continue
            conflicts=bvh.overlap(tree(o))
            if conflicts:collision.append([item.name,o.name,len(conflicts)])
        stats.append(dict(name=item.name,height=round(float(top-bottom),5),floor=round(float(bottom),5),faces=len(item.data.polygons)))
    print('钟漏与周围组件',stats,collision,flush=True)
    assert not collision,collision
    result=dict(sha256=sha(FILE),objects=len(sc.objects),meshes=len(bpy.data.meshes),revised=list(read('inner/edits')),missing=[],collisions=collision,devices=stats)
    store('rooms/groups6',groups);store('rooms/timing',result)
    print('重载',result,flush=True)
def install():
    original_checks()
    confirm=read('rooms/timing')
    assert confirm['missing']==confirm['collisions']==[] and sha(FILE)==confirm['sha256']
    assert libpath(6).parent==PARTS
    if sha(libpath(6))!=confirm['sha256']:
        assert sha(libpath(6))==sha(SOURCE_A)
        temp=PARTS/'A_补建宫宇.installing'
        shutil.copy2(FILE,temp)
        assert sha(temp)==confirm['sha256']
        temp.replace(libpath(6))
    store('groups6',read('rooms/groups6'))
    print('校订入库',sha(libpath(6)),read('groups6')['A12'])
if __name__=='__main__':
    {'make':make,'check':check,'install':install}[sys.argv[-1]]()
