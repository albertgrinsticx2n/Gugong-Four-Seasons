"""High-detail corrections for the internal palaces. Work in an isolated scene before joining the city library."""
import os,sys,gc,math,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from innerkit import *
from ornament import plaque,lion
from finish import mapped
WORK=ROOT/'inner'
WORK.mkdir(exist_ok=True)
SOURCEBLEND=WORK/'edits.blend'
CANDIDATE=WORK/libpath(6).name
PREVIOUS=WORK/'A_previous.blend'
groups=read('groups6')
sites=read('sites')
types={r[0]:r for r in read('built')}
edits={}
parts={};raw={};colls={}
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    s=bpy.context.scene;s.name='后三宫与宫苑 · 校准增补';s.unit_settings.system='METRIC';s.render.engine='CYCLES'
    s.render.fps=60;s.frame_end=6960
    MATS.clear()
    for i,keys in [(1,lambda k:4<=int(k[1:])<=18 or k[1:] in ('21','22')),(2,lambda k:k in ('T12','T20'))]:
        colls.update(load_groups(i,keys))
    ns=['南02 大小额枋及雀替','南02 平身科01','隔扇窗 01-02','六抹槅扇 02-01','香炉石座','铜香炉','鼎耳','鼎耳.001','鼎足','鼎足.001','鼎足.002']
    with bpy.data.libraries.load(str(libpath(2)),link=True)as (src,dst):
        assert set(ns)<=set(src.objects)
        dst.objects=ns[:]
    raw.update({o[0]:np.array(o[3])for o in read('obs2')})
    for o in list(dst.objects)+list(colls['T20'].all_objects):
        points=np.array([tuple(o.matrix_basis@Vector(x)) for x in o.bound_box])
        lo=points.min(axis=0);hi=points.max(axis=0)
        span=hi-lo;centre=(hi+lo)*.5
        centre[2]=lo[2]
        if np.min(span)<.0002:
            box=raw[o.name];span=box[3:]-box[:3];centre=(box[3:]+box[:3])*.5+np.array(OFF[2]);centre[2]=box[2]+OFF[2][2]
        parts[o.name]=(o,S(*list(1./np.maximum(.0001,span)))@T(-centre[0],-centre[1],-centre[2])@o.matrix_basis,span)
    bpy.context.view_layer.update()
def part(c,tag,source,m,x,y,z,w,d,h,angle=0):
    o,mat,span=parts[source]
    a=place(o,c,m@T(x,y,z)@R(angle)@S(w,d,h)@mat)
    a.name=tag+' · '+source
    return a
def base(n,w=None,d=None,style=None,double=None,bays=None):
    rec=types[n][:]
    for k,v in [(5,w),(6,d),(7,bays),(8,style),(9,double)]:
        if v is not None:rec[k]=v
    edits[n]=rec
    key='A'+sites[str(n)]['district'][:2]
    par=bpy.data.collections.get(groups[key][0])or newcol(groups[key][0],bpy.context.scene.collection)
    group=newcol('%03d  %s · 校订'%(n,rec[1]),par)
    group['标记']=n;group['来源说明']='原台基原位，建筑形制依据公开说明，适配同组原件。尺度与陈设位置为拟合。'
    return group,T(*rec[2:5]),rec
def tagged(c,rec):
    for o in c.objects:
        if o.name.startswith('%03d  '%rec[0]):
            o['控制面阔及进深']=rec[5:7];o['通面阔间数']=rec[7];o['屋顶']='重檐' if rec[9] else '单檐'
            o['形制']={'lu':'盝顶','peak':'攒尖','hip':'庑殿','xie':'歇山','gable':'硬山'}[rec[8]];o['性质']='据公开形制配合基址补建'
