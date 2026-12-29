import sys,os,re,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ornament import *
asset=Asset(7)
# The 9-bay frame of the supplied Baohedian and hipped roof system of Taihedian
# serve as a shared construction vocabulary. Eave levels are fitted, not obtained by scaling a single entire hall.
bkeys=(2,3,4,5,6,7,8,9,10,11,15,16,17,18,19,20,24)
bhd=load_groups(3,lambda k:int(k[1:]) in bkeys,True)
thd=load_groups(2,lambda k:int(k[1:]) in (15,16,17,18,19,20,22),True)
print('Source frames ready',flush=True)
def structure(collections,c,t,part,label,filter=None):
    for k,col in collections.items():
        if int(k[1:]) not in part:continue
        sub=newcol(label+' · '+col.name[6:],c)
        for o in col.all_objects:
            at=o.matrix_basis.copy()
            if filter:
                at=filter(k,o,at)
                if at is None:continue
            a=place(o,sub,t@at)
            a.name=label+' '+o.name
            # expose sources on the group, only physical models are copied
        sub['参照构件']=col.name
wt=asset.group('01','午门 · 正楼')
wy=-475.5
wz=12.643
def no_bu(k,o,m):
    if k=='B07' and '后壁' in o.name:return None
    return m
structure(bhd,wt,T(0,wy,wz)@S(60.05/45.97,24.38/21.69,1.046)@T(*[-v for v in OFF[3]]),
    [2,3,4,5,6,7,8,9,10,11],'午门',no_bu)
structure(thd,wt,T(0,wy,wz)@S(60.05/60.11,25/33.33,.926)@T(*[-v for v in OFF[2]]),
    [15,16,17,18,19,20],'午门')
B=Builder()
B.box(0,0,-.538,61.23,25.17,.53,'stone2');B.box(0,0,-.075,61.45,25.18,.086,'stone')
B.box(0,0,-.015,59.86,24.86,.044,'floor')
for s in [-1,1]:
    B.box(0,s*9.67,7.52,52.4,.24,4.41,'red3')
    B.box(s*26.13,0,7.52,.24,19.24,4.41,'red3')
    B.box(0,s*10.24,9.83,52.4,.31,.18,'teal')
    B.box(0,s*10.24,10.01,52.4,.22,.10,'gold')
B.make('午门正楼 · 台明与封檐',wt,m=T(0,wy,wz))
plaque(wt,'午門',(0,wy-11.40,wz+11.36),2.75,3.43)
ww=asset.group('02','午门 · 钟鼓亭与雁翅楼')
for name,w,d,h,n,kind,double,depth,where in [
    ('钟鼓亭',10.02,10.02,5.5,3,'peak',False,3,[(s*43.0,wy,12.09,0)for s in (-1,1)]),
    ('阙亭',15.98,15.98,6.85,3,'peak',True,3,[(s*65.41,y,12.608,0)for s in (-1,1)for y in (-475.55,-552.5)]),
    ('雁翅楼 · 十三间',59.84,10.66,5.42,13,'gable',False,2,[(s*65.41,-514,12.09,-s*pi/2)for s in (-1,1)])]:
    B=Builder()
    hall(B,w,d,h,n,kind,depth,double,porch=name=='钟鼓亭')
    if name=='阙亭':
        B.box(0,0,-.51,17.42,17.42,.526,'stone2')
        B.box(0,0,-.102,17.65,17.65,.136,'stone')
    if name=='钟鼓亭':
        B.lathe(0,0,[(1.17,1.26),(1.28,1.32),(1.36,1.14),(2.4,1.05),(2.97,.85),(3.2,.45),(3.38,.33)],'bronze',34)
        B.box(0,0,3.58,7.35,.36,.44,'red3')
    me=B.make(name)
    for x,y,z,r in where:
        o=place(me,ww,T(x,y,z)@R(r));o.name=('东'if x>0 else '西')+name
    print('BUILT',name,flush=True)
