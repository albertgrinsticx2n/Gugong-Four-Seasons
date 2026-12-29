import sys,os,re,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ornament import *
out=ROOT/'cleanlibs'/libpath(7).name
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'cleanlibs'/'G_raw.blend'),load_ui=False,use_scripts=False)
bpy.context.preferences.filepaths.save_version=0
for li in bpy.data.libraries:li.filepath='//'+li.filepath.split('/')[-1]
MATS.update({m.get('工种'):m for m in bpy.data.materials if not m.library and m.get('工种')})
s=bpy.context.scene
g={c.name[:3]:c for c in s.collection.children}
from g2detail import decorate
decorate(g)
tr=g['G04']
from stonepair import pair
pair(tr)
for o in list(tr.objects):
    if o.name.startswith('太和门 · 汉白玉望柱'):bpy.data.objects.remove(o,do_unlink=True)
B=Builder();tz=3.82482;ty=-296
for ss in (-1,1):
    parapet(B,(ss*29.47,-13.29),(ss*29.47,13.29),0,.95)
    for sy in (-1,1):
        for x1,x2 in [(5.048,14.737),(20.381,29.49)]:parapet(B,(ss*x1,sy*13.30),(ss*x2,sy*13.30),0,.968)
        for xx in (5.042,14.72,20.38):
            parapet(B,(ss*xx,sy*13.48),(ss*xx,sy*20.994),.03,.939,1.885,level=-3.337 if sy==1 else -3.419)
            B.box(ss*xx,sy*21.13,-3.481,.489,.628,.578,'stone2')
B.make('太和门 · 汉白玉望柱与垂带',tr,m=T(0,ty,tz))
# Import only the two appropriate relief meshes
with bpy.data.libraries.load(str(ROOT/'cleanlibs'/libpath(0).name),link=True)as(src,dst):
    dst.objects=['第1重 · 三龙御路石','1重 · 0002 环龙柱头','1重 · 0002 望柱']
slab,carve,post=dst.objects
# slope-correct stretching maps the two edges of the slab exactly onto the coping with a very slight reveal
for side in (-1,1):
    height=3.886-(.416 if side<0 else .49)
    mat=T(0,-296+side*21.027,.416 if side<0 else .49)@R(pi if side==1 else 0.)@S(1.388/1.5945,7.507/5.6858,height/2.54)@T(0,158.289,-.687)
    a=place(slab,tr,mat@slab.matrix_basis)
    a.name='太和门 · 南陛云龙石'if side<0 else '太和门 · 北陛云龙石'
    a['形制说明']='同类三龙御路石纹样拟配门基，非逐纹测绘'
def brdetail():
    bridge=newcol('G06 · 内金水桥 · 补刻柱头',s.collection)
    for j in range(1,6):
        p=np.load(ROOT/f'br{j}.npy')
        x0,y0,z0=p.min(0);u,v,w=p.max(0)
        count=14 if j==3 else 12
        for x,sg in [(x0+.182,-1),(u-.182,1)]:
            sub=p[np.abs(p[:,0]-x)<.049]
            for y in np.linspace(y0+.164,v-.164,count):
                top=sub[np.abs(sub[:,1]-y)<.19,2].max()
                a=place(carve,bridge,T(float(x),float(y),float(top-.372))@R(pi if sg<0 else 0)@S(1.07,1.07,1.064)@T(47.32,150.5835,-4.3484)@carve.matrix_basis)
                a.name=f'金水桥{j} · 望柱浮雕'
    return bridge
brdetail()
# Cast studs and decorative doorway edges of Wumen, for the entrance tracking shot
b=Builder()
for x in [-2.7,2.7]:
    b.box(x,-487.22,.147,.228,.236,4.184,'red2')
    for j in range(3):
        b.box(x,-487.26,.574+1.75*j,.269,.245,.171,'bronze3')
        b.sphere((x,-487.397,.659+1.75*j),(.046,.022,.046),'brass',8,4)
b.make('门轴与包铁',g['G05'])
# The material library must remain relative to the companion S, T and B files.
for li in bpy.data.libraries:
    if not li.filepath.startswith('//'):li.filepath='//'+Path(li.filepath).name
print([(li.filepath,li.is_missing)for li in bpy.data.libraries],flush=True)
info={c.name[:3]:[c.name,len(c.all_objects)]for c in s.collection.children}
store('groups7',info)
bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out),check_existing=False,compress=True,relative_remap=False)
