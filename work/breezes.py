from filmlight import *
from mathutils import Euler,Quaternion
rnd=random.Random(472192)
U=rnd.uniform;C=rnd.choice
rte=np.load(ROOT/'flight.npy')
def evt(o,a,b):
    for f,h in [(a-.34,True),(a,False),(b,False),(b+.34,True)]:
        for path in ['hide_render','hide_viewport']:
            setattr(o,path,h);o.keyframe_insert(data_path=path,frame=frame(f))
def lin(o):
    if not o.animation_data:return
    slot=o.animation_data.action_slot
    for c in o.animation_data.action.layers[0].strips[0].channelbag(slot).fcurves:
        if 'hide_' in c.data_path:continue
        for k in c.keyframe_points:k.interpolation='LINEAR'
def key(o,t,loc=None,ang=None,size=None):
    for path,what in [('location',loc),('rotation_euler',ang),('scale',size)]:
        if what==None:continue
        setattr(o,path,what);o.keyframe_insert(data_path=path,frame=frame(t))
def prep():
    for k,n,h,r,e in [('petA','雨后桃花','f9b3bc',.708,.14),('petB','红蕾','db657e',.647,.127),('petC','海棠','ffe6e1',.689,.143),('glA','银杏金叶','f9bf23',.482,.066),('glB','银杏夕照','e49313',.496,.043),('glC','赤叶','bf5313',.566,.042),('glD','杏叶·暗','a36a14',.702,.036),('flake','微晶','eff7ff',.918,0.),('flake2','雪絮','f6fbff',.939,0.),('swallow','玄羽','1c2029',.313,0.),('breast','乳羽','f5eee3',.735,0.),('fawn','赭红','9f5226',.69,0.)]:
        PALETTE[k]=(n,h,r,0)
        m=material(k)
        bs=next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED')
        if k.startswith('flake'):
            bs.inputs['Emission Color'].default_value=(.821,.891,1.,1.)
            z=bs.inputs['Emission Strength']
            f=.71 if k=='flake'else 1.3
            keys(z,[(86.,.842*f),(91.,.726*f),(95.6,.593*f),(100.8,.462*f),(103.,.391*f),(106.,.253*f),(110.,.114*f)])
            nt=m.node_tree
            out=next(q for q in nt.nodes if q.type=='OUTPUT_MATERIAL')
            tr=node(nt,'ShaderNodeBsdfTransparent','初雪',-265,440)
            mx=node(nt,'ShaderNodeMixShader','渐入',340,600)
            val_input(mx.inputs[1],tr.outputs[0]);val_input(mx.inputs[2],bs.outputs[0]);val_input(out.inputs[0],mx.outputs[0])
            keys(mx.inputs[0],[(0,0.),(86.11,0.),(88.69,.36),(90.7,1.),(103.31,1.),(105.8,.57),(108.31,0.)])
        elif e>0:
            bs.inputs['Emission Color'].default_value=srgb(h);bs.inputs['Emission Strength'].default_value=e
        if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
def blossommesh(k):
    B=Builder()
    pts=[]
    for v in np.linspace(0,1,6):
        w=.025*max(.036,sin(pi*v)**.55)*(.64+.575*v)
        pt=[]
        for u in [-1.,-.48,0,.48,1.]:
            y=(v-.51)*.058-.0052*(1.-abs(u))*(v**5)
            x=w*u
            pt.append((x,y,.0068*u*u*v+.0054*v**3+.0025*sin(9*v+u*3)))
        pts.append(pt)
    B.grid(pts,k,True)
    return B.make('空中旋落 · 海棠花瓣')
def fanleaf(k,drift=False):
    B=Builder()
    B.tube((0,-.066,-.0006),(0,-.017,.003),.00116,k,4,.00173)
    for s in (-1,1):
        rows=[]
        for r in np.linspace(.013,1.,4):
            pts=[]
            for j,t in enumerate(np.linspace(.03,1.32,12)):
                t=t*s
                rr=(.065+.0019*(j%3)-.013*exp(-abs(t)*9)-.011*(abs(t)/1.32)**2)*r
                x=rr*sin(t);y=rr*cos(t)-.017
                z=.006*sin(j*1.28)*r+.0064*abs(t)*r**2+.001
                if drift:z+=r**2*(.015*x*11-.01)
                pts.append((x,y,z))
            rows.append(pts)
        B.grid(rows,k,True,s<0)
    return B.make('银杏 · 扇叶')
