import sys,os,re,random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from architecture import *
asset=Asset(8)
rnd=random.Random(916225);U=rnd.uniform;pick=rnd.choice
def media():
    c=asset.group('01','城外地景 · 遮盖基址裁切面')
    B=Builder()
    B.box(0,0,-32,12300,12300,19.6,'grass')
    for x,y,z,dx,dy in [(0,-1943,-.23,5400,2710),(0,1932,1.78,5400,2734),(-1580.5,-11.5,.36,2239,1153),(1580.5,-11.5,.36,2239,1153)]:
        B.box(x,y,z-16,dx,dy,16,'grass')
    B.box(0,-679.001,-.97,188,182,.777,'court')
    B.box(0,-637,-.45,23,98,.286,'stone3')
    B.box(0,579,-.4,24,28,2.35,'court')
    B.make('地表 · 远郊与南北御道',c)
    # Two sides of the approach are lower than the gate wings and leave the forecourt clear.
    c=asset.group('06','午门以南 · 端门前导空间')
    for sign in [-1,1]:
        B=Builder()
        for j in range(5):
            B.box(0,0,-.14,31.96,8.5,.58,'stone3')
            hall(B,31.35,7.27,4.68,9,'gable',1)
            ob=B.make('朝房 · 近景边界',c,m=T(91*sign,-612-31.95*j,0)@R(-pi*.5*sign))
            B=Builder()
    B=Builder()
    B.box(0,0,-.36,72,22,10.5,'wall');B.box(0,0,10.14,72.6,22.5,.64,'stone')
    B.make('端门 · 远景城台轮廓',c,m=T(0,-782,0))
    B=Builder();hall(B,55,21.5,8.3,9,'hip',1,True)
    B.make('端门 · 远景轮廓',c,m=T(0,-782,10.82))
    c=asset.group('02','燕山与西山 · 层叠轮廓')
    for layer in range(4):
        B=Builder();rows=[];rn=1440
        radius=[2540,3640,4590,5870][layer]
        hscale=[.215,.373,.474,.579][layer]
        for j in range(7):
            row=[]
            for i in range(rn+1):
                a=2*pi*i/rn;uf=a+layer*1.957
                r=radius+(j-5)*146+56*cos(9*uf)+32*sin(36*uf)
                h=(.58+ .139*sin(7*uf)+.177*sin(15*uf+.7*sin(11*a))+.094*sin(36*uf)+.038*cos(80*uf+1.18)+.02*cos(119*uf)+.017*sin(257*uf)+.006*cos(413*uf))
                strength=(.23+.49*(sin(a)*.5+.5)**1.55+.62*((-cos(a)+1)*.5)**3)
                z=hscale*radius*strength*(.037+.096*h)*min(1,j*.18)*(1+.066*sin(31*uf+1.8*j))
                if not j or j==6:z=-8.7
                row.append((r*cos(a),r*sin(a),z))
            rows.append(row)
        B.grid(rows,'mount' if layer<2 else 'mist',True,reverse=True)
        o=B.make('西北天际 · %d'%(layer+1),c);o.visible_shadow=False
