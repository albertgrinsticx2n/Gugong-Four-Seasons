from innerkit import *
# Imperial timekeepers: original, static cabinet and vessel studies, without a working mechanism.
def mould(B,w,d,z,main='bord'):
    for e,hh,dh,k in [(0,.074,0,main),(.074,.029,.087,'wood'),(.103,.014,.086,'brass'),(.117,.057,.149,main),(.174,.015,.174,'gold')]:
        B.box(0,0,z+e,w+dh,d+dh,hh,k)
def roofcap(B,w,d,z,h):
    for sy in(-1,1):
        def p(x,a):
            return (x*w*(1-a*.412),sy*d*(1-a),z+h*(a*.59+a*a*.41)+.14*abs(x)**4*(1-a)**4)
        B.grid([[p(x,a)for x in np.linspace(-1.,1.,17)]for a in np.linspace(0,1.,9)],'bord',True,reverse=sy>0)
        B.line([p(x,0)for x in np.linspace(-1.,1.,21)],.033,'brass',7)
        def q(y,a):return (sy*w*(1-a*.412),y*d*(1-a),z+h*(a*.59+a*a*.41)+.14*abs(y)**4*(1-a)**4)
        B.grid([[q(y,a)for y in np.linspace(-1.,1.,17)]for a in np.linspace(0,1.,9)],'red3',True,reverse=sy<0)
        B.line([q(y,0)for y in np.linspace(-1.,1.,21)],.029,'brass',7)
        for sx in (-1,1):
            B.line([p(sx,a)for a in np.linspace(0,1,15)],.039,'brass',7)
        for x in np.linspace(-.97,.97,39):
            B.line([p(x,a)for a in np.linspace(0,1.,10)],.013,'wood',5)
    B.cube((0,0,z+h+.031),(w*1.196,.113,.118),'bord')
    B.cube((0,0,z+h+.089),(w*1.248,.141,.039),'gold')
    B.box(0,0,z-.061,w*1.93,d*1.92,.078,'red3')
def flower(B,cx,cy,cz,r,petals=8):
    for j in range(petals):
        a=j*pi*2/petals
        B.line([(cx+r*(.47+.316*cos(t))*cos(a+.274*sin(t)),cy-r*.041*(1+cos(t)),cz+r*(.47+.316*cos(t))*sin(a+.274*sin(t)))for t in np.linspace(0,pi*2,16)],r*.023,'brass',5)
    B.sphere((cx,cy-.015,cz),(.172*r,.044*r,.172*r),'gold',9,6)
def clock():
    b=Builder()
    mould(b,2.274,1.991,0.)
    for i,(w,d,z,h)in enumerate([(2.194,1.884,.189,1.452),(2.127,1.803,1.83,2.436),(1.892,1.704,4.455,.657)]):
        b.box(0,0,z,w,d,h,'bord')
        b.box(0,-d*.5-.008,z+.104,w-.254,.047,h-.186,'red3')
        if i==0:
            for sx in(-1,1):
                for j in (0,1):
                    x=sx*(.227+j*.461)
                    b.box(x,-d*.5-.066,z+.184,.411,.115,h-.379,'wood')
                    b.box(x,-d*.5-.137,z+.223,.351,.042,h-.447,'bord')
                    flower(b,x,-d*.5-.164,z+.71,.152)
        if i==2:
            b.box(0,-d*.5-.04,z+.094,w-.375,.067,h-.178,'groove')
            for j in range(-9,10):
                b.box(j*.076,-d*.5-.093,z+.082,.029,.039,h-.163,'wood')
        if i<2:mould(b,w+.034,d+.013,z+h)
        for sx in(-1,1):
            for sy in(-1,1):
                b.cyl(sx*(w/2-.072),sy*(d/2-.034),z,.086,h,'wood',12)
                for dz in (.02,.091,h-.043):b.cyl(sx*(w/2-.072),sy*(d/2-.034),z+dz,.091,.017,'brass',12)
    roofcap(b,1.267,1.106,5.105,.444)
    b.sphere((0,0,5.7),(.071,.071,.092),'brass',10,7)
    zc=3.102
    for y,r,k in [(-.98,.927,'groove'),(-1.021,.893,'gold'),(-1.042,.856,'bronze'),(-1.054,.812,'ivory')]:
        b.tube((0,y+.04,zc),(0,y,zc),r,k,64)
    for j in range(60):
        a=(j*pi/30.)
        def pos(r,y=-1.058):
            return (r*sin(a),y,zc+r*cos(a))
        b.tube(pos(.767),pos(.684 if j%5==0 else .718),.011 if j%5==0 else .006,'iron',6)
        if j%5==0:
            b.sphere(pos(.614),(.037,.011,.037),'brass',8,5)
    for a,L in ((5.239,.424),(.804,.653)):
        y=-1.09 if L>.61 else -1.072
        b.line([pos(-.19,y),pos(.21,y),pos(L,y)],.019,'iron',7,[.025,.027,.007])
        b.sphere(pos(L*.66,y),(.046,.019,.043),'iron',9,5)
    b.sphere((0,-1.124,zc),(.071,.051,.071),'gold',13,6)
    for sx in(-1,1):
        for sy in(-1,1):flower(b,sx*.771,-.973,zc+sy*.898,.203)
        b.tube((sx*.394,2.77,.039),(sx*.394,.914,2.622),.046,'bord',8)
    for i in range(13):
        b.box(0,2.75-.147*i,.051+.2*i,.866,.242,.061,'wood')
    return b