def loc(t):
    return rte[max(0,min(len(rte)-1,round(t*60)+10))]
def orient(p):
    yaw,el,r=np.radians(p[4:7])
    return Quaternion((0,0,1),-yaw)@Quaternion((1,0,0),pi/2+el)@Quaternion((0,0,1),r)
def floaters(asset):
    a=asset.group('P2','春 · 风起花落')
    b=asset.group('Y2','秋 · 庭间落叶')
    pms=[blossommesh(k)for k in ('petA','petB','petC')]
    lms=[fanleaf(k,True)for k in ('glA','glB','glC')]
    def tuft(c,rng,count,near,far,spread,vx,vy,sink,extent):
        for _ in range(count):
            t=U(*rng)
            pose=loc(t)
            depth=U(near,far);hhv=18/pose[7];alpha=U(-1,1)*hhv;beta=U(-.58,.58)*hhv
            p=V(pose[1:4])+orient(pose)@V((alpha*depth*spread,beta*depth*spread,-depth))
            stem=1. if c==a else 1.
            duration=U(.75,1.23)*extent
            vx0=vx+U(-.246,.375);vy0=vy+U(-.23,.23);vz0=U(.68,1.14)*sink
            freq=U(2.6,5.6);phase=U(0,6.28);rad=U(.13,.51)
            roll=U(-2.46,2.46);rate=U(1.1,4.52);pitch=U(.59,1.63)
            def at(tt):
                dt=tt-t
                return p+V((dt*vx0+rad*sin(freq*dt+phase),dt*vy0+rad*cos(.76*freq*dt+phase),-dt*vz0+.084*sin(1.27*freq*dt+phase)))
            if t<11.4 and p.y>-566.7 and abs(p.x)>50.6 and p.z<32.:continue
            if 49.<t<52.1 and p.y<-70.:continue
            if t>68 and t<73.62:
                if not 118.12<p.x<123.36 or p.z<1.7:continue
                if p.y<211:continue
            if t>51 and t<57 and p.z<9.46:continue
            if 74.3<t<80 and p.z<8.46:continue
            # keep foreground petals out of the optical center, including the camera's exposure interval
            if min((at(ti)-V(loc(ti)[1:4])).length for ti in np.arange(t-1.52,t+1.54,.0333))<(.88 if t<11 else .84):continue
            m=C(pms) if c==a else C(lms)
            o=place(m,c,T(*p))
            o.visible_shadow=False
            s=U(.53,1.17) if c==a else U(.61,1.21)
            begin=t-duration;end=t+duration
            evt(o,begin-.15,end+.15)
            secs=np.linspace(begin,end,ceil(duration*2/.255)+1)
            for ti in secs:
                dt=ti-t
                v=at(ti)
                q=(roll+pitch*sin(phase+2.44*dt),pitch*.8+dt*rate,.17+2.1*sin(dt*2.25+phase))
                k=min(1.,max(0.,(ti-begin)/.63),max(0.,(end-ti)/.61))
                if 69<t<73.65:k*=min(1,max(0.,(v.z-1.61)/.246))
                key(o,ti,v,q,[s*k]*3 if k<.9999 or ti in (secs[1],secs[-2]) or min(ti-begin,end-ti)<1.075 else None)
    tuft(a,(0.,1.85),145,1.44,9.5,1.17,-1.216,.29,.648,3.14)
    tuft(a,(1.44,3.81),87,2.72,12.3,1.3,-1.768,.35,.691,3.09)
    tuft(a,(3.7,6.55),32,3.37,15.7,1.22,-2.17,1.0,.764,3.01)
    tuft(a,(7.72,10.52),17,3.6,12.35,1.4,-1.23,.36,.48,2.81)
    tuft(b,(50.95,54.36),49,4.53,14.1,1.33,-1.14,.643,.784,3.32)
    tuft(b,(54.96,59.17),36,4.51,11.8,1.2,1.38,-.41,.836,2.81)
    tuft(b,(68.28,69.34),34,2.91,8.47,1.4,-.581,.694,.908,2.81)
    tuft(b,(69.99,74.66),218,2.2,14.3,1.29,-.63,1.41,.913,3.93)
    tuft(b,(75.01,79.71),164,2.98,18.51,1.33,-.901,.79,.937,3.2)
    # leaves blown to the edges of the paving in the long lane
    leaves=[fanleaf(k)for k in ('glA','glB','glC','glD')]
    B=Builder()
    for j in range(1250):
        y=U(211.3,300.9)
        if j<718:
            y=C([222.,236.,240.,259.,276.,286.])+U(-3.96,4.18)
            x=C([-1,1])*U(1.576,2.79)
        else:x=U(-2.77,2.76)
        ht=1.627 if abs(x)<1.08 or 2.77<abs(x) else 1.607
        if 1.12<abs(x)<1.56:ht=1.604
        m=C(leaves)
        a=R(U(0,6.28))@S(U(.57,1.185))
        B.shift(T(120.75+x,y,ht+U(-.003,.004))@a)
        vi=B.verts([v.co[:] for v in m.vertices])
        for poly in m.polygons:B.face(tuple(vi+i for i in poly.vertices),m.materials[0],True)
    o=B.make('金风 · 石街积叶',b);evt(o,48.2,86.9)
