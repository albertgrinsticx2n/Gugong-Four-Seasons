from runtime import chinese_font
"""Period silhouette studies for the two timekeepers of the Hall of Union.
Metric fitting based on the Palace Museum articles by Liu Yuefang and Fu Zhenlun
and the 1900 photograph of the clepsydra. The interior works are not simulated.
"""
from craft import *
PALETTE.update(jtlacquer=('时器 · 髹黑漆','211514',.272,.069),jtgold=('时器 · 阴刻描金','dcab58',.331,.804),
    jtmah=('时器 · 紫檀描边','4d241d',.366,.035),jtyu=('时器 · 泄水玉管','a0b59d',.24,.05),
    jtverd=('时器 · 旧铜','6a553b',.417,.652),jtink=('时器 · 盘面刻字','161317',.51,0.),
    jtface=('时器 · 白釉盘','e6ddbd',.26,.055),jtbr=('时器 · 铜胎','99773e',.325,.74),jtcopper=('时器 · 铸铜纹','58412c',.39,.69))
L='jtlacquer';K='jtmah';G='jtgold';I='jtink';P='jtbr';Q='jtverd';Y='jtyu';C='jtcopper'
def finish():
    for k in (L,K,G,Q,C,P):
        mat=material(k)
        if '细纹'in mat:continue
        mat['细纹']=True
        nt=mat.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        tex=nt.nodes.new('ShaderNodeTexCoord');tex.location=(-980,255)
        vec=nt.nodes.new('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.location=(-795,240)
        vec.inputs[1].default_value=(3.,4.5,32.)if k in (L,K) else (4.,5.,5.)
        ns=nt.nodes.new('ShaderNodeTexNoise');ns.location=(-550,265);ns.inputs['Scale'].default_value=5.7 if k in (L,K)else 11.8
        ns.inputs['Detail'].default_value=3.7;ns.inputs['Roughness'].default_value=.62
        ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.location=(-316,353)
        s=srgb(PALETTE[k][1])
        for el,v,amp in zip(ramp.color_ramp.elements,(.21,.794),(.55,1.28)):
            el.position=v;el.color=tuple(min(1.,f*amp)for f in s[:3])+(1.,)
        bm=nt.nodes.new('ShaderNodeBump');bm.location=(-229,-111)
        bm.inputs['Strength'].default_value=.151
        bm.inputs['Distance'].default_value=.00071 if k in (L,K) else .00125
        for a,b in ((tex.outputs['Object'],vec.inputs[0]),(vec.outputs[0],ns.inputs[0]),(ns.outputs[0],ramp.inputs[0]),(ramp.outputs[0],bs.inputs['Base Color']),(ns.outputs[0],bm.inputs['Height']),(bm.outputs[0],bs.inputs['Normal'])):nt.links.new(a,b)
def sq(b,x,y,z,w,d,k=G,r=.006):
    a=w*.5;h=d*.5
    b.line([(x-a,y,z-h),(x+a,y,z-h),(x+a,y,z+h),(x-a,y,z+h),(x-a,y,z-h)],r,k,5)
def rosette(b,x,y,z,r,n=6):
    for m in (1,.67):
        pp=[]
        for a in np.linspace(0,2*pi,31):
            rr=r*m*(.83+.179*cos(a*n))
            pp.append((x+cos(a)*rr,y-.003/m,z+sin(a)*rr))
        b.line(pp,max(.002,.037*r),G,4)
    b.sphere((x,y-.009,z),(.219*r,.079*r,.219*r),P,8,5)
def border(b,w,d,z,q=1,k=L):
    for step,ext,height,col in ((0,.00,.032,k),(.032,.044,.014,G),(.046,.058,.034,K),(.08,.107,.018,k),(.098,.128,.008,G),(.106,.132,.026,k)):
        b.box(0,0,z+step*q,w+q*ext,d+q*ext,height*q,col)
def pillar(b,x,y,z,h,r,base=L):
    b.cyl(x,y,z,r,h,base,12,r*.923)
    for f in (.006,.041,.907,.951):
        v=z+f*h
        b.cyl(x,y,v,r*1.12,.021,G,12)
        b.cyl(x,y,v+.021,r*1.164,.008,K,12)
    b.lathe(x,y,[(z,r*1.33),(z+.041,r*1.35),(z+.066,r*1.087),(z+.105,r*1.097)],P,12)
def crown(b,x,y,z,r):
    b.lathe(x,y,[(z,r*.69),(z+.011,r*.74),(z+.02,r*.56),(z+.049,r*.854),(z+.075,r*.383),(z+.09,r*.29),(z+.127,r*.09)],P,9)
    b.sphere((x,y,z+.086),r*.38,G,8,5)
def rail(b,p,q,z,h=.242,n=6):
    a=V((p[0],p[1],z));v=V((q[0]-p[0],q[1]-p[1],0))
    up=V((0,0,1))
    for f,r,k in [(0,.024,K),(.15,.007,G),(.67,.013,P),(.97,.019,L),(1.,.006,G)]:
        b.tube(a+up*h*f,a+v+up*h*f,r,k,6)
    for j in range(n+1):
        point=a+v*(j/n);x,y=point[:2]
        if j in (0,n):
            b.box(x,y,z,.052,.052,h+.04,L)
            crown(b,x,y,z+h+.028,.044)
        else:
            b.lathe(x,y,[(z,.019),(z+.066,.015),(z+.105,.039),(z+.117,.033),(z+.145,.018),(z+h,.014)],P,6)
            b.cyl(x,y,z+h*.75,.026,.019,G,7)
    for j in range(n):
        pts=[]
        for v1,v2 in ((.09,.65),(.498,.24),(.93,.65)):
            pts.append(a+v*((j+v1)/n)+up*(h*v2))
        b.line(pts,.006,G,4)
def rooflet(b,w,d,z,h,top=.47,curve=.053,dark=L,full=True):
    # Successive four-sided rings share the hips. The second eave conceals the return.
    for ix in range(4):
        w1,d1=(w,d)if ix%2==0 else(d,w)
        b.shift(R(ix*pi/2))
        def p(u,t):
            return (u*w1*(1-(1-top)*t),-d1*(1-(1-top)*t),z+curve*abs(u)**4*(1-t)**3+h*(.59*t+.41*t*t))
        b.grid([[p(u,t)for u in np.linspace(-1,1,21)]for t in np.linspace(0,1,7)],dark,True)
        b.line([p(u,0)for u in np.linspace(-1,1,27)],.018,P,7)
        b.line([p(1,t)for t in np.linspace(0,1,14)],.021,G,7)
        for u in np.linspace(-.97,.97,27):
            b.line([p(u,t)for t in np.linspace(0,1,7)],.009,P if full else K,5)
            x,y,v=p(u,0);b.sphere((x,y-.009,v),(.015,.013,.019),G,7,4)
            b.tube((x,y,v-.038),(x*.714,y*.714,z+.02),.016,dark,5)
        b.reset()
    b.box(0,0,z-.054,w*1.864,d*1.864,.059,L)
    if top>.05:b.box(0,0,z+h-.017,2*w*top,2*d*top,.028,K)
def roman(b,idx,k,rad=.584):
    # Four is written as four strokes, a common clock-dial convention.
    a=idx*pi/6
    z0=3.695
    w={'X':.064,'V':.066,'I':.021}
    width=sum(w[q]+.0105 for q in k)-.0105
    off=-width*.5
    def point(x,y):
        r=rad+y
        return (sin(a)*r+cos(a)*x,-.5538,z0+cos(a)*r-sin(a)*x)
    for q in k:
        x=off+w[q]*.5
        for i,j in {'I':[(0,0)],'X':[(-1.,1.),(1.,-1.)],'V':[(0,-1.),(0,1.)]}[q]:
            x1=x+i*w[q]*.457;x2=x+j*w[q]*.457
            y1=-.049;y2=.049
            v=.0048 if j!=-1 else .0027
            b.poly([point(x1-v,y1),point(x1+v,y1),point(x2+v,y2),point(x2-v,y2)],I)
            for t,u in ((x1,y1),(x2,y2)):
                b.poly([point(t-.013,u-.0019),point(t+.013,u-.0019),point(t+.013,u+.0019),point(t-.013,u+.0019)],I)
        off+=w[q]+.0105
def clockface(b):
    zc=3.695
    for y,r,k in [(-.501,.546,K),(-.512,.533,G),(-.522,.524,L),(-.535,.515,P),(-.546,.503,G),(-.552,.494,'jtface')]:
        b.tube((0,y+.038,zc),(0,y,zc),r,k,96)
    for r in (.474,.431,.302,.292):
        b.line([(r*sin(a),-.5532,zc+r*cos(a))for a in np.linspace(0,2*pi,85)],.00175,I if r>.35 else P,4)
    for j in range(60):
        a=j*pi/30
        def point(r,y=-.554):
            return (r*sin(a),y,zc+r*cos(a))
        b.tube(point(.469),point(.432 if j%5==0 else .45),.0058 if j%5==0 else .0024,I,6)
        if j%5==0:b.sphere(point(.453),(.009,.003,.009),I,7,4)
    for n,nm in enumerate(['XII','I','II','III','IIII','V','VI','VII','VIII','IX','X','XI']):
        roman(b,n,nm,.369)
    for s in (-1,1):
        b.tube((s*.171,-.552,zc-.077),(s*.171,-.559,zc-.077),.021,P,16)
        b.tube((s*.171,-.559,zc-.077),(s*.171,-.562,zc-.077),.014,I,12)
    for a,span in ((5.3233,.321),(.943,.446)):
        y=-.563 if span<.38 else -.585
        b.line([point(-.087,y),point(.124,y),point(.65*span,y),point(span,y)],.009,I,7,[.016,.011,.008,.002])
        for s in (-1,1):
            def p(f,d):return (span*f*sin(a)+d*cos(a)*s,y,zc+span*f*cos(a)-d*sin(a)*s)
            b.line([p(.287,0.),p(.523,.024),p(.67,.025),p(.793,.0)],.0055,I,6)
    b.sphere((0,-.595,zc),(.029,.021,.029),P,14,7)
    b.sphere((0,-.61,zc),(.017,.009,.017),G,11,5)
def clock():
    b=Builder()
    # Three tiers at 8.4, 5.4 and 3.6 chi. The upper encircling gallery and the rear stair dress the cabinet.
    border(b,2.162,1.719,.009)
    for x in (-1.014,1.014):
        for y in (-.797,.797):
            pillar(b,x,y,.135,2.52,.081)
            for j in range(18):
                z=.41+j*.113
                b.cyl(x,y,z,.084,.014,G,8)
    for n,(w,d,z,h)in enumerate(((1.448,1.,.133,2.529),(1.437,.991,2.824,1.561),(1.188,.858,4.598,.672))):
        b.box(0,0,z,w,d,h,L)
        for i in range(4):
            a,depth=(w,d)if i%2==0 else(d,w)
            b.shift(R(i*pi/2))
            b.box(0,-depth*.5-.006,z+.067,a-.115,.015,h-.148,K)
            sq(b,0,-depth*.5-.022,z+h/2,a-.148,h-.155,G,.005)
            sq(b,0,-depth*.5-.024,z+h/2,a-.184,h-.191,G,.0026)
            if not n:
                for sign in (-1,1):
                    x=sign*a*.213
                    b.box(x,-depth*.5-.027,z+.135,a*.396,.022,h-.288,L)
                    sq(b,x,-depth*.5-.042,z+h*.498,a*.341,h-.362,G,.004)
                    for j in (-1,1):
                        sq(b,x,-depth*.5-.044,z+h*.498+j*.858,a*.298,.244,P,.006)
                        rosette(b,x,-depth*.5-.056,z+h*.498+j*.858,.105)
                    sq(b,x,-depth*.5-.045,z+h*.498,a*.275,h-.972,P,.004)
                    for v in np.linspace(-.493,.493,5):
                        rosette(b,x+.056*sin(v*10),-depth*.5-.046,z+h*.49+v,.102 if abs(v)<.1 else .069)
                    b.line([(x+.048*sin(t*10),-depth*.5-.057,z+h*.49+t)for t in np.linspace(-.67,.67,27)],.0039,P,4)
                    b.sphere((sign*.071,-depth*.5-.065,z+1.19),.027,P,10,6)
            elif n==1 and i==0:
                for s in (-1,1):
                    for t in (-1,1):rosette(b,s*.48,-.52,3.623+t*.54,.111)
                clockface(b)
            elif n==1:
                for t in (-.41,0,.41):
                    rosette(b,0,-depth*.5-.028,z+.789+t,.193)
                    for sx in (-1,1):
                        b.line([(sx*(.28+.027*sin(j*19)),-depth*.5-.028,z+.787+t+j) for j in np.linspace(-.192,.192,12)],.0056,G,5)
            else:
                for q0 in np.linspace(-.34,.34,13):
                    b.box(q0*a,-depth*.5-.028,z+.128,.031,.035,h-.261,L)
            b.reset()
        for x in(-1,1):
            for y in(-1,1):pillar(b,x*(w/2-.035),y*(d/2-.035),z,h,.049)
    for z in (2.655,4.371):
        border(b,2.089,1.655,z,1.237)
        for ix in range(4):
            b.shift(R(ix*pi/2));r,l=(.997,.794)if ix%2==0 else(.794,.997)
            if ix==2 and z<3:
                rail(b,(-r,-l),(-.39,-l),z+.17,.261,3);rail(b,(.39,-l),(r,-l),z+.17,.261,3)
            else:rail(b,(-r,-l),(r,-l),z+.17,.251,10)
            for u in np.linspace(-r*.87,r*.87,11):
                b.tube((u*.71,-l*.705,z-.182),(u,-l,z+.024),.023,K,6)
                b.sphere((u,-l,z-.011),.028,G,8,5)
            b.reset()
    for side in (-1,1):
        for x in (-1,1):
            pillar(b,x*.995,side*.796,2.811,1.58,.052)
            pillar(b,x*.892,side*.655,4.544,.735,.046)
    rooflet(b,1.151,.93,5.286,.306,.163,.038,K,True)
    b.lathe(0,0,[(5.583,.112),(5.624,.093),(5.664,.038),(5.678,.07),(5.731,.039),(5.79,.004)],G,12)
    for side in (-1,1):
        b.tube((side*.382,1.739,.048),(side*.382,.863,2.844),.036,K,7)
        b.tube((side*.382,1.746,.57),(side*.382,.862,3.32),.014,G,6)
    for i in range(8):
        b.box(0,1.726-.109*i,.331+.344*i,.741,.192,.048,K)
    return b

def copper_case(b,x,y,z,w,d,h,shrink=.19):
    # Lid, waist and foot of a square vessel, square rings with short clipped corners.
    wr=w-shrink;dr=d-shrink
    curve=[(0,wr,dr),(.018,wr+.021,dr+.021),(.051,wr+.014,dr+.014),(h-.091,w-.018,d-.018),(h-.069,w+.014,d+.012),(h-.044,w+.014,d+.013),(h-.039,w-.023,d-.023),(h-.015,w+.01,d+.01),(h,w-.045,d-.045)]
    pts=[]
    for u,v,t in curve:
        a=v*.5;c=t*.5;f=.019
        pts.extend((x+kx,y+ky,z+u)for kx,ky in [(-a+f,-c),(a-f,-c),(a,-c+f),(a,c-f),(a-f,c),(-a+f,c),(-a,c-f),(-a,-c+f)])
    b.rings(pts,8,[P,G,Q,C,P,C,P,Q],False)
    b.lathe(x,y,[(z+h,.062),(z+h+.018,.052),(z+h+.023,.016),(z+h+.051,.029),(z+h+.069,.004)],P,10)
    for ix in range(4):
        b.shift(T(x,y,z)@R(ix*pi/2))
        a,c=(w,d)if ix%2==0 else(d,w)
        def pos(u,v,offset=.001):
            delta=shrink*.5*(1.-(v-.048)/(h-.113))
            return (u*(a*.5-delta-.043),-c*.5+delta-offset,v)
        for q in (.107,h-.121):
            b.line([pos(t,q,.017)for t in np.linspace(-.97,.97,7)],.006,P,5)
        for sx in (-1,1):
            b.tube(pos(sx*.94,.117,.015),pos(sx*.94,h-.13,.015),.005,P,5)
        for m in (-1.,1.):
            b.line([pos(t,.5*h+.035*m*sin(t*7.5),.016)for t in np.linspace(-.88,.88,21)],.0048,C,4)
        if ix%2==1:
            for v in (-1,1):
                b.sphere(pos(v*.38,.628*h,.032),(.021,.035,.024),P,6,5)
            b.line([pos(-.39,.625*h,.034),pos(-.38,.46*h,.071),pos(.37,.46*h,.071),pos(.39,.622*h,.034)],.012,P,7)
        b.reset()
def head(b,x,y,z,drop):
    b.sphere((x,y-.014,z),(.052,.077,.053),P,10,6)
    b.sphere((x,y-.062,z-.018),(.043,.091,.029),P,9,5)
    for r in(-1,1):
        b.line([(x+r*.027,y-.043,z+.035),(x+r*.033,y+.002,z+.091),(x+r*.075,y+.046,z+.113)],.012,G,6,[.015,.008,.003])
        b.sphere((x+r*.035,y-.059,z+.004),.009,L,7,4)
        b.line([(x+r*.018,y-.109,z-.017),(x+r*.048,y-.127,z-.044),(x+r*.071,y-.089,z-.069)],.0035,G,5)
    b.line([(x,y-.131,z-.021),(x,y-.183,z-.058),(x,y-.209,z-.088),(x,y-.218,z-drop)],.014,Y,8)
    b.cyl(x,y-.218,z-drop,.019,.021,P,11)
def bronze_keeper(b,cx,cy,z):
    # Small cast robed sculpture on the cover of the receiving cylinder.
    b.lathe(cx,cy,[(z,.084),(z+.027,.085),(z+.032,.063),(z+.043,.07)],P,12)
    for side in (-1,1):
        b.sphere((cx+side*.027,cy-.015,z+.052),(.024,.038,.021),C,8,4)
    b.lathe(cx,cy,[(z+.057,.072),(z+.088,.076),(z+.197,.049),(z+.23,.054),(z+.264,.05),(z+.301,.062),(z+.331,.048),(z+.341,.022)],P,18,True,.76)
    for v,r in [(.069,.076),(.213,.056),(.224,.056)]:
        b.cyl(cx,cy,z+v,r,.009,G,14)
    b.sphere((cx,cy,z+.376),(.043,.039,.052),P,12,7)
    b.sphere((cx,cy-.036,z+.374),(.009,.01,.011),G,7,5)
    b.lathe(cx,cy,[(z+.397,.051),(z+.403,.061),(z+.41,.04),(z+.449,.035),(z+.456,.003)],C,14)
    b.sphere((cx,cy,z+.455),.011,G,8,4)
    for side in (-1,1):
        b.sphere((cx+side*.016,cy-.035,z+.38),(.006,.004,.003),C,6,4)
        b.line([(cx+side*.046,cy,z+.31),(cx+side*.077,cy-.039,z+.239),(cx+side*.04,cy-.064,z+.258+side*.038)],.029,P,9,[.034,.046,.028])
        b.sphere((cx+side*.033,cy-.081,z+.266+side*.038),(.015,.013,.017),P,7,5)
    b.box(cx+.04,cy-.082,z-.493,.031,.021,1.033,G)
    for tick in range(49):
        b.box(cx+.041,cy-.094,z+tick*.011,.025 if tick%4==0 else .014,.002,.0019,I)
def dougong(b,w,d,z):
    for ix in range(4):
        a,c=(w,d)if ix%2==0 else(d,w)
        b.shift(R(ix*pi/2))
        for x in np.linspace(-a*.77,a*.77,7):
            b.box(x,-c*.71,z,.094,.156,.052,L)
            for n in range(3):
                dx=.029*n;dy=.065*n
                b.box(x,-c*.763-dy,z+.056+n*.054,.135+dx,.073,.029,P if n!=1 else G)
                for side in (-1.,1.):b.box(x+side*(.046+dx*.41),-c*.755-dy,z+.082+n*.054,.034,.064,.035,K)
                b.tube((x,-c*.69,z+.018+n*.052),(x,-c*.856-dy,z+.073+n*.065),.023,L,5)
        b.reset()
def water():
    b=Builder()
    # Broad ziggurat on a stepped waist. The lower step projects into the central aisle.
    b.box(0,-.198,.004,2.28,2.39,.167,K)
    b.box(0,-.793,.164,1.33,1.664,.145,K)
    b.box(0,-.788,.307,1.36,1.677,.025,G)
    for side in (-1,1):
        b.box(side*.508,-.989,.332,.044,.925,.019,P)
    for x in (-.753,.753):
        for z,w,d,h,k in [(.168,.677,1.794,.106,L),(.274,.614,1.763,.071,G),(.345,.52,1.711,.991,K),(1.335,.629,1.864,.071,G),(1.406,.677,1.898,.07,L),(1.476,.705,1.923,.046,P),(1.522,.707,1.96,.183,K),(1.706,.759,1.977,.043,G),(1.749,.759,1.99,.043,L)]:
            b.box(x,.052,z,w,d,h,k)
        for j in range(3):
            z=.529+j*.308
            b.box(x,-.826,z-.136,.453,.058,.274,L)
            sq(b,x,-.859,z,.415,.242,P,.007);rosette(b,x,-.869,z,.113,7)
        for t in np.linspace(-.304,.304,7):
            b.lathe(x+t,-.902,[(1.528,.012),(1.568,.04),(1.612,.043),(1.66,.029),(1.704,.012)],P,8)
        for sx in (-1,1):
            b.box(x+sx*.225,-.841,.338,.026,.058,.99,P)
        for j in range(4):
            y=j*.397-.548
            b.box(x+math.copysign(.255,x),y,.439,.019,.357,.824,L)
            for n in (-1,1):
                b.cyl(x+math.copysign(.275,x),y+n*.156,.438,.008,.834,P,6)
    # Back partition and main pavilion.
    b.box(0,.804,.241,1.967,.146,1.549,K)
    b.box(0,.745,1.754,2.221,.352,.061,P)
    for sx in (-1,1):
        for sy in (-1,1):
            pillar(b,sx*.977,sy*.719+.05,1.762,2.511,.057,K)
        pillar(b,sx*.397,-.698,1.77,2.436,.046,L)
        rail(b,(sx*.421,-.893),(sx*1.017,-.893),1.799,.283,4)
        rail(b,(sx*1.04,-.868),(sx*1.04,.873),1.8,.279,9)
        for j in range(4):
            x=sx*(.467+.135*j)
            sq(b,x,-.703,3.941,.124,.217,P,.006)
            b.line([(x-.056,-.706,3.92),(x,-.707,3.874),(x+.061,-.705,4.021)],.007,G,4)
        for jy in(-.694,.781):
            b.line([(sx*.376,jy,3.601),(sx*.329,jy,3.752),(sx*.226,jy,3.831),(0,jy,3.889)],.024,P,6)
            for j in range(6):
                v=.429+j*.071
                b.line([(sx*v,jy,3.775),(sx*v,jy,4.04)],.012,P,5)
    for z,w,d in ((4.095,2.182,1.779),(4.237,2.227,1.906),(4.688,1.533,1.257),(4.948,1.633,1.359)):
        border(b,w,d,z,.821,K)
    for x in np.linspace(-.968,.968,11):
        b.box(x,-.877,4.022,.152,.042,.081,K)
        b.tube((x-.057,-.905,4.045),(x+.057,-.906,4.045),.009,P,6)
    dougong(b,1.413,1.228,4.218)
    rooflet(b,1.514,1.277,4.479,.338,.447,.082,L)
    b.box(0,0,4.679,1.471,1.231,.395,K)
    for u in np.linspace(-.68,.68,8):rosette(b,u,-.632,4.865,.079)
    dougong(b,1.077,.927,4.939)
    rooflet(b,1.155,.99,5.185,.364,.291,.071,K)
    b.box(0,0,5.542,.693,.591,.032,P)
    b.lathe(0,0,[(5.568,.107),(5.617,.085),(5.66,.036),(5.705,.056),(5.79,.006)],G,14)
    # Three vertically arranged supply vessels; a fourth squarish vessel to the rear catches overflow.
    # Their sizes descend by one chi-tenth. Brass spouts carry the jade-colored dripping tubes.
    for i,(w,h,z,y)in enumerate([(.566,.499,1.716,-.169),(.6,.533,2.423,.034),(.633,.567,3.164,.242)]):
        b.box(0,y,z-.062,.812,w+.091,.061,L)
        b.box(0,y,z-.078,.799,w+.076,.023,G)
        copper_case(b,0,y,z,w,w,h)
        head(b,0,y-w*.5+.033,z+.185,.24)
        for sx in(-1,1):
            b.box(sx*.364,y-.083,1.559,.041,.048,z-1.57,K)
    copper_case(b,0,.497,1.129,.567,.567,.495)
    b.box(0,.499,1.021,.887,.648,.105,K)
    b.line([(0,.078,2.121),(0,.304,2.092),(0,.502,1.742)],.022,P,7)
    # Receiving drum, arrow scale and the small bronze scale-bearer.
    by=-.982
    b.lathe(0,by,[(.334,.282),(.377,.258),(.404,.257),(.449,.226),(1.37,.234),(1.409,.257),(1.426,.255),(1.457,.216)],Q,32)
    for z,r in [(.394,.265),(.47,.24),(1.297,.239),(1.389,.259),(1.421,.256)]:b.cyl(0,by,z,r,.014,P,32)
    bronze_keeper(b,-.022,by-.012,1.46)
    for x in (-.338,.338):pillar(b,x,-.347,.335,1.323,.035,L)
    for x in (-.524,.524):
        rail(b,(x,-1.308),(x,-.303),.333,.185,6)
    return b
def improve(group):
    finish()
    records=[]
    for fn,pattern,p,q,rot in [(clock,'大自鸣钟',-4.258,.154,pi*.5),(water,'铜壶滴漏',4.767,.149,-pi*.5)]:
        old=next(o for o in group.all_objects if pattern in o.name)
        assert not old.library
        builder=fn();mesh=builder.make('交泰殿 · '+pattern+' · 校正')
        previous=old.data
        old.data=mesh
        if previous.users==0:bpy.data.meshes.remove(previous)
        old.matrix_world=T(0,257,4.1771009365)@T(p,q,.02508-(.009 if pattern=='大自鸣钟'else .004))@R(rot)
        old['史料']=('刘月芳《交泰殿的自鸣钟》'if pattern=='大自鸣钟'else'傅振伦《交泰殿的铜壶滴漏》及交泰殿旧照')
        old['复原范围']='依据原文比例、旧照轮廓和本殿柱距拟合。细部和表面处理有推测，内部机件与水路未模拟。'
        mesh.validate(clean_customdata=False);mesh.update()
        records.append([old.name,len(mesh.vertices),len(mesh.polygons)])
    tile_and_screen(group)
    return records

def tile_and_screen(group):
    import bmesh
    base=T(0,257,4.1771009365)
    ob=next(o for o in group.all_objects if '砖墙与天花'in o.name)
    bpy.context.view_layer.update()
    old=ob.data;M=base.inverted()@ob.matrix_basis
    print('天花匹配',M.translation[:],[(m.name,m.get('工种'))for m in old.materials],flush=True)
    bm=bmesh.new();bm.from_mesh(old)
    remove=set()
    for face in bm.faces:
        if old.materials[face.material_index].get('工种','')not in ('teal','gold','darkblue'):continue
        vv=[M@v.co for v in face.verts]
        if max(abs(pt.y)for pt in vv)>6.42:continue
        if old.materials[face.material_index].get('工种','')=='teal' and min(v.z for v in vv)>5.956:continue
        if min(pt.z for pt in vv)>5.82:remove.update(face.verts)
    assert len(remove)>17000,len(remove)
    bmesh.ops.delete(bm,geom=list(remove),context='VERTS')
    bm.to_mesh(old);bm.free();old.update()
    # Keep the decorative detail and all materials of one coffer from T11, sharing the mesh across the ceiling.
    temple=next((Path(bpy.path.abspath(lib.filepath,library=lib.parent)).resolve()for lib in bpy.data.libraries if lib.filepath.replace(chr(92),'/').split('/')[-1]==libpath(2).name),libpath(2))
    with bpy.data.libraries.load(str(temple),link=True)as(src,dst):dst.objects=['天花 · 05间南 · 第01排']
    panel=dst.objects[0].data.copy()
    panel.name='交泰 · 井口团龙板 · 取太和殿 T11 纹饰'
    bm=bmesh.new();bm.from_mesh(panel)
    rm=[v for v in bm.verts if abs(v.co.x)>.5]
    bmesh.ops.delete(bm,geom=rm,context='VERTS');bm.to_mesh(panel);bm.free()
    assert len(panel.vertices)==3052 and len(panel.polygons)==1140,(len(panel.vertices),len(panel.polygons))
    zz=min(v.co.z for v in panel.vertices)
    for v in panel.vertices:v.co.z-=zz
    panel.update()
    tray=newcol('交泰 · 团龙天花',group)
    for i in range(-6,7):
        for j in range(-6,7):
            if abs(i)<2 and abs(j)<2:continue
            m=base@T(i*.968,j*.968,5.888)@S(.968,.968,1.)
            tile=place(panel,tray,m)
            tile.name='团龙天花 · %02d-%02d'%(i+7,j+7)
    assert len(tray.objects)==160
    # The original model's central silk panel is behind the seat. A short excerpt, in a printed hand, is set on it.
    b=Builder();font=bpy.data.fonts.load(chinese_font(),check_existing=True)
    lines=['御製交泰殿銘','乾清宮後','坤寧宮前','殿名交泰','象取地天']
    for r,line in enumerate(lines):
        x=.324-r*.162
        for n,letter in enumerate(line):
            z=2.107-(.093 if r==0 else .123)*n-(0 if r==0 else .058)
            cu=bpy.data.curves.new('字模','FONT');cu.font=font;cu.body=letter;cu.align_x='CENTER';cu.align_y='CENTER'
            cu.size=1.;cu.resolution_u=4;cu.extrude=.007
            obj=bpy.data.objects.new('字',cu);group.objects.link(obj)
            bpy.context.view_layer.update()
            mesh=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            assert mesh.vertices,letter
            ll=[v.co.copy()for v in mesh.vertices]
            xl=[v.x for v in ll];yy=[v.y for v in ll]
            cx=(max(xl)+min(xl))*.5;cy=(max(yy)+min(yy))*.5
            r0=(.081 if r==0 else .098)/max(max(xl)-min(xl),max(yy)-min(yy))
            k=b.verts([(x+(v.x-cx)*r0,3.3729-v.z*r0,z+(v.y-cy)*r0) for v in ll])
            for f in mesh.polygons:b.face(tuple(k+j for j in f.vertices),L)
            bpy.data.objects.remove(obj,do_unlink=True);bpy.data.meshes.remove(mesh);bpy.data.curves.remove(cu)
    for x in (-.482,.482):b.box(x,3.372, .753,.006,.001,1.376,G)
    for z in (.753,2.144):b.box(0,3.372,z,.972,.001,.007,G)
    for u in (1.485,1.394):
        b.box(-.33,3.369,u,.075,.003,.074,'red2')
        sq(b,-.33,3.366,u+.036,.066,.066,'ivory',.002)
        for d in (-1.,1.):b.box(-.33+d*.013,3.365,u+.021,.004,.004,.029,'ivory')
    excerpt=b.make('后扆 · 交泰殿铭 · 节录',group,m=base)
    excerpt['依据']='《国朝宫史续编》卷五十五，取开篇十六字。为楷体节录，未模拟御笔原迹。'
    if font.users==0:bpy.data.fonts.remove(font)
    print('更新天花与屏心',len(tray.objects),len(panel.polygons),len(excerpt.data.polygons),flush=True)
