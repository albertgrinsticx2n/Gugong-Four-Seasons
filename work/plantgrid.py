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
from mathutils.bvhtree import BVHTree
ray=Vector((0,0,-1))
base=[o for o in ted if o[2]>0]
xy=np.array([o[1:3] for o in base])
store('locs',base)
d=.42
radius=28;w=radius*2+1;span=d*radius
H=np.zeros((len(base),w,w),'f')
N=np.zeros_like(H,dtype='i');names=['']
c=0;v=0
for ins in dg.object_instances:
    o=ins.object
    if o.type!='MESH' or o.hide_render:continue
    nm=o.name
    if any(wd in nm for wd in ('花盆 ·','花头','金字','琉璃字','檩头','翘飞','屋面装饰')):continue
    M=ins.matrix_world.copy()
    bb=[M@V(p) for p in o.bound_box]
    vtx=list(zip(*bb));x0,y0,z0=[min(x)for x in vtx];x1,y1,z1=[max(x) for x in vtx]
    if z1<.2 or (x1-x0<.1 and y1-y0<.1):continue
    ix=np.where((xy[:,0]>=x0-span)&(xy[:,0]<=x1+span)&(xy[:,1]>=y0-span)&(xy[:,1]<=y1+span))[0]
    if not len(ix):continue
    c+=1
    m=M.inverted_safe();r=(m.to_3x3()@ray).normalized()
    tree=None
    for j in ix:
        x,y=xy[j];x-=span;y-=span
        lx=max(0,ceil((x0-x)/d));ly=max(0,ceil((y0-y)/d));ux=min(w,int((x1-x)/d)+1);uy=min(w,int((y1-y)/d)+1)
        if ux<=lx or uy<=ly or H[j,ly:uy,lx:ux].min()>z1:continue
        if tree is None:
            tree=BVHTree.FromObject(o.original,dg);names.append(nm)
        for l in range(ly,uy):
            for i in range(lx,ux):
                if H[j,l,i]>z1:continue
                p=tree.ray_cast(m@V((x+i*d,y+l*d,34)),r)[0]
                v+=1
                if p:
                    hh=(M@p).z
                    if H[j,l,i]<hh:H[j,l,i]=hh;N[j,l,i]=len(names)-1
    if c%1500==0:progress('进度',c,v)
    del tree
for i,(nm,x,y,z,h)in enumerate(base):
    print(i,nm[:7],round(x,2),round(y,2),round(z,2),round(h,2),round(float(H[i,radius,radius]),2),names[N[i,radius,radius]],round(float(H[i,radius-3:radius+4,radius-3:radius+4].max()),2))
np.save(ROOT/'heightcheck.npy',H)
store('surface',names);np.save(ROOT/'names.npy',N)
progress('done',v)