def snow(asset):
    c=asset.group('X1','冬 · 流雪')
    def layer(x0,x1,y0,y1,z0,z1,t0,t1,num,rad,drift,vy,rate,nm):
        tm=(t0+t1)*.5
        for i in range(9):
            sx=U(.53,1.2)*drift;sy=U(-.064,.064)+vy;sz=-rate*U(.764,1.17)
            phase=U(0,pi*2)
            def trans(t):
                return (sx*(t-tm)+.22*sin(1.753*(t-tm)+phase),sy*(t-tm)+.16*cos(1.419*(t-tm)+phase),sz*(t-tm)+.081*sin(2.24*(t-tm)+phase))
            B=Builder()
            samples=np.arange(t0,t1,.073)
            eyes=[tuple(V(loc(t)[1:4])-V(trans(t))) for t in samples]
            p=np.array(eyes)
            pts=np.random.default_rng(6722+i+round(z0*61)).uniform((x0,y0,z0),(x1,y1,z1),(num//9,3))
            # remove the very closest snow before meshing to avoid flashes across the lens
            good=np.ones(len(pts),dtype=bool)
            for j,q in enumerate(p):
                ids=(abs(pts[:,1]-q[1])<1.56)
                good[ids]&=np.sum((pts[ids]-q)**2,axis=1)>(.38 if q[2]<8 else 1.42)**2
            for x,y,z in pts[good]:
                s=rad*U(.175,1.)**1.16
                m='flake2' if rnd.random()<.193 else 'flake'
                yy=U(.716,1.11)*s;xx=U(.726,1.21)*s
                k=B.verts([(x+xx,y,z),(x-xx,y,z),(x,y+yy,z),(x,y-yy,z),(x,y,z+s*.878),(x,y,z-s)])
                for face in [(0,2,4),(2,1,4),(1,3,4),(3,0,4),(0,5,2),(2,5,1),(1,5,3),(3,5,0)]:B.face(tuple(k+a for a in face),m,True)
            o=B.make(nm+' · %02d'%i,c);o.visible_shadow=False
            for t in np.linspace(t0-.43,t1+.43,ceil((t1-t0+.86)/.28)+1):key(o,t,trans(t))
            evt(o,t0,t1)
    layer(-134,-24,256,345,17.56,44.5,85.63,94.26,22226,.032,.602,-.23,1.14,'西六宫高处')
    layer(-110,-81,294.82,300.91,1.35,18.3,86.13,96.91,3572,.015,.58,.04,.95,'体和殿南')
    layer(-112.36,-80.32,312.42,330.17,-2.52,18.7,87.52,105.47,13334,.0146,.437,.0,.92,'储秀宫阶前')
    layer(-146,-45,282,395,17.99,44.85,94.7,107.12,14693,.025,.495,.023,1.04,'庭上薄雪')
    layer(-171,-40,201,316,31.67,67.61,97.71,109.21,8776,.031,.614,-.062,1.22,'远檐飞雪')
def swallows(asset):
    def swift(c,k,scale,keys7,ampl=True):
        B=Builder()
        B.sphere((0,.009,0),(.026,.099,.028),'swallow',10,7)
        B.sphere((0,.043,-.011),(.0229,.062,.021),'breast',9,5)
        B.sphere((0,.087,.013),(.023,.028,.025),'swallow',10,6)
        B.sphere((0,.102,.008),(.02,.021,.019),'fawn',9,5)
        B.tube((0,.101,.011),(0,.13,.009),.011,'swallow',6,0.)
        for sign in (-1,1):
            B.poly([(sign*.008,-.048,.001),(sign*.034,-.107,.003),(sign*.062,-.192,.007),(0.,-.108,0.)],'swallow')
            rows=[]
            for x,y0,y1,z in [(.014,.06,-.045,.006),(.067,.07,-.037,.014),(.123,.066,-.033,.017),(.179,.03,-.058,.013),(.229,-.026,-.081,.018),(.253,-.078,-.092,.025),(.258,-.105,-.111,.029)]:
                rows.append([(sign*x,y0,z),(sign*x,y0*.4+y1*.6,z+.018),(sign*x,y1,z-.008)])
            B.grid(rows,'swallow',True,reverse=sign<0)
        o=B.make('飞燕 · %02d'%k,c)
        # bend wings about shoulder and wrist, retaining constant body, tail fork and beak
        base=o.shape_key_add(name='滑翔')
        for side in (-1,1):
            kb=o.shape_key_add(name='振翅 · '+('收'if side==-1 else'展'))
            for vert,dst in zip(base.data,kb.data):
                x,y,z=vert.co
                ax=abs(x)
                if ax<.031 or y<-.124:continue
                d=min(.114,ax-.021)
                e=max(0,ax-.135)
                alpha=side*(.706 if side>0 else .871)
                beta=side*(1.061 if side>0 else .677)
                dst.co.x=math.copysign(.021+d*cos(alpha)+e*cos(beta),x)
                dst.co.y=y-abs(e)*(.14 if side<0 else .39)
                dst.co.z=z+d*sin(alpha)+e*sin(beta)
            tt=keys7[0][0];tf=keys7[-1][0]
            lag=U(0,.3);beat=U(5.15,6.69)
            for it in range(-3,round((tf-tt)*beat*2)+6):
                t=tt+lag+it*.5/beat
                vals=(sin(t*3.1+2.45*k)+.43*sin(t*4.2))*.5+.41
                kb.value=max(.041,min(vals,1.)) if (it%2==1)==(side>0) else 0.
                kb.keyframe_insert('value',frame=frame(t))
        for t,x,y,z,hd,pit,bank in keys7:
            key(o,t,(x,y,z),Euler((radians(pit),radians(bank),radians(-hd)),'ZXY'),[scale]*3)
        evt(o,tt,tf)
    c=asset.group('P3','午门 · 回燕')
    d=asset.group('M1','夏 · 河上飞燕')
    for i in range(5):
        q=U(.81,1.154);vt=U(-.43,.52);u=U(-2.6,2.6);v=U(-1.22,3.3)
        ks=[(2.55+vt,57+u,-540+i,29+v,-113,-11,28),(4.46+vt,25+u,-548+i,23.4+v,-87,-6,.1),(6.25+vt,-.7+u,-534+i,22.18+v,-43,4,-25),(8.75+vt,-26+u,-508+i,34.21+v,-34,23,24),(12.3+vt,-78+u,-508+i,53+v,-120,9,11)]
        swift(c,i,q,ks)
    for i in range(6):
        vt=U(-.55,.62);u=U(-1.54,1.62);v=U(-.15,1.16);q=U(.722,1.041)
        ks=[(12.1+vt,-64+u,-397+i*1.23,16.8+v,96,-15,-13),(14.11+vt,-33+u,-393+i*.8,5.81+v,81,-9,17),(16.01+vt,-3.8+u,-391+i*.96,3.22+v,68,3,12),(17.22+vt,11+u,-378+i*.98,5.3+v,39,16,12),(19.24+vt,24.77+u,-347+i*.88,13.3+v,27,12,-14),(21.58+vt,51+u,-322+i,21.69+v,64,24,-10),(23.86+vt,83+u,-324+i,33.96+v,121,4,-8)]
        swift(d,i+6,q,ks)
def effects(asset):
    prep()
    floaters(asset)
    swallows(asset)
    snow(asset)