def abutment(B,x,y,z,r):
    for h,w,d,k in ((0,1.56,.112,'stone2'),(.112,1.45,.087,'stone'),(.199,1.32,.095,'stone2'),(.294,1.25,.38,'stone'),(.672,1.31,.067,'stone2'),(.739,1.465,.097,'stone'),(.836,1.52,.078,'stone2')):
        B.box(x,y,z+r*h,w*r,w*r,d*r,k)
    for a in (-1,1):
        for i in (-1,1):
            B.box(x+a*.533*r,y+i*.533*r,z+.294*r,.219*r,.219*r,.40*r,'stone3')
    return z+.914*r
def jiaotai():
    # The three bays in the inner four faces share the original 4-leaf door and the carved filigree of Zhonghedian.
    c,m,rec=base(54,16.5,16.5,'peak',False)
    scale=16.5/20.9;rise=1.043
    basis=m@S(scale,scale,rise)@T(0,28,-OFF[1][2])
    b=Builder();b.box(0,0,-.042,17.53,17.53,.067,'floor')
    for k in sorted(colls):
        if not k.startswith('Z'):continue
        tgt=newcol('交泰 · '+colls[k].name[6:],c)
        at=basis
        if 11<=int(k[1:])<=18:
            at=m@T(0,0,(rise-.886)*7.224)@S(scale,scale,.886)@T(0,28,-OFF[1][2])
        if k in ('Z21','Z22'):at=m@S(scale,scale,.949)@T(0,28,-OFF[1][2])
        for o in colls[k].all_objects:
            tag=o.name
            if k in ('Z05','Z06','Z07') and '次间'in tag:
                if tag.startswith('东'):
                    a=place(o,tgt,m@R(-pi/2)@m.inverted()@basis@o.matrix_basis);a.name='交泰 · 南槛窗 '+tag
                continue
            if k=='Z10' and tag.startswith('殿内'):continue
            if k in ('Z21','Z22'):
                if tag.startswith('铜炉')or '香具'in tag and '高几'not in tag:continue
            a=place(o,tgt,at@o.matrix_basis)
            a.name='交泰 · '+tag
            if k=='Z04' and tag.startswith(('檐柱','金柱')):
                x,y,z=((V(rawz[:3])+V(rawz[3:]))*.5 if (rawz:=ztable.get(tag)) else V((0,0,0)))
                b.lathe(x*scale,y*scale,[(.006,.403),(.062,.391),(.085,.373),(.128,.302),(.144,.28)],'stone',16)
    for a in (pi*.5,pi,-pi*.5):
        b.shift(R(a))
        for sx in (-1,1):
            x=sx*5.54*scale
            b.box(x,-7.91*scale,.021,4.76*scale,.322,5.91*rise,'wall')
            b.box(x,-7.91*scale-.08,.022,4.76*scale,.25,.71,'wall2')
            b.box(x,-7.91*scale-.159,.736,4.76*scale,.179,.096,'stone3')
        b.reset()
    for i in range(-6,7):
        for j in range(-6,7):
            if abs(i)<2 and abs(j)<2:continue
            x=i*.968;y=j*.968;z=5.959
            b.box(x,y,z,.974,.974,.16,'teal')
            b.box(x,y,z-.057,.907,.907,.069,'gold')
            b.box(x,y,z-.062,.864,.864,.056,'darkblue')
            b.cyl(x,y,z-.084,.324,.046,'teal',12)
            b.line([(x+.261*cos(f),y+.261*sin(f),z-.09) for f in np.linspace(0,2*pi,16)],.024,'gold',6)
    for x in (-5.5,5.5):
        b.cyl(x,-8.739,6.454,.019,1.29,'brass',7)
        b.sphere((x,-8.739,6.549),.053,'gold',9,5)
    from waterclock import instruments
    instruments(c,m)
    b.make('054  交泰殿 · 砖墙与天花',c,m=m)
    # Adapt a compatible dragon well, with a single central pearl.
    tgt=newcol('交泰 · 盘龙衔珠',c)
    for o in colls['T12'].all_objects:
        if '小珠'in o.name:continue
        ob=place(o,tgt,m@T(0,0,5.907)@S(.51,.51,.415)@T(0,91,-(OFF[2][2]+11.588))@o.matrix_basis)
        ob.name='交泰 · '+o.name
    plaque(c,'交泰殿',(0,257-8.79,rec[4]+5.91),1.74,2.30)
    plaque(c,'無為',(0,257+1.49,rec[4]+4.104),2.39,1.215,vert=False)
    tagged(c,rec)