# Golden nail-studded central gate assembly. The central approach remains open and side leaves retain traditional fittings.
tc=asset.group('03','太和门 · 九间四进深')
ty=-296
tz=3.82482
xt=1.107;yt=1.016;zt=.925
def gate_filter(k,o,at):
    if k=='B07' and ('后壁' in o.name or any('明间后壁' in c.name for c in o.users_collection)):return None
    if k=='B02' and o.name.startswith(('C','D')):
        if o.name.startswith('C'):return None
        return T(0,-3.86,0)@at
    return at
structure(bhd,tc,T(0,ty,tz)@S(xt,yt,zt)@T(*[-v for v in OFF[3]]),[2,3,5,6,7,8,9,10,11,15,16,17,18,19,20,24],'太和门',gate_filter)
print('Frame G03',flush=True)
B=Builder()
# gate partition with pivot sockets, lintels, casements and nail grids
xs=[xt*x for x in [-22.985,-20.15,-14.5,-8.90,-3.40,3.40,8.9,14.5,20.15,22.985]]
for idx,(a,d) in enumerate(zip(xs[:-1],xs[1:])):
    w=d-a;x=(a+d)/2
    for side in [0,1]:
        B.shift(R(side*pi))
        beam(B,x,0,5.61,w,.913,1.10,2)
        B.box(x,0,6.54,w,.35,.148,'red3')
        B.box(x,0,6.70,w,.41,.085,'gold')
        B.box(x,0,6.78,w,.33,1.98,'wall')
        B.box(x,0,7.84,w,.43,.60,'teal')
        B.box(x,0,8.4,w,.49,.10,'red')
        B.reset()
    if idx not in [3,4,5]:
        B.box(x,0,0,w,.526,5.662,'wall')
        B.box(x,0,0,w,.61,.79,'wall2')
        for j in [-1,1]:
            B.box(x,j*.303,.79,w,.1,.135,'stone2')
            for k in range(6):
                B.box(x-w*.5+(k+.5)*w/6,.276*j,.89,.068,.146,4.77,'red2')
    else:
        B.box(x,0,5.158,w,.62,.51,'red2')
        B.box(x,0,5.011,w,.64,.16,'red')
        B.box(x,0,4.961,w,.60,.047,'gold')
        B.box(x,0,.002,w,.53,.19,'red3')
        B.box(x,0,.146,w,.56,.055,'brass')
        for j in [-1,1]:
            B.box(x+(w*.5-.52)*j,0,.01,.27,.645,5.174,'red2')
            B.box(x+(w*.5-.57)*j,-.347,0,.073,.044,5.12,'brass')
            B.box(x+j*(w*.5-.39),0,0,.59,.732,.43,'stone')
            B.box(x+j*(w*.5-.38),0,.43,.48,.721,.091,'stone2')
        L=(w-1.395)*.5
        for f in [-1,1]:
            if idx==4:
                M=T(x+f*(w*.5-.757),L/2,.208)@R(-f*pi*.5)
            else:M=T(x+f*(L*.5+.01),0,.208)
            B.shift(M)
            B.box(0,0,0,L-.018,.198,4.743,'red')
            for i in range(9):
                for j in range(9):
                    a=(i-4)*L*.106;zz=.315+j*.517
                    B.tube((a,-.095,zz),(a,-.127,zz),.074,'brass',11)
                    B.sphere((a,-.113,zz),.0635,'gold',10,5)
            for j in range(6):B.box(0,.129,.231+j*.879,L,.18,.187,'red2')
            for j in [-1,1]:
                B.box(j*L*.457,-.108,.012,.056,.026,4.706,'red2')
                B.box(j*L*.456,.119,.001,.164,.11,4.717,'red2')
            xc=-f*L*.289
            B.sphere((xc,-.131,1.94),(.213,.057,.245),'brass')
            B.sphere((xc,-.171,1.92),(.147,.122,.165),'gold')
            B.line([(xc+.139*cos(a),-.247,1.754+.142*sin(a))for a in [k*pi/15 for k in range(31)]],.028,'brass',8)
            B.reset()
        for z in [5.246,5.486]:
            for i in (-3,-1,1,3):
                B.tube((x+i*.453,-.32,z),(x+i*.453,-.43,z),.065,'gold',10)
