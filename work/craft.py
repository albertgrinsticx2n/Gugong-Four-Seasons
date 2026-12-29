import bpy,os,sys,collections,random,math,mathutils,numpy as np
from math import sin,cos,pi,sqrt,atan2,radians,ceil,exp
from mathutils import Matrix,Vector
from job import *
# Design palette in sRGB. Keep surface roughness and metallic characteristics distinct from the colour.
PALETTE={
 'wall':('朱砂抹灰','9c3627',.9,0),'red':('廊柱朱漆','a72d1d',.34,.02),'red2':('槅扇地仗','79231c',.46,.02),
 'red3':('胭脂边梃','541a16',.48,0),'groove':('榫缝','25171a',.6,0),'bord':('护木油饰','462226',.55,0),
 'gold':('贴金','e8ad45',.34,.7),'lightgold':('沥粉浅金','ffda78',.28,.6),'brass':('铜包角','b87932',.38,.78),
 'blue':('石青彩画','15456a',.48,.04),'darkblue':('青金石','112844',.45,.03),'teal':('青绿彩画','146154',.5,.01),
 'mint':('二绿','34907b',.46,.01),'sky':('三青','4d8bb0',.46,.04),'ivory':('米白纸','c6b499',.74,0),
 'pane':('窗心纸绢','5b4232',.76,0),'glass':('菱花隔扇内','291e1b',.65,0),'wall2':('山墙青砖','5c5653',.81,0),
 'stone':('汉白玉','d7d1bd',.63,0),'stone2':('石栏阴角','b2aa99',.67,0),'stone3':('踏跺青白石','b8b3a6',.68,0),
 'plinth':('下碱条石','807971',.73,0),'court':('广场墁砖','797573',.87,0),'dark':('灰砖','464444',.75,0),
 'black':('苫背檐底','382622',.65,0),'tile':('琉璃黄','c68627',.35,.08),'tileA':('黄釉筒瓦','dc952a',.31,.08),
 'tileB':('黄釉暗瓦','bd7322',.39,.07),'tileC':('琉璃黄滴水','e9ad40',.29,.10),'ridge':('黄琉璃正脊','d48925',.33,.1),
 'shade':('瓦口阴','854321',.53,0),'greenTile':('孔雀绿釉','206352',.32,.08),'iron':('铁件','30262a',.53,.63),
 'bronze':('铜狮旧金','966638',.45,.77),'bronze2':('青铜包浆','395348',.48,.66),'bronze3':('铜狮蜡底','633916',.47,.7),
 'lantern':('朱纱灯笼','da2411',.64,0),'amber':('宫灯绢面','ff943c',.57,0),'tassel':('金丝流苏','d77521',.56,.05),
 'wood':('原木','764936',.7,0),'roofGrey':('灰筒瓦','514e4e',.69,0),'roofPale':('灰筒瓦旧','6a6258',.71,0),
 'grass':('草坡','435438',.98,0),'pine':('松荫','233e2a',.86,0),'pine2':('松林','3a5031',.83,0),'oak':('槐冠','586837',.91,0),
 'leaf':('槐叶','536c30',.88,0),'mount':('远山青黛','3d504f',.96,0),'mist':('千山','566c77',.97,0),'root':('古柏木','47382f',.89,0),
 'pink':('海棠花瓣','f8bdc5',.65,0),'pink2':('西府海棠','ffe7dd',.66,0),'pink3':('花萼','c95767',.65,0),'chart':('柳芽','91af40',.7,0),
 'floor':('金砖门道','6c5950',.56,0),'room':('窗下透光','b6622b',.66,0)}