def roofline():
    c=asset.group('03','皇城远景 · 青瓦街巷')
    proto=[]
    for k in range(13):
        B=Builder()
        for p in range(7):
            x,y=U(-48,48),-32+10.66*p
            w=U(15,27);d=U(5.9,8.24);h=U(3.11,6.24)
            for i in (-1,0,1):
                x0=x*.17+33*i
                B.box(x0,y,-.23,w,d,h+.31,'wall2' if rnd.random()<.73 else 'plinth')
                col=pick(['roofGrey','roofPale','roofGrey','roofPale','dark'])
                for a in [-1,1]:
                    t=h+d*.28
                    B.poly([(x0-r*(w+.8)*.5,y+a*e*(d+.9)*.5,z) for r,e,z in [(-a,1,h),(a,1,h),(a,0,t),(-a,0,t)]],col)
                B.box(x0,y,h+d*.28,w+.79,.39,.25,'roofGrey')
                for a in [-1,1]:
                    B.poly([(x0+a*w*.5,y+d*.5,h),(x0+a*w*.5,y-d*.5,h),(x0+a*w*.5,y,t)],col)
                if rnd.random()<.43:B.box(x0,y-d*.5-.01,h*.38,w*.62,.15,h*.439,'room')
        proto.append(B.make('胡同 · 远景组 %02d'%k))
    for m in range(-19,20):
        for n in range(-24,25):
            x=m*105;y=n*80
            if x*x+y*y>2150**2 or abs(x)<509 and -628<y<605 or abs(x)<235 and -890<y<-540 or abs(x)<370 and 565<y<1140:continue
            if rnd.random()<.23:continue
            place(pick(proto),c,T(x+U(-4.9,4.9),y+U(-3,3),1.62 if y>565 else -.26 if y<-588 else .35)@S(1,1,U(.79,1.18)))
