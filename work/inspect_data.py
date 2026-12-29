import bpy, sys, json, os, collections, mathutils, pathlib, time
from mathutils import Vector
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from job import SOURCE
p=SOURCE
os.chdir(pathlib.Path(__file__).resolve().parent)
from lighting_audit import audit_scene
files=['Gugong-Spring-03','Zhonghedian','太和殿_整殿_V02','保和殿_整殿_V01','Xiliugong-04','东六宫_总模型_V02']
def vv(v): return [round(float(x),5) for x in v]
def save(name,data):
    pathlib.Path(name+'.json').write_text(json.dumps(data,ensure_ascii=False,indent=None),encoding='utf8')
for i in [int(w)for w in sys.argv[sys.argv.index('--')+1:]]:
    b=str(p/(files[i]+'.blend'))
    print('reading', b,flush=True)
    bpy.ops.wm.open_mainfile(filepath=b,load_ui=False,use_scripts=False)
    d=bpy.data
    s=d.scenes[0]
    bpy.context.window.scene=s
    def mm(o):
        v=[o.matrix_world@Vector(pt) for pt in o.bound_box];return vv(map(min,zip(*v)))+vv(map(max,zip(*v)))
    if i==0 or not os.path.exists(f'obs{i}.json'):
        a=audit_scene(s)
        save(f'auditA{i}',a)
        obs=collections.defaultdict(list)
        for c in d.collections:
            for o in c.objects:obs[o.name].append(c.name)
        objs=[(o.name,o.type,o.data.name if o.data else None,mm(o),obs[o.name],o.hide_render, o.hide_viewport,[m.type for m in o.modifiers],o.parent.name if o.parent else None,[t.name for t in o.material_slots],len(o.data.polygons) if o.type=='MESH' else 0, vv(o.matrix_world.translation),o.instance_collection.name if o.instance_collection else None) for o in s.objects]
        save(f'obs{i}',objs)
    coll=[(c.name,len(c.objects),[sub.name for sub in c.children],c.hide_render,c.hide_viewport) for c in [s.collection]+list(d.collections)]
    save(f'colA{i}',coll)
    mat={}
    for m in d.materials:
        ns=m.node_tree.nodes if m.node_tree else []
        bs=next((n for n in ns if n.type=='BSDF_PRINCIPLED'),None)
        mat[m.name]=[vv(m.diffuse_color),m.metallic,m.roughness,[n.type for n in ns],(vv(bs.inputs[0].default_value),bs.inputs['Metallic'].default_value,bs.inputs['Roughness'].default_value,vv(bs.inputs['Emission Color'].default_value),bs.inputs['Emission Strength'].default_value) if bs else None,[(n.name,vv(n.outputs[0].default_value))for n in ns if n.type=='RGB'],[(vv(x.color),x.position) for n in ns if n.type=='VALTORGB'for x in n.color_ramp.elements]]
    save(f'mat{i}',mat)
    save(f'meta{i}',[str(list(s.items())),{c.name:str(list(c.items())) for c in d.collections if c.keys()},[[o.name,str(list(o.items()))]for o in s.objects if o.keys()][:200]])
    for j,t in enumerate(d.texts):pathlib.Path(f'text{i}-{j}.txt').write_text(t.name+'\n'+t.as_string(),encoding='utf8')
    print('RESULT',s.name,len(s.objects),len(d.meshes), [t.name for t in d.texts], flush=True)
