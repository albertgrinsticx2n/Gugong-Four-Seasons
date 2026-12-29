import bpy, sys, json, os, collections, mathutils, pathlib, time
from mathutils import Vector
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from job import SOURCE
p=SOURCE
os.chdir(pathlib.Path(__file__).resolve().parent)
from lighting_audit import audit_scene,file_hash
files=['Gugong-Spring-03','Zhonghedian','太和殿_整殿_V02','保和殿_整殿_V01','Xiliugong-04','东六宫_总模型_V02']
def vv(v): return [round(float(x),5) for x in v]
def save(name,data):
    pathlib.Path(name+'.json').write_text(json.dumps(data,ensure_ascii=False,indent=None),encoding='utf8')
for i,f in enumerate(files):
    b=str(p/(f+'.blend'))
    print('reading', f,flush=True)
    before=file_hash(pathlib.Path(b))
    bpy.ops.wm.open_mainfile(filepath=b,load_ui=False,use_scripts=False)
    s=bpy.context.scene
    d=bpy.data
    def mm(o):
        v=[o.matrix_world@Vector(pt) for pt in o.bound_box];return vv(map(min,zip(*v)))+vv(map(max,zip(*v)))
    a=audit_scene(s)
    a.update(source=pathlib.Path(b).name,source_sha256=before,source_unchanged=file_hash(pathlib.Path(b))==before)
    save(f'audit{i}',a)
    objs=[(o.name,o.type,o.data.name if o.data else None,mm(o),[c.name for c in o.users_collection],o.hide_render, o.hide_viewport,[m.type for m in o.modifiers],o.parent.name if o.parent else None,[t.name for t in o.material_slots],len(o.data.polygons) if o.type=='MESH' else 0, vv(o.matrix_world.translation),o.instance_collection.name if o.instance_collection else None) for o in s.objects]
    save(f'obs{i}',objs)
    ims=[(im.name,im.filepath, len(im.packed_files), im.source, im.users)for im in d.images]
    save(f'ims{i}',ims)
    coll=[(c.name,len(c.objects),[sub.name for sub in c.children],c.hide_render,c.hide_viewport) for c in [s.collection]+list(d.collections)]
    save(f'coll{i}',coll)
    conf=dict(name=f,scenes=[q.name for q in d.scenes],otherlibs=[l.filepath for l in d.libraries],nobjects=len(objs),nmeshes=len(d.meshes),polys=sum(len(m.polygons)for m in d.meshes),nmaterials=len(d.materials),nimages=len(ims),npacked=sum(bool(im[2]) for im in ims),ngroups=len(d.node_groups),coll=len(coll),unit=(s.unit_settings.system,s.unit_settings.scale_length),camera=s.camera.name if s.camera else None,render=s.render.engine,frames=(s.frame_start,s.frame_end),lights=len(a['lights']),classes=a['material_assignments'],obtypes=dict(collections.Counter(o[1] for o in objs)),mods=dict(collections.Counter(m for o in objs for m in o[7])),mem=(sum(len(m.vertices)for m in d.meshes),sum(len(m.loops)for m in d.meshes)),topcoll=coll[0][2][:20])
    save(f'con{i}',conf)
    print('RESULT',json.dumps(conf,ensure_ascii=False),flush=True)