MATS={}
def srgb(c):
    return tuple((int(c[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def material(k):
    if not isinstance(k,str):return k
    if k in MATS:return MATS[k]
    label,h,r,m=PALETTE[k];mat=bpy.data.materials.new('续建 · '+label)
    mat.use_nodes=True;mat.diffuse_color=srgb(h)
    bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=srgb(h);bs.inputs['Metallic'].default_value=m;bs.inputs['Roughness'].default_value=r
    mat['工种']=k;MATS[k]=mat
    return mat
def T(x,y,z):return Matrix.Translation((x,y,z))
def R(a):return Matrix.Rotation(a,4,'Z')
def S(x,y=None,z=None):return Matrix.Diagonal((x,x if y==None else y,x if z==None else z,1))
def V(v):return Vector(v)
def place(ob,c,m):
    if isinstance(ob,bpy.types.Object):
        a=ob.copy()
    else:a=bpy.data.objects.new(ob.name,ob)
    c.objects.link(a);a.matrix_world=m
    return a
def empty(c,name,m,collection=None):
    a=bpy.data.objects.new(name,None);c.objects.link(a)
    a.empty_display_type='PLAIN_AXES';a.empty_display_size=.25
    if collection:a.instance_type='COLLECTION';a.instance_collection=collection
    a.matrix_world=m
    return a
def newcol(name,par=None):
    c=bpy.data.collections.new(name)
    if par:par.children.link(c)
    return c
class Asset:
    def __init__(self,i):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        MATS.clear();self.i=i;self.s=bpy.context.scene;self.s.name=LIBS[i]+' · 米制原位'
        self.s.unit_settings.system='METRIC'
        self.g={};self.s.render.engine='CYCLES'
    def group(self,code,label):
        k=IDS[self.i]+code
        if not k in self.g:self.g[k]=newcol(k+' · '+label,self.s.collection)
        return self.g[k]
    def save(self,filename=None):
        i=self.i
        g={k:[c.name,len(c.all_objects)]for k,c in self.g.items()}
        store('groups'+str(i),g);print('GROUPS',g,flush=True)
        bpy.context.preferences.filepaths.save_version=0
        bpy.context.view_layer.update()
        print('SAVE',len(bpy.data.objects),'objects',sum(len(m.polygons)for m in bpy.data.meshes),'faces',flush=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(libpath(i)) if filename is None else filename,compress=True,check_existing=False,relative_remap=True)
def load_groups(i,pick=lambda k:True,link=True):
    table=read('groups'+str(i))
    names={n[0]:k for k,n in table.items() if pick(k)}
    if not names:return {}
    with bpy.data.libraries.load(str(libpath(i)),link=link) as (src,dst):
        dst.collections=list(names)
    if any(c==None for c in dst.collections):raise RuntimeError((i,names))
    return dict(zip(names.values(),dst.collections))
def cylinder_basis(a,b):
    d=V(b)-V(a);d.normalize()
    u=d.cross(V((0,0,1)) if abs(d.z)<.92 else V((0,1,0))).normalized()
    return u,d.cross(u)
ring_cache={}
def circle(n):
    if n not in ring_cache:ring_cache[n]=[(cos(2*pi*i/n),sin(2*pi*i/n))for i in range(n)]
    return ring_cache[n]
class Builder:
    def __init__(self):
        self.p=[];self.f=[];self.mat=[];self.sm=[];self.order={};self.trans=None
    def reset(self):self.trans=None
    def shift(self,m):self.trans=m
    def verts(self,pts):
        i=len(self.p)
        if self.trans is None:self.p.extend(pts)
        else:self.p.extend([tuple(self.trans@V(t))for t in pts])
        return i
    def mi(self,k):
        if k not in self.order:self.order[k]=len(self.order)
        return self.order[k]
    def face(self,face,k,smooth=False):
        self.f.append(face);self.mat.append(self.mi(k));self.sm.append(smooth)
    def poly(self,pts,k):self.face(tuple(range(self.verts(pts),len(self.p))),k)
    def cube(self,p,d,k):
        x,y,z=p;l,w,h=d;l*=.5;w*=.5;h*=.5
        a=self.verts(((x-l,y-w,z-h),(x+l,y-w,z-h),(x+l,y+w,z-h),(x-l,y+w,z-h),(x-l,y-w,z+h),(x+l,y-w,z+h),(x+l,y+w,z+h),(x-l,y+w,z+h)))
        self.f.extend(((a,a+3,a+2,a+1),(a+4,a+5,a+6,a+7),(a,a+1,a+5,a+4),(a+1,a+2,a+6,a+5),(a+2,a+3,a+7,a+6),(a+3,a,a+4,a+7)))
        self.mat.extend([self.mi(k)]*6);self.sm.extend([False]*6)
    def box(self,x,y,z,w,d,h,k):self.cube((x,y,z+h*.5),(w,d,h),k)
    def rings(self,pts,n,k,smooth=True,cap=True):
        m=len(pts)//n;a=self.verts(pts)
        for u in range(m-1):
            kk=k[u] if isinstance(k,list) else k
            b=a+u*n
            for i in range(n):
                j=(i+1)%n
                self.face((b+i,b+j,b+j+n,b+i+n),kk,smooth)
        if cap:
            self.face(tuple(range(a+n-1,a-1,-1)),k[0] if isinstance(k,list)else k)
            self.face(tuple(range(a+n*(m-1),a+n*m)),k[-1]if isinstance(k,list)else k)
    def lathe(self,x,y,profile,k,n=12,smooth=True,xy=1):
        self.rings([(x+r*c,y+r*s*xy,z)for z,r in profile for c,s in circle(n)],n,k,smooth)
    def cyl(self,x,y,z,r,h,k,n=12,rt=None):
        self.lathe(x,y,[(z,r),(z+h,rt if rt!=None else r)],k,n)
    def sphere(self,p,r,k,n=10,m=6,sm=True):
        x,y,z=p
        rx,ry,rz=(r,r,r) if isinstance(r,(int,float))else r
        pts=[]
        for j in range(m+1):
            a=pi*(.001+.998*j/m-.5)
            pts.extend([(x+rx*c*cos(a),y+ry*s*cos(a),z+rz*sin(a))for c,s in circle(n)])
        self.rings(pts,n,k,sm)
    def tube(self,a,b,r,k,n=6,r2=None,cap=True):
        if (V(b)-V(a)).length<.000001:return
        u,v=cylinder_basis(a,b)
        self.rings([tuple(V(pt)+u*(c*ra)+v*(s*ra)) for pt,ra in [(a,r),(b,r if r2 is None else r2)] for c,s in circle(n)],n,k,n>4,cap)
    def line(self,pts,r,k,n=7,rs=None):
        if len(pts)<2:return
        data=[];up=None
        for j,p in enumerate(pts):
            d=V(pts[min(j+1,len(pts)-1)])-V(pts[max(j-1,0)])
            if d.length<.000001:d=V((1,0,0))
            d.normalize()
            if up==None or abs(up.dot(d))>.99:up,v=cylinder_basis((0,0,0),d)
            v=d.cross(up).normalized();up=v.cross(d).normalized()
            rad=rs[j] if rs!=None else r
            data.extend([tuple(V(p)+up*(c*rad)+v*(s*rad))for c,s in circle(n)])
        self.rings(data,n,k,n>4)
    def grid(self,rows,k,sm=False,reverse=False):
        n=len(rows[0]);i=self.verts([p for row in rows for p in row])
        for j in range(len(rows)-1):
            for x in range(n-1):
                a=i+j*n+x
                f=(a,a+1,a+1+n,a+n)
                self.face(f[::-1] if reverse else f,k(j,x) if callable(k)else k,sm)
    def make(self,name,c=None,mat=None,m=None,bevel=0):
        if not self.p:return None
        me=bpy.data.meshes.new(name)
        me.from_pydata(self.p,[],self.f)
        for k in self.order:me.materials.append(material(k))
        me.polygons.foreach_set('material_index',np.asarray(self.mat,dtype=np.int32))
        me.polygons.foreach_set('use_smooth',np.asarray(self.sm,dtype=np.bool_))
        me.update()
        if not c:return me
        o=bpy.data.objects.new(name,me);c.objects.link(o)
        if m is not None:o.matrix_world=m
        if bevel:
            mod=o.modifiers.new('边沿柔光','BEVEL');mod.width=bevel;mod.segments=2;mod.limit_method='ANGLE';mod.angle_limit=.58;mod.harden_normals=True
        return o