def lattice(B,x,y,z,w,h):
    B.box(x,y,z,w,.184,h,'red2')
    B.box(x,y-.117,z+.115,w-.12,.104,h-.21,'pane')
    for xx in np.linspace(x-w/2+.08,x+w/2-.08,11):
        B.box(xx,y-.196,z,.038,.066,h,'red')
    for zz in np.linspace(z+.047,z+h-.047,6):
        B.box(x,y-.202,zz,w,.074,.044,'red')
def formal_facade(c,m,w,d,h):
    sp=w/9;de=2.15
    b=Builder()
    for j in(0,1):
        b.shift(R(j*pi))
        y=-d*.5+de
        for i in range(-4,5):
            cx=i*sp
            if abs(i)==4:
                b.box(cx,y,.018,sp,.386,h-.27,'wall')
                b.box(cx,y-.08,.022,sp,.335,.89,'wall2')
                continue
            door=abs(i)<=1
            count=6 if door else 5
            name='六抹槅扇 02-01'if door else'隔扇窗 01-02'
            bot=.189 if door else 1.483
            b.box(cx,y,.04,sp,.467,bot-.042,'red3'if door else'wall2')
            b.box(cx,y-.072,bot-.13,sp,.441,.13,'red')
            top=h-2.87
            for u in range(count):
                x=cx+(sp-.184)*((u+.5)/count-.5)
                # Use a closed side leaf from the source, with its carved lattice aligned to the outer plane.
                part(c,'乾清宫槅扇',name,m@R(j*pi),x,y,bot,(sp-.193)/count-.009,.229,top-bot)
                lattice(b,x,y,top+.18,(sp-.184)/count-.044,1.13)
            b.box(cx,y,top,sp,.258,.172,'red')
            b.box(cx,y,top+1.29,sp,.27,h-1.31-top,'red3')
            for s in (-1,1):b.box(cx+s*(sp*.5-.065),y,.036,.139,.359,h-.38,'red')
        b.reset()
    b.make('乾清宫 · 月台面阔与横披',c,m=m)
def frontwork(c,tag,m,w,d,h,n,side=False):
    u=min(h/6.,1.43);sp=w/n
    for a in ([0,pi] if not side else[0,pi,pi/2,-pi/2]):
        span,dep,nb=(w,d,n)if a in (0,pi)else (d,w,3 if d<16 else 5)
        sp=span/nb
        for i in range(nb):
            x=(i+.5-nb/2)*sp
            part(c,tag,'南02 大小额枋及雀替',m@R(a),x,-dep/2-.134*u,h-2.004*u,sp,.294*u,1.156*u)
            for t in (-.168,.168):
                part(c,tag,'南02 平身科01',m@R(a),x+sp*t,-dep/2-.24*u,h-.958*u,.623*u,1.18*u,.718*u)
def upperwork(c,tag,m,w,d,h,n,high=False):
    u=min(h/6.,1.43);dem=d*.112 if high else min(2.95,d*.162)
    ht=h*.88+min(h*.74,6.05) if high else h+max(2.74,min(h*.544,5.4))
    width=w-2*dem;depth=d-2*dem
    for j in (0,1):
        for i in range(n-2):
            x=width*((i+.5)/(n-2)-.5)
            part(c,tag+' · 上层额枋','南02 大小额枋及雀替',m@R(j*pi),x,-depth*.5-.191*u,ht-1.966*u,width/(n-2),.245*u,1.127*u)
            part(c,tag+' · 上层昂','南02 平身科01',m@R(j*pi),x,-depth*.5-.234*u,ht-.967*u,.633*u,1.015*u,.715*u)
