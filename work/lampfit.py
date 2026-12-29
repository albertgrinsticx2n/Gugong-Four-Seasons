import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cinema import *
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
g=load_selection(s,lambda k:k in ['S01','S05','S06','S10','S11','S12','S13','S14','S15','S18','S19','S21','S32N','S32S','S33N','S33S','S36B','S38','T01','B01','T22','B22','T02','B02','A11','A12','A13','A14','A15','A18','A19'])
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();dg.update()
plan=[]
def request(x,y,z,scale,id):plan.append([x,y,z,scale,id])
for y in [-132,-122.7,-115.67,-105,-92,-76,-61,-52,-42,-26,-7,11,27,43,49.4]:request(38.4,y,8.03,1.245,'台')
for y in [-137.6,-132.1,-126.6,-121.1]:request(9.58,y,8.03,1.12,'阶')
for y in np.arange(-266,95,18):request(94.17,float(y),z0(y,94.17),1.332,'庑')
for y in np.arange(139,320,12):request(27.4,float(y),z0(y,27.4),1.08,'苑')
for y in [-166.,-181.,-196.,-211.,-226.,-241.,-256.,-271.]:request(9.58,y,z0(y,9.58),1.244,'道')
# Test the ground under the four corners, the foot and the shade against the assembled, sloped sites.
dxy=sorted([(a,b) for a in (0.,-.68,.68,-1.41,1.41,-2.34,2.34,-3.52,3.52) for b in (0.,-.63,.63,-1.43,1.43)],key=lambda t:abs(t[1])*1.46+abs(t[0]))
cells=[(u,v)for u in (-1,0,1)for v in (-1,0,1)]
coord=np.asarray([[[[(sign*(x+dx+u*size*.427),y+dy+v*size*.427)for u,v in cells]for sign in(-1,1)]for dx,dy in dxy]for x,y,z,size,id in plan])
xy=coord.reshape(-1,2)
H=np.full(len(xy),-40.)
Vdir=V((0,0,-1))
for ins in dg.object_instances:
    o=ins.object
    if o.type!='MESH' or o.hide_render:continue
    m=ins.matrix_world.copy()
    bb=np.asarray([m@V(p)for p in o.bound_box])
    x,y,z=bb.min(0);X,Y,Z=bb.max(0)
    if Z<.05 or x>102 or X< -102 or Y< -280 or y>324 or z>31:continue
    ix=np.flatnonzero((xy[:,0]>x-.001)&(xy[:,0]<X+.001)&(xy[:,1]>y-.001)&(xy[:,1]<Y+.001)&(H<Z))
    if not len(ix):continue
    mi=m.inverted_safe()
    vv=(mi.to_3x3()@Vdir).normalized()
    tree=BVHTree.FromObject(o.original,dg)
    for i in ix:
        pt=tree.ray_cast(mi@V((*xy[i],45)),vv)[0]
        if pt is not None:H[i]=max(H[i],(m@pt).z)
    del tree
H=H.reshape(coord.shape[:-1])
stands=[]
for j,(x,y,z,sz,key)in enumerate(plan):
    choices=[]
    for i,(dx,dy)in enumerate(dxy):
        h=H[j,i]
        if h.max()-h.min()>.084 or abs(h.mean()-z)>.48:continue
        choices.append((abs(dx)+abs(dy)*1.46+abs(h.mean()-z),x+dx,y+dy,h[:,4]))
    if not choices:
        progress('落空',key,x,y,np.round(H[j,0,:,4],2))
        continue
    _,xx,yy,zz=min(choices,key=lambda t:t[0])
    for sg,h in zip((-1,1),zz):
        stands.append([float(sg*xx),float(yy),float(h),float(sz),key])
    if abs(x-xx)+abs(y-yy)>.05:progress('平移',key,round(xx,2),round(yy,2),round(float(zz[0]),2))
store('standpoints',stands)
progress('接地',len(stands))