def clepsydra():
    b=Builder();mould(b,2.411,2.286,.016)
    for sx in(-1,1):
        for sy in(-1,1):
            x=sx*1.051;y=sy*.976
            b.cyl(x,y,.203,.071,4.576,'red3',16)
            b.cyl(x,y,.218,.11,.103,'brass',12)
            b.cyl(x,y,4.491,.09,.241,'gold',14)
            b.cyl(x,y,4.654,.15,.103,'bord',10)
            b.line([(x*.623,y,4.836),(x*.772,y,4.631),(x*.977,y,4.42)],.081,'wood',7)
    mould(b,2.184,2.104,4.72)
    roofcap(b,1.362,1.31,4.886,.582)
    for tier in range(4):
        z=.409+tier*.914; x=.0 if tier>0 else .162; y=.439 if tier>0 else -.493
        r=.347+tier*.041;h=.608
        b.box(x,y,z-.079,2.226,1.083,.113,'wood')
        b.lathe(x,y,[(z+.034,r*.892),(z+.154,r*.965),(z+.567,r),(z+.605,r*1.079),(z+.633,r*1.079),(z+.655,r*.977),(z+.671,r*.746),(z+.689,r*.371),(z+.726,r*.147)],'bronze2',28)
        for h1 in (.077,.523,.606):b.cyl(x,y,z+h1,r*1.038,.021,'brass',28)
        b.sphere((x,y,z+.765),(.056,.056,.064),'gold',11,7)
        for sx in (-1,1):
            b.line([(x+sx*r,y,z+.42),(x+sx*(r+.13),y,z+.543),(x+sx*(r+.131),y,z+.29),(x+sx*r,y,z+.318)],.029,'bronze',7)
        if tier:
            b.line([(x,y-r+.07,z+.28),(x,y-r-.092,z+.28),(x-.054,y-r-.247,z+.202),(x-.079,y-r-.277,z+.129)],.037,'brass',8)
            b.sphere((x-.059,y-r-.242,z+.211),(.09,.104,.068),'gold',10,6)
    for sx in(-1,1):
        b.cyl(.16+.17*sx,-.492,.448,.032,1.93,'brass',8)
    b.box(.16,-.476,1.005,.047,.057,1.81,'bronze2')
    for j in range(21):b.box(.16,-.51,1.133+.075*j,.028,.014,.006,'lightgold')
    b.box(.16,-.47,2.372,.46,.12,.106,'wood')
    return b
def instruments(c,m):
    for sx,nm,b in ((-1,'大自鸣钟 · 三层木柜',clock()),(1,'铜壶滴漏 · 木亭与壶架',clepsydra())):
        ob=b.make('交泰殿 · '+nm,c,m=m@T(sx*4.357,1.233,.029))
        ob['复原范围']='按馆方记载及当地柱距拟配的陈设外观。钟机和水路未作机械仿真。'
    for s,n in ((-1,12),(1,13)):
        b=Builder()
        for y in (.512,1.623):
            b.box(0,y,.811,1.377,.823,.092,'red3')
            b.box(0,y,.904,1.346,.801,.021,'gold')
            for dx in (-.59,.59):
                for dy in (-.312,.312):b.box(dx,y+dy,.0,.078,.078,.814,'bord')
        for j in range(n):
            x=(j%4-1.5)*.308;y=(.375,.678,1.474,1.771)[j//4]
            b.box(x,y,.93,.251,.25,.17,'red2')
            b.box(x,y,1.088,.262,.263,.027,'gold')
            b.box(x,y,1.115,.251,.248,.033,'red3')
            b.sphere((x,y,1.169),.026,'brass',9,5)
        b.make('交泰殿 · 宝盝及几案',c,m=m@T(s*1.767,-1.727,.038))