def ridges(c,m,w,d,h,qianqing=True):
    # Both tiers share rounded gilt beasts at the eave corners in the order used on the existing Taihedian.
    u=h/6;ext=1.12*u
    low=min(d*.162,2.95);z2=h+min(h*.544,5.4)
    W=w*.5+ext;D=d*.5+ext
    for upper in (False,True):
        if upper:W-=low*.91;D-=low*.91
        z=z2 if upper else h
        rise=min(D*.656,8.56) if upper else min(D*.58,(z2-h)*1.22)
        if upper:
            for sign in (-1,1):
                x=sign*(W-D*.88-.19)
                for name in ('正吻 · 高3.40米','正吻 · 鳞甲须齿与剑把'):
                    n=name+('.001' if sign>0 else '')
                    dims=parts[n][2]*.647
                    part(c,'内廷正吻',n,m,x,0,z+rise+.071,*dims)
        for i,(sx,sy)in enumerate([(-1,-1),(-1,1),(1,-1),(1,1)]):
            arr=['骑凤仙人','龙','凤','狮','天马','海马','狻猊','押鱼','獬豸','斗牛','垂兽']
            for j,name in enumerate(arr):
                if not qianqing and j in (8,9):continue
                n=name+('.%03d'%i if i else '')
                g=parts[n][2]*.652
                t=(.117+j*.316+(.102 if j==10 else .0))/D
                x=(W-D*.88*t)*sx;y=D*(1-t)*sy
                r=rise*((.48*t+.52*t*t) if upper else (.67*t+.33*t*t))
                up=min(.95,D*.105)*((abs(x/W)**5)*(1.-t)**4+.10*abs(x/W)**4)*(1-t*.75)
                part(c,'檐角脊饰',n,m,x,y,z+r+up+.205,*g)

def guihe(b,x,y,h,s):
    # Shell plaques, scales, feet, sinuous crane neck and feather groups are distinct solids.
    b.shift(T(x,y,h)@R(-s*.525))
    b.sphere((0,0,.285),(.47,.639,.285),'bronze2',24,10)
    b.sphere((0,-.014,.327),(.408,.556,.317),'bronze',24,10)
    for i in range(-2,3):
        for j in range(-2,3):
            a=.142*i;q=.175*(j+.42*(i%2))
            if (a/.395)**2+(q/.54)**2>.648:continue
            ring=[]
            for t in np.arange(7)*pi/3:
                v=a+.093*cos(t);w=q+.103*sin(t)
                ring.append((v,w,.331+.317*sqrt(max(.01,1-(v/.408)**2-((w+.014)/.556)**2))))
            b.line(ring,.011,'gold',5)
    for sx in (-1,1):
        for sy in (-1,1):
            b.tube((sx*.25,sy*.28,.215),(sx*.406,sy*.42,.089),.117,'bronze2',10,.077)
            for k in (-.061,0,.061):b.sphere((sx*.438+k,sy*.464,.046),(.031,.091,.039),'gold',8,5)
    b.line([(0,-.482,.252),(0,-.619,.299),(0,-.699,.336),(0,-.752,.465)],.082,'bronze2',12)
    b.sphere((0,-.794,.501),(.108,.175,.093),'bronze',12,8)
    for sx in (-1,1):b.sphere((.078*sx,-.864,.53),.022,'gold',8,5)
    b.reset()
    b.shift(T(x-2.39*s,y,h)@R(-s*.53))
    for a in (-1,1):
        b.line([(.102*a,.022,.016),(.097*a,.142,.396),(.086*a,.059,.912)],.025,'bronze',8)
        b.sphere((.097*a,.142,.396),.041,'brass',8,6)
        for i in (-1,0,1):b.tube((.102*a,.022,.026),(.102*a+.099*i,-.199,.016),.015,'gold',7,.009)
    b.sphere((0,.123,.977),(.216,.354,.237),'bronze2',22,10)
    b.line([(0,-.097,.992),(0,-.228,1.176),(0,-.086,1.47),(0,-.14,1.652),(0,-.221,1.706)],.045,'bronze2',9,[.114,.067,.048,.055,.057])
    b.sphere((0,-.238,1.723),(.078,.124,.082),'bronze',15,9)
    b.sphere((0,-.239,1.783),(.049,.072,.03),'gold',12,7)
    b.tube((0,-.314,1.718),(0,-.63,1.643),.036,'brass',8,.004)
    for sx in(-1,1):
        b.sphere((sx*.069,-.264,1.745),.013,'gold',7,4)
        for j in range(8):
            b.tube((sx*.144,-.041+j*.013,1.118-j*.022),(sx*(.112+j*.011),.641-j*.031,.984-j*.025),.061,'bronze'if j%3 else'bronze2',8,.008)
    b.reset()