def trees():
    def clump(B,x,y,z,r,k):
        n=8
        pts=[]
        for frac,sz in [(-.69,.25),(-.4,.8),(0.,1.),(.498,.76),(.88,.16)]:
            for a,b in circle(n):
                rr=r*sz*U(.81,1.14)
                pts.append((x+a*rr,y+b*rr,z+r*(frac+U(-.114,.11))))
        B.rings(pts,n,k,True)
    def irregular(pine):
        B=Builder()
        B.cyl(0,0,-.44,.187,6.2,'root',6,.07)
        for i in range(rnd.randint(9,15) if not pine else rnd.randint(14,18)):
            f=rnd.random();a=U(-pi,pi)
            r=U(.13,2.44)*(1.-.67*f if pine else 1.-f*.42)
            x,y,z=cos(a)*r,sin(a)*r,4+f*5.
            k=pick(['pine','pine2','pine2'] if pine else ['oak','leaf','oak','pine2'])
            clump(B,x,y,z,U(1.19,2.41)*(1-.56*f if pine else .94),k)
            if i%3==0:B.tube((0,0,z-2.44),(x,y,z),.08,'root',4,.016)
        return B.make('园林 · 柏荫' if pine else '园林 · 阔叶')
    pine=[irregular(True) for i in range(7)]
    trees=[irregular(False) for i in range(6)]
    def grow(c,x,y,z,s,p=.6):
        place(pick(pine if rnd.random()<p else trees),c,T(x,y,z)@R(U(0,6.28))@S(s*U(.82,1.12),s*U(.87,1.08),s))
    c=asset.group('04','景山 · 万春亭与两翼亭阁')
    def hill(x,y):
        f=(x/270)**2+((y-866)/172)**2
        return 1.68+45.7*max(0,1.-f)**1.84+min(1,f*12)*max(.0,1-f)*(2.27*sin(x*.089)+1.76*sin(y*.098)+1.44*cos(.147*x+.017*y))
    B=Builder()
    B.grid([[(x,y,hill(x,y)) for x in range(-280,281,4)]for y in range(682,1051,4)],'grass',True)
    B.make('山体 · 中峰相对高程45.7米',c)
    for i in (-2,-1,0,1,2):
        B=Builder()
        if i==0:
            B.box(0,0,-1.54,17.5,17.5,2.64,'stone')
            for j in range(4):
                B.shift(R(pi*j*.5))
                for x in [-6.65,-3.3,0,3.3,6.65]:B.cyl(x,-6.65,1.07,.23,5.3,'red',9)
                for x in [-4.5,-1.5,1.5,4.5]:B.cyl(x,-4.5,1.08,.28,11.27,'red',9)
                B.box(0,-6.66,5.27,13.76,.41,.85,'teal')
                B.box(0,-4.51,8.9,9.5,.45,.75,'blue')
            B.reset();B.box(0,0,1,7.3,7.3,11.87,'red2')
            for w,z,h in [(8.92,6.19,3.07),(7.89,9.35,2.86),(6.61,12.31,4.13)]:
                roof(B,w,w,z,h,'peak',q=1)
                for j in range(4):
                    B.shift(R(pi*j*.5))
                    B.line([(w*t/10,-w,z+.94*abs(t/10)**5)for t in range(-10,11)],.115,'greenTile',6)
                    B.reset()
            B.lathe(0,0,[(16.27,.33),(16.6,.39),(16.93,.17),(17.4,.02)],'gold',12)
        else:
            B.box(0,0,-2.3,12,12,2.89,'stone3');hall(B,9.1,9.1,5.63,3,'peak',1,True,False,True,False,False,True)
        x=i*85;y=866-abs(i)*9
        B.make('万春亭 · 远景' if not i else '景山 · 翼亭',c,m=T(x,y,hill(x,y)))
    for i in range(2380):
        x=U(-323,323);y=U(590,1050)
        if all((x-j*85)**2+(y-866+abs(j)*9)**2>14**2 for j in range(-2,3)):grow(c,x,y,hill(x,y)-.36,U(.46,1.2),.871)
    c=asset.group('05','京城 · 远景林带')
    for i in range(7200):
        x=U(-1490,1490);y=U(-1410,1460)
        if abs(x)<465 and -593<y<566 or abs(x)<110 and y<-575 or abs(x)<320 and y>570:continue
        z=1.63 if y>565 else -.27 if y<-588 else .29
        grow(c,x,y,z,U(.62,1.92))
    # distant vegetation in the same planimetric positions as the source trees
    # Secondary and tertiary branch silhouettes for intermediate viewing distances.
    oldstate=rnd.getstate()
    def grove(pine):
        B=Builder()
        B.cyl(0,0,-.46,.202,7.45,'root',8,.036)
        color=['pine','pine','pine2'] if pine else ['oak','oak','leaf','leaf']
        n=21 if pine else 17
        for i in range(n):
            f=(i+rnd.random())/n
            a=2.4*i+U(-.43,.43)
            r=U(1.1,2.4)*(1.-.73*f if pine else 1.-f**4*.77)
            x,y,z=cos(a)*r,sin(a)*r,3.6+f*5.9
            B.tube((0,0,z-.72-r*.58),(x,y,z),.105,'root',5,.027)
            q=U(.88,1.57)*(1.-.49*f if pine else 1.)
            k=pick(color)
            clump(B,x,y,z,q*.636,k)
            for j in range(10 if pine else 13):
                t=U(-pi,pi)
                d=q*U(.52,1.05)
                cx=x+cos(t)*d;cy=y+sin(t)*d
                cz=z+q*U(-.4,.63)
                c=pick(color)
                if j%4==0:B.tube((x,y,z-.31),(cx,cy,cz),.036,'root',4,.014)
                sc=q*U(.25,.59);hs=sc*(1.3 if pine else .87)
                pts=[]
                for frac,sz in ((-.73,.54),(-.12,1.),(.49,.69),(.96,.16)):
                    for xx,yy in circle(5):
                        rr=sc*sz*U(.66,1.41)
                        pts.append((cx+xx*rr,cy+yy*rr,cz+hs*(frac+U(-.22,.31))))
                B.rings(pts,5,c,False)
                for l in range(23):
                    phi=U(-pi,pi);theta=U(-1.1,1.3)
                    w=sc*U(.76,1.67)
                    px=cx+w*cos(phi)*cos(theta);py=cy+w*sin(phi)*cos(theta);pz=cz+hs*U(.91,1.42)*sin(theta)
                    ang=U(-pi,pi)
                    sz=U(.084,.23)
                    vx=sz*cos(ang);vy=sz*sin(ang)
                    B.poly([(px-vx,py-vy,pz-.045),(px+.69*vy,py-.69*vx,pz+sz*U(-.68,.44)),(px+vx,py+vy,pz+sz*U(.12,1.39))],pick(color))
        return B.make('庭院 · 苍柏'if pine else '庭院 · 槐荫')
    pine=[grove(True)for i in range(5)]
    trees=[grove(False)for i in range(5)]
    rnd.setstate(oldstate)
    c=asset.group('S','轻量替换 · 树冠')
    for o in read('obs0'):
        b=o[3]
        if not re.match('T[0-9]{3} ',o[0])or o[1]!='MESH' or len(o[4])==0:continue
        if o[4][0][:2] not in ('40','41','42','43','44','45') or '叶片'in o[0]or '柳条'in o[0]or b[2]>2.2:continue
        x,y,z=o[11]
        if 65<x<176 and 206<y<371 or -176<x<-70 and 206<y<370:continue
        if abs(y)>490 and abs(x)<145:continue
        grow(c,x,y,z-.2,(b[5]-b[2])*.104,1 if '松'in o[0]or '柏'in o[0]else .27)
