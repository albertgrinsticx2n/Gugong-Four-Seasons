"""Supplement the two white-stone ceremonial fixtures at Taihemen, in metres."""
from architecture import *
def layer(b,z0,z1,w0,d0,w1,d1,k='stone'):
    pts=[(sx*w/2,sy*d/2,z)for z,w,d in ((z0,w0,d0),(z1,w1,d1))for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    b.rings(pts,4,k,False)
def clouds(b,x,y,z,L):
    for s in [-1,1]:
        path=[]
        for j in range(31):
            a=(j/30*1.89-.17)*pi
            r=L*(1.15-j*.029)
            path.append((x+s*(L*1.197+cos(a)*r),y,z+sin(a)*r))
        b.line(path,.17*L,'stone',6)
    b.sphere((x,y,z-.27*L),(L*.46,.25*L,L*.53),'stone',12,6)
def canopy(b,base):
    # Individual rolls and end caps on a single-eaved hip miniature, including four hip chains.
    W,D=.853,.531
    def pt(x,y,f):
        lift=.072*(abs(x)/W)**4*(abs(y)/D)**4
        return (x,y,base+.389*(.58*f+.42*f*f)+lift)
    for s in (-1,1):
        for side in [True,False]:
            def surf(a,t):
                return pt(s*(W-D*t),a*(1-t)*D,t)if side else pt(a*(W-t*D),s*D*(1-t),t)
            arr=[[surf(i/16-1,j/8)for i in range(33)]for j in range(9)]
            b.grid(arr,'stone3',True,reverse=(s<0 if side else s>0))
            rim=arr[0]
            b.line(rim,.036,'stone',8)
            b.line([(x,y,z-.043)for x,y,z in rim],.031,'stone2',6)
            L=D if side else W
            n=int(2*L/.067)
            for i in range(n):
                u=L*((i+.5)/n*2-1)
                rise=(D-abs(u))/D if side else min(1.,(W-abs(u))/D)
                seq=[]
                for j in range(7):
                    t=j*rise/6
                    x,y,z=pt(s*(W-t*D),u,t)if side else pt(u,s*D*(1-t),t)
                    seq.append((x,y,z+.017))
                b.line(seq,.0204,'stone',6)
                xx,yy,zz=seq[0]
                b.sphere((xx+(s*.021 if side else 0),yy+(0 if side else s*.021),zz),.025,'stone',8,6)
        for sy in (-1,1):
            pts=[pt(s*(W-t*D),sy*D*(1-t),t)for t in np.linspace(0.,1.,12)]
            b.line([(x,y,z+.062)for x,y,z in pts],.041,'stone',8)
            for j,t in enumerate((.13,.29,.45,.64)):
                x,y,z=pt(s*(W-t*D),sy*D*(1-t),t);r=.025 if j!=3 else .038
                b.sphere((x,y,z+.106),(r,r,r*1.39),'stone',8,6)
                b.sphere((x+s*r*.67,y+sy*r*.67,z+.106+r*1.27),r*.82,'stone',8,6)
        b.line([(s*(W-D+.019),0,base+.39),(s*.374,0,base+.477),(s*.403,0,base+.571),(s*.356,0,base+.607)],.043,'stone',8)
    b.box(0,0,base-.081,1.592,.958,.079,'stone2')
    b.box(0,0,base+.38,.744,.121,.115,'stone')
    b.tube((-.395,0,base+.479),(.395,0,base+.479),.037,'stone',8)
def east(b):
    b.box(0,0,-.033,1.849,1.615,.29,'stone3')
    b.box(0,0,.246,1.725,1.512,.319,'stone2')
    b.box(0,0,.548,1.805,1.614,.066,'stone')
    b.box(0,-1.08,-.012,1.233,.56,.218,'stone2')
    b.box(0,-.94,.196,1.233,.303,.211,'stone')
    levels=[(.59,1.51,1.32),(.694,1.51,1.32),(.757,1.332,1.12),(.861,1.415,1.217),(.923,1.421,1.217),(.992,1.344,1.14),(1.076,1.189,.983),(1.114,1.237,1.04),(1.19,1.197,1.),(1.219,1.13,.93),(1.487,1.13,.93),(1.53,1.231,1.062),(1.563,1.188,1.019),(1.689,1.34,1.14),(1.725,1.378,1.182),(1.813,1.378,1.182),(1.86,1.32,1.105),(1.90,1.475,1.244),(1.987,1.475,1.244)]
    for i,((z,w,d),(zz,ww,dd))in enumerate(zip(levels,levels[1:])):
        layer(b,z,zz,w,d,ww,dd,'stone2'if i in (1,5,10,13)else'stone')
    for face in range(4):
        b.shift(R(face*pi/2))
        for s in [-1,1]:clouds(b,.391*s,-(.57 if face%2==0 else .675),.796,.058)
        b.reset()
    b.box(0,0,1.988,1.23,.934,.037,'stone2')
    for sg in [-1,1]:
        b.box(sg*.337,0,2.024,.354,.587,.578,'stone2')
        b.box(sg*.532,0,2.063,.04,.577,.545,'stone')
        for dy in (-.139,.139):
            b.box(sg*.553,dy,2.09,.032,.238,.441,'stone3')
            b.box(sg*.573,dy,2.13,.02,.188,.354,'stone')
        for sy in [-1,1]:
            b.cyl(sg*.556,sy*.329,2.013,.072,.575,'stone',8)
            b.box(sg*.324,sy*.30,2.042,.301,.039,.491,'stone')
            for h in (2.05,2.479):
                b.box(sg*.31,sy*.34,h,.352,.047,.039,'stone3')
        for h in (2.024,2.556):b.box(0,sg*.056,h,.334,.051,.027,'stone')
    b.box(0,0,2.553,1.223,.732,.069,'stone2')
    b.box(0,0,2.611,1.28,.789,.038,'stone')
    for rot in range(4):
        b.shift(R(rot*pi/2))
        span,dep,count=(1.112,.658,3)if rot%2==0 else(.658,1.112,2)
        for x in np.linspace(-span/2,span/2,count+1):
            y=-dep/2
            b.box(x,y,2.647,.115,.139,.033,'stone2')
            b.box(x,y,2.677,.256,.096,.043,'stone')
            for q in (-.098,0,.098):b.box(x+q,y,2.718,.051,.117,.057,'stone')
            b.box(x,y-.045,2.697,.065,.247,.044,'stone')
        b.box(0,-dep/2,2.771,span+.165,.107,.05,'stone2')
        for x in np.linspace(-span/2,span/2,count*6):
            b.tube((x,-dep/2,2.811),(x,-dep/2-.138,2.822),.021,'stone',6)
        b.reset()
    canopy(b,2.864)
def west(b):
    b.box(0,0,-.037,1.105,.977,.155,'stone2')
    layer(b,.118,.212,1.096,.953,.965,.819)
    b.box(0,0,.211,.928,.804,.574,'stone')
    b.box(0,0,.785,.964,.876,.075,'stone3')
    b.box(0,0,.869,1.05,.926,.074,'stone')
    layer(b,.943,1.055,1.045,.924,.688,.557,'stone')
    for face in range(4):
        b.shift(R(face*pi/2))
        for sg in [-1,1]:clouds(b,sg*.253,-(.436 if face%2==0 else .502),.171,.049)
        b.reset()
    # Coiled handle, with a transverse bore.
    for j in range(2):
        pts=[]
        for q in np.linspace(0,1,30):
            a=pi*(q+.02+j)
            pts.append((.228*cos(a),.131*sin(a),1.092+.025*sin(2*a)))
        b.line(pts,.048,'stone',10)
    b.line([(0,.095*cos(a),1.172+.058*sin(a))for a in np.linspace(0,2*pi,30)],.035,'stone',10)
    b.sphere((-.058,-.116,1.178),(.089,.062,.076),'stone',12,7)
    b.tube((-.11,-.11,1.206),(-.129,-.087,1.272),.017,'stone',6,.008)
    b.tube((-.01,-.12,1.206),(.016,-.094,1.272),.017,'stone',6,.008)
def pair(c):
    for s,n,func in [(1,'石亭 · 单檐庑殿与八角石柱',east),(-1,'石匮 · 盝顶盘龙钮',west)]:
        b=Builder();func(b)
        x,y=6.92*s,-311.978
        o=b.make('太和门 · '+n,c,m=T(x,y,z0(y,x)+.037),bevel=.004)
        o['形制说明']='据台阶与铜狮关系及公开研究作米制拟配，装饰与位置为推定。'
        print(n,'m',max(p[2]for p in b.p),flush=True)