def court(c,m):
    b=Builder()
    for s in (-1,1):
        for x in(6.49,9.13):
            part(c,'乾清宫 · 鎏金香炉','香炉石座',m,s*x,-16.56,.008,1.19,1.19,.376)
            a=part(c,'乾清宫 · 鎏金香炉','铜香炉',m,s*x,-16.56,.383,1.07,1.07,1.431)
            tr=a.matrix_world@parts['铜香炉'][0].matrix_basis.inverted_safe()
            for n in ['鼎耳','鼎耳.001','鼎足','鼎足.001','鼎足.002']:
                origin=parts[n][0];child=place(origin,c,tr@origin.matrix_basis)
                child.name='乾清宫 · '+n[:2]
                for slot in child.material_slots:
                    slot.link='OBJECT';slot.material=material('gold')
            for idx,slot in enumerate(a.material_slots):
                slot.link='OBJECT';slot.material=material('bronze'if idx%2 else 'gold')
        z=abutment(b,s*16.28,-15.985,.015,.931)
        abutment(b,s*13.89,-15.985,.015,.931)
        guihe(b,s*16.28,-15.985,z,s)
        x=s*22.95;y=-16.07
        z=abutment(b,x,y,.027,1.27)
        b.cyl(x,y,z,.263,.689,'stone',14)
        if s==1:
            b.shift(T(x,y,z+.849)@Matrix.Rotation(radians(-39.93),4,'X'))
            b.cyl(0,0,-.058,.698,.116,'stone2',52)
            b.cyl(0,0,-.069,.686,.139,'stone',52)
            b.cyl(0,0,-.652,.023,1.357,'bronze3',12)
            for i in range(96):
                a=i*pi/48;rho=.491 if i%4==0 else .58
                b.tube((.65*cos(a),.65*sin(a),.071),(rho*cos(a),rho*sin(a),.071),.0056,'bronze3',4)
            b.reset()
        else:
            b.cyl(x,y,z+.606,.812,.1,'stone2',36)
            for dx,dy,r,h in [(0,0,.317,.49),(-.476,0,.155,.27),(.485,0,.125,.31)]:
                b.lathe(x+dx,y+dy,[(z+.713,r*.83),(z+.742,r),(z+.696+h,r),(z+.70+h,r*1.04),(z+.727+h,r*1.04),(z+.725+h,r*.931),(z+.719,r*.924)],'bronze2',24)
                b.cyl(x+dx,y+dy,z+.736,r*1.037,.041,'gold',24)
    b.make('月台 · 铜龟铜鹤日晷嘉量',c,m=m)