def remote():
    allroofs=read('obs5');allroofsW=read('obs4')
    cache={}
    for east in (False,True):
        c=asset.group('E' if east else 'W','轻量替换 · 东六宫' if east else '轻量替换 · 西六宫')
        B=Builder();B.box(120.75 if east else -123,289.2,1.123,107.6 if east else 103.,159.,.513 if east else .476,'court')
        for x in ([67.2,117.77,123.75,174.3]if east else[-174.1,-125.,-121.2,-71.86]):
            B.box(x,289.,1.32,.52,160.,4.53,'wall');B.box(x,289.,5.85,.87,160.,.29,'tile')
        for y in (209.77,262.36,316.2,368.5):
            B.box(120.75 if east else -123,y,1.44,107.3 if east else 102.3,.5,4.32,'wall')
            B.box(120.75 if east else -123,y,5.76,107.3 if east else 102.3,.87,.31,'tile')
        B.make('六宫 · 院墙与地坪',c)
        for o in (allroofs if east else allroofsW):
            if not (('正脊 · 垂脊 · 戗脊' if east else '正脊与垂脊') in o[0]):continue
            x0,y0,z0,x1,y1,z1=np.array(o[3])+np.array(OFF[5 if east else 4]*2)
            x=(x0+x1)*.5;y=(y0+y1)*.5
            w,d=x1-x0,y1-y0
            a=0.
            if w<d:w,d=d,w;a=pi*.5
            if w<4 or d<3:continue
            gate=w<7.3
            W=round(w-1.72,1);D=round(d-1.8,1);H=round(max(2.72,z0-2.38),1)
            n=1 if w<7.5 else 3 if w<19.2 else 5 if w<30 else 9
            key=(W,D,H,n)
            if key not in cache:
                B=Builder();B.box(0,0,-.64,W+.94,D+1.,.68,'stone3')
                val=hall(B,W,D,H,n,'xie' if w>17 else 'gable',1 if w>19 else 0,False,gate)
                cache[key]=B.make('六宫 · 压缩屋面')
            me=cache[key];h=max(v.co.z for v in me.vertices)
            place(me,c,T(x,y,2.1)@R(a)@S(1,1,max(.35,(z1-2.1)/h)))
    for code,name,w,d,h,bays,x,y,z in [('T','太和殿',63.8,34.,10.1,11,0,-91,8.85),('B','保和殿',47.86,25.7,8.84,9,0,33,8.765)]:
        c=asset.group(code,'轻量替换 · '+name)
        B=Builder();B.box(0,0,-.86,w+1.55,d+1.55,.84,'stone3')
        hall(B,w,d,h,bays,'hip' if code=='T'else 'xie',2,True,False,False,False,True)
        B.make(name+' · 远景轮廓',c,m=T(x,y,z))
media();roofline();trees();remote()
asset.save(str(ROOT/'cleanlibs'/libpath(8).name))