# Connect the front and rear screens of the upper storey, leaving through bays clear below.
for sign in [-1,1]:
    B.box(sign*20.15*xt,0,.02,.39,16.32,8.93,'wall')
    B.box(sign*20.15*xt,0,0,.58,16.56,.878,'wall2')
    B.box(0,sign*8.28*yt,6.49,40.6*xt,.18,2.46,'red2')
    B.box(0,sign*8.28*yt,6.56,40.6*xt,.25,.359,'teal')
    B.box(0,sign*8.28*yt,6.49,40.6*xt,.36,.081,'gold')
    B.box(0,sign*8.28*yt,7.32,40.6*xt,.27,1.433,'blue')
    for a,d in zip(xs[1:-2],xs[2:-1]):
        B.shift(R(pi if sign>0 else 0))
        beam(B,(d+a)/2,-8.28*yt,5.24,d-a,1.066,1.18,2)
        B.box((d+a)/2,-8.28*yt,6.26,d-a,.45,.314,'teal')
        B.reset()
        for j in range(6):
            B.box(a+(j+.5)*(d-a)/6,sign*(8.28*yt+.138),6.89,.078,.054,1.74,'red')
B.make('朱扉 · 九列鎏金钉与门枕石',tc,m=T(0,ty,tz))
plaque(tc,'太和門',(0,ty-9.532,tz+10.236),2.51,3.076)
tr=asset.group('04','太和门 · 石栏与铜狮')
B=Builder()
for s in (-1,1):
    parapet(B,(s*29.47,-13.33),(s*29.47,13.33),0,.95)
    for sy in (-1,1):
        for x1,x2 in [(5.28,13.61),(18.61,29.49)]:parapet(B,(s*x1,sy*13.30),(s*x2,sy*13.30),0,.968)
        for xx in (5.25,13.57,18.67):
            parapet(B,(s*xx,sy*13.44),(s*xx,sy*21.01),.02,.97,1.985,level=-3.393 if sy==1 else -3.472)
            B.box(s*xx,sy*21.18,-3.45,.489,.628,.578,'stone2')
B.make('太和门 · 汉白玉望柱与垂带',tr,m=T(0,ty,tz))
for s in [-1,1]:
    B=Builder();lion(B,s)
    B.make('东 · 铜狮戏绣球' if s==1 else '西 · 铜狮护幼',tr,m=T(9.76*s,-314.8,z0(-314.8,9.76)+.036)@R(-.058*s))
# Four bronze censers from the user's full hall, positioned along the flanking plinths.
for o in thd['T22'].all_objects:
    if re.match(r'^(铜香炉|香炉石座|鼎足|鼎耳)(\.00[12])?$',o.name):
        m=o.matrix_basis.copy()
        if not re.search(r'\.00[12]$',o.name) or o.name in ['鼎耳.001','鼎足.001','鼎足.002']:
            for x in (-25.8,-20.66,20.66,25.8):
                a=place(o,tr,T(x,-312.15,.355)@S(1.33)@T(5.9,115.07,-ZDECK)@m)
                a.name='太和门 · '+o.name
print('Guardians finished',flush=True)
# Chamfered threshold stones, seam strips and triple imperial paving below the main arch.
t=asset.group('05','午门 · 甬道与门枕')
B=Builder()
for k in range(31):
    y=-488.6+.855*(k+.5);z=z0(y)
    for a in range(4):
        x=(a-1.5)*1.27
        B.box(x,y,z-.052,1.262,.849,.087 if k not in (0,30)else .080,'stone3' if (k+a)%3 else 'stone2')
for sign in [-1,1]:
    x=sign*2.526;B.box(x,-486.74,.025,.37,1.032,.483,'stone')
    B.cyl(x,-486.4,.46,.218,.121,'bronze',20)
    B.box(sign*2.61,-475.5,.035,.156,25.25,.245,'stone2')
B.make('中央门道 · 净宽保留',t)
# Keep only referenced meshes; source project data is never overwritten.
bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for li in bpy.data.libraries:li.filepath='//'+Path(li.filepath).name
asset.save()
