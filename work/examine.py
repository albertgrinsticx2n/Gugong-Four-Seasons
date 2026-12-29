import sys,os,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from job import *
for name in sys.argv[sys.argv.index('--')+1:]:
    f=(ROOT/'cleanlibs' if name=='raw' else PARTS)/libpath(7).name
    bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    print('G',f,len(s.objects),len(bpy.data.meshes),len([m for m in bpy.data.meshes if m.is_missing]),[(l.filepath,l.is_missing)for l in bpy.data.libraries])
    for c in s.collection.children:
        print(c.name,len(c.all_objects),sum(len(o.data.polygons) for o in c.all_objects if o.type=='MESH' and o.data))
    for o in [o for o in s.objects if '太和门 A06 檐柱' in o.name or '午门 A06 檐柱'in o.name][:4]:
        print(o.name,o.location[:],o.data.name,o.data.library.filepath,len(o.data.polygons))
