"""Reconcile the new A assemblies with existing relative links. Save only into staging, then load elsewhere for validation."""
import sys,os,gc,re,shutil,hashlib,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from innercourt import *
def filehash(f):
    with f.open('rb')as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def merge():
    if not PREVIOUS.exists():
        shutil.copy2(libpath(6),PREVIOUS)
        store('inner/before',dict(sha256=filehash(PREVIOUS),groups=read('groups6'),built=read('built')))
    before=read('inner/before')
    assert before['sha256']==filehash(PREVIOUS)
    bpy.ops.wm.open_mainfile(filepath=str(PREVIOUS),load_ui=False,use_scripts=False)
    bpy.context.preferences.filepaths.save_version=0
    sc=bpy.context.scene
    memo=read('inner/edits')
    original={p.name[:3]:p for p in sc.collection.children}
    failed=[]
    for k,v in memo.items():
        n=int(k);key='A'+sites[k]['district'][:2]
        prev=[ob for ob in original[key].objects if ob.name[:5]==f'{n:03d}  ']
        if len(prev)!=1:
            failed.append((k,len(prev),[o.name for o in original[key].objects if o.name.startswith(str(n).zfill(3))]));continue
        bpy.data.objects.remove(prev[0],do_unlink=True)
    assert not failed,failed
    bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
    originmats={str(mat.get('工种')):mat for mat in bpy.data.materials if mat.get('工种') and mat.library is None}
    with bpy.data.libraries.load(str(SOURCEBLEND),link=False)as (src,dst):
        names=[n for n in src.collections if re.match(r'^\d{3}  ',n)and n.endswith(' · 校订')]
        assert len(names)==len(memo),names
        dst.collections=names
    for c in dst.collections:
        assert c is not None
        k=str(c['标记']);key='A'+sites[k]['district'][:2]
        assert k in memo
        original[key].children.link(c)
        print(k,original[key].name,len(c.all_objects),flush=True)
    for mat in list(bpy.data.materials):
        if mat.library:continue
        tag=mat.get('工种')
        if not tag or tag not in originmats:continue
        if mat!=originmats[tag]:mat.user_remap(originmats[tag])
    bpy.context.view_layer.update()
    bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
    for li in bpy.data.libraries:
        nm=Path(bpy.path.abspath(li.filepath)).name
        if nm==SOURCEBLEND.name:
            refer=[(type(ob).__name__,ob.name) for ob in bpy.data.user_map().keys() if ob.library==li]
            print('核对临时来源',li.users,len(refer),refer[:4],flush=True)
            if not refer:continue
        assert nm in (libpath(1).name,libpath(2).name),nm
        li.filepath='//'+nm
        if not (WORK/nm).exists():shutil.copy2(PARTS/nm,WORK/nm)
    g={p.name[:3]:[p.name,len(p.all_objects)] for p in sc.collection.children}
    assert set(g)==set(before['groups'])
    assert len(sc.objects)==341-len(memo)+sum(len(c.all_objects) for c in dst.collections)
    store('inner/aftergroups',g)
    rows=[memo.get(str(r[0]),r)for r in before['built']]
    store('inner/afterbuilt',rows)
    sc['校订记录']='七组建筑按公开形制与制作台基校订。见制作说明与补建索引。'
    print('准备写入',len(sc.objects),len(bpy.data.meshes),[(li.name,li.filepath)for li in bpy.data.libraries],flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(CANDIDATE),relative_remap=False,compress=True,check_existing=False)
def verify():
    bpy.ops.wm.open_mainfile(filepath=str(CANDIDATE),load_ui=False,use_scripts=False)
    bpy.context.view_layer.update()
    s=bpy.context.scene
    bad=[]
    for key in ['collections','meshes','objects','images','materials','actions','curves','node_groups','libraries']:
        for data in getattr(bpy.data,key):
            if data.is_missing:bad.append((key,data.name))
    assert not bad,bad[:25]
    for li in bpy.data.libraries:
        assert Path(bpy.path.abspath(li.filepath)).name in [libpath(1).name,libpath(2).name],li.filepath
        assert li.filepath.startswith('//')and Path(bpy.path.abspath(li.filepath)).is_file()
        assert os.path.normpath(bpy.path.abspath(li.filepath))==os.path.normpath(WORK/Path(bpy.path.abspath(li.filepath)).name)
    groups=read('inner/aftergroups')
    assert {p.name[:3]:[p.name,len(p.all_objects)]for p in s.collection.children}==groups
    obs=list(s.objects)
    recs=read('inner/edits')
    for k,row in recs.items():
        n=int(k); key='A'+sites[k]['district'][:2]
        col=next(c for c in bpy.data.collections[groups[key][0]].children if c.get('标记')==n)
        mat_bounds=[]
        for ob in col.all_objects:
            if ob.type not in ('MESH','CURVE'):continue
            assert not ob.hide_render,ob.name
            if ob.type=='MESH':assert ob.data.polygons,ob.name
            for slot in ob.material_slots:assert slot.material,(ob.name,'material')
            mat_bounds.extend([tuple(ob.matrix_world@V(p)) for p in ob.bound_box])
        pts=np.asarray(mat_bounds)
        lo,hi=pts.min(axis=0),pts.max(axis=0)
        assert np.isfinite(pts).all()and abs(lo[0]-row[2])<42 and abs(hi[1]-row[3])<35,(k,lo,hi)
        print(row[1],len(col.all_objects),np.round(lo,3).tolist(),np.round(hi,3).tolist(),flush=True)
    assert all(sum(ob.name.startswith(f'{r[0]:03d}  ')for ob in obs)==1 for r in read('inner/afterbuilt'))
    out=dict(sha256=filehash(CANDIDATE),objects=len(obs),meshes=len(bpy.data.meshes),revised=list(recs),missing=bad)
    store('inner/verification',out);print(out,flush=True)
if __name__=='__main__':
    for arg in sys.argv[sys.argv.index('--')+1:]:
        {'merge':merge,'verify':verify}[arg]()