def screen(b):
    b.box(0,0,0,9.727,1.22,.198,'stone3')
    for z,dep,h,key in [(.198,1.087,.228,'stone'),(.426,.99,.277,'stone2'),(.703,.87,.524,'stone3'),(1.227,1.12,.21,'stone'),(1.437,1.04,.183,'peacock'),(1.62,.894,4.379,'wall'),(5.999,.967,.138,'tileC'),(6.137,1.083,.164,'greenTile'),(6.301,1.253,.19,'tileA')]:
        b.box(0,0,z,9.7,dep,h,key)
    for a in (0,pi):
        b.shift(R(a))
        for i in range(4):
            pitch=.097
            w=9.65-2*i*pitch;h=4.365-2*i*pitch
            m=['tile','tileA','peacock','tileC'][i]
            for side in (-1,1):
                b.box(side*(w-.087)/2,-.506,3.814-h/2,.103,.146,h,m)
                b.box(0,-.505,3.814+side*(h-.081)/2-.055,w,.147,.107,m)
        for x,z,r in [(0,3.843,1.31)]+[(s*3.76,3.832+a0*1.126,.528)for s in(-1,1)for a0 in(-1,1)]:
            for j in range(3):
                b.line([(x+r*(1-.07*j)*cos(t),-.51-.017*j,z+r*(1-.07*j)*sin(t))for t in np.linspace(0,pi*2,37)],r*.046,['tile','peacock','tileA'][j],6)
            # Raised floral medallions, with folded petals and alternating glazes.
            for j in range(12):
                t=j*pi/6
                def petal(u,v):
                    d=.145+.681*u-.051*abs(v)*sin(pi*u)
                    a=t+sin(pi*u)*v*.181+.046*sin(2*pi*u)
                    return (x+r*d*cos(a),-.559-r*(.088+.057*cos(v*1.58))*sin(pi*u),z+r*d*sin(a))
                b.grid([[petal(u,v)for v in np.linspace(-1.,1.,5)] for u in np.linspace(0.,1.,10)],'tileA'if j%2 else'peacock',True)
                for s in (-1,1):b.line([petal(u,s)for u in np.linspace(0.,1.,10)],r*.023,'tileC',6)
                b.line([petal(u,0)for u in np.linspace(0.,1.,10)],r*.014,'tileC',5)
                b.sphere((x+.276*r*cos(t),-.628,z+.276*r*sin(t)),(.066*r,.055*r,.066*r),'tileC',10,6)
            b.sphere((x,-.597,z),(.237*r,.116*r,.237*r),'tileC',12,6)
        for i in range(16):
            x=(i-7.5)*.595
            bracket(b,x,-.394,6.386,.621,2)
        b.reset()
    roof(b,5.084,1.,6.972,.56,'hip',lift=.16,q=2)
    b.box(0,0,6.664,9.79,1.482,.175,'teal')
def qcmenu():
    c,m,rec=base(32)
    w,d=rec[5:7];h=8.328
    b=Builder();hall(b,w,d,h,5,'xie',2,False,True,site=32)
    for i in (-2,-1,1,2):
        b.cyl(w*i/5,-d*.5-.485,6.424,.024,1.886,'brass',7)
        b.sphere((w*i/5,-d*.5-.485,6.499),.062,'gold',8,5)
    b.make('032  乾清门 · 三门与方格梢间',c,m=m)
    frontwork(c,'乾清门',m,w,d,h,5,True)
    plaque(c,'乾清門',(0,122-d/2-.622,rec[4]+h-1.97),1.773,2.39)
    for s in (-1,1):
        b=Builder();screen(b)
        x=s*19.252;y=113.572
        b.make('乾清门 · 八字琉璃影壁',c,m=T(x,y,z0(y,x))@R(-s*.553))
        b=Builder();lion(b,s)
        o=b.make('乾清门 · 鎏金铜狮',c,m=T(s*8.759,110.096,z0(110.096,8.759)+.023)@S(.615))
        for slot in o.material_slots:
            if slot.material.get('工种')in ('bronze','brass'):slot.material=material('gold')
    tagged(c,rec)
def high_palaces():
    for i in (53,55):
        c,m,rec=base(i)
        w,d,n=rec[5:8];h=8.54 if i==53 else 7.9
        b=Builder()
        hall(b,w,d,h,n,'hip',2,True,site=i)
        b.make('%03d  '%i+rec[1],c,m=m)
        if i==53:
            formal_facade(c,m,w,d,h);court(c,m)
        ridges(c,m,w,d,h,i==53)
        frontwork(c,rec[1]+'下檐',m,w,d,h,9,True)
        upperwork(c,rec[1],m,w,d,h,n)
        plaque(c,'乾清宮'if i==53 else'坤寧宮',(rec[2],rec[3]-d/2+2.95-.62,rec[4]+1.544*h-2.07),2.38,2.913)
        tagged(c,rec)
def others():
    c,m,rec=base(60,style='lu')
    b=Builder();w,d=rec[5:7];h=6.8
    hall(b,w,d,h,5,'lu',2,True,site=60)
    for s in (-1,1):
        parapet(b,(s*11.97,-8.47),(s*11.97,8.37),0,.833,1.52)
        for y in(-8.47,8.37):
            parapet(b,(s*11.97,y),(s*6.46,y),0,.833,1.493)
    b.make('060  钦安殿 · 重檐盝顶与白石栏',c,m=m)
    frontwork(c,'钦安殿',m,w,d,h,5,True)
    upperwork(c,rec[1],m,w,d,h,5)
    plaque(c,'欽安殿',(0,rec[3]-.5*d+1.733,rec[4]+h+1.77),1.88,2.379)
    tagged(c,rec)
    c,m,rec=base(177,w=36.,d=12.)
    b=Builder()
    hall(b,36.,12.,5.45,3,'xie',2,site=177)
    for x in (-12,0,12):
        for s in(-1,1):b.box(x+2*s,-6.,.04,.332,.328,5.154,'red')
    for x in (-12.,0.):gaigong(b,x,-7.36,4.032,11.84,5.395)
    b.make('177  养心殿 · 前殿方柱与卷棚抱厦',c,m=m)
    # Raised landing below the two forward bays. The original plinth is retained.
    b=Builder()
    b.box(-6,-8.153,-1.44,24.04,3.336,1.44,'plinth')
    b.box(-6,-8.153,-.178,24.136,3.407,.173,'stone')
    for x in(-12.,0.):
        for j in range(8):
            b.box(x,-9.795-(j+.5)*.33,-1.526,4.42,.342,1.518-j*.166,'stone3')
            b.box(x,-9.803-(j+.5)*.33,-.047-j*.166,4.425,.344,.039,'stone2')
        for s in(-1,1):
            b.tube((x+2.313*s,-9.716,.113),(x+2.313*s,-12.457,-1.244),.158,'stone',4)
    b.make('养心殿 · 抱厦踏跺',c,m=m)
    plaque(c,'養心殿',(rec[2],rec[3]-9.71,rec[4]+3.276),2.89,1.177,vert=False)
    tagged(c,rec)
    c,m,rec=base(347,style='gable')
    b=Builder()
    hall(b,31.4,13.2,6.85,6,'gable',2,True,False,False,False,True,'ink',site=347)
    for s in(-1,1):
        b.box(s*16.11,0.,.014,.631,13.412,10.386,'wall2')
        for n in range(5):b.box(s*16.42,0.,n*.169,.141,13.439,.127,'plinth')
    b.make('347  文渊阁 · 黑瓦绿剪边',c,m=m)
    frontwork(c,'文渊阁',m,31.4,13.2,6.85*.88,6)
    upperwork(c,'文渊阁',m,31.4,13.2,6.85,6,True)
    plaque(c,'文淵閣',(rec[2],rec[3]-5.742,rec[4]+9.04),2.16,2.524)
    tagged(c,rec)
def stage():
    global ztable
    setup()
    ztable={o[0]:o[3]for o in read('obs1')}
    for f in (jiaotai,high_palaces,qcmenu,others):
        print('更新',f.__name__,flush=True)
        f()
        print('当前物件',len(bpy.context.scene.objects),flush=True)
    cache={}
    for mat in bpy.data.materials:
        if not mat.library:mapped(mat,cache)
    for id in bpy.data.fonts:
        if not id.library and id.users==0 and id.filepath:bpy.data.fonts.remove(id)
    bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
    bpy.context.view_layer.update()
    print('修改号',list(edits),sum(len(m.polygons) for m in bpy.data.meshes),flush=True)
    for lib in bpy.data.libraries:
        assert Path(lib.filepath).is_file(),lib.filepath
    store('inner/edits',edits)
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCEBLEND),relative_remap=True,compress=True,check_existing=False)
if __name__=='__main__':stage()
