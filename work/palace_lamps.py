from filmlight import *
from mathutils import Euler
def silk(red,bright=False):
    key=('silk' if red else 'silkG')+('A'if bright else 'B')
    PALETTE[key]=('大红罗'if red else'宫绢细纱','b12a17' if red else 'e89935',.653,0)
    m=material(key)
    if m.get('已调光'):return m
    m['已调光']=True
    nt=m.node_tree;b=next(u for u in nt.nodes if u.type=='BSDF_PRINCIPLED')
    tex=node(nt,'ShaderNodeTexCoord','灯心',-1330,320)
    pos=node(nt,'ShaderNodeSeparateXYZ','灯笼高度',-1110,442)
    val_input(pos.inputs[0],tex.outputs['Object'])
    a=node(nt,'ShaderNodeMath','光晕',-900,412);a.operation='ABSOLUTE'
    val_input(a.inputs[0],pos.outputs[2])
    col=node(nt,'ShaderNodeValToRGB','透纱',-667,497)
    val_input(col.inputs[0],a.outputs[0])
    el=col.color_ramp.elements
    for i,(f,c)in enumerate([(0,(1.,.136,.013,1.)),(.131,(1.,.059,.004,1.)),(.259,(.807,.017,.003,1.)),(.346,(.306,.002,.001,1.))]if red else[(0,(1.,.538,.127,1)),(.185,(1.,.378,.056,1)),(.319,(.854,.223,.036,1))]):
        e=el[i]if i<2 else el.new(f);e.position=f;e.color=c
    val_input(b.inputs['Emission Color'],col.outputs[0])
    strength=b.inputs['Emission Strength']
    peak=(4.6 if red else 3.85)if not bright else (8.28 if red else 6.57)
    keys(strength,[(0,0.),(77.,0.),(84.3,.036),(88.28,.29*peak),(91.8,.58*peak),(95.4,.79*peak),(102.3,peak),(116.,peak)])
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    return m
def deco(red=True,detailed=True):
    B=Builder()
    n=30 if detailed else 12
    key=silk(red,not detailed)
    if red:
        radii=[(-.313,.217),(-.292,.296),(-.254,.367),(-.168,.434),(-.078,.462),(0,.471),(.078,.462),(.168,.434),(.254,.367),(.292,.296),(.313,.217)]
        B.lathe(0,0,radii,key,n)
        if detailed:
            for i in range(20):
                t=i*pi/10;c,s=cos(t),sin(t)
                B.line([(c*(r+.001),s*(r+.001),z)for z,r in radii],.0047,'tassel' if i%2==0 else 'red2',4)
            for sign in (-1,1):
                for z,r,rd in [(.265,.353,.004),(.275,.334,.003),(.28,.325,.005),(.248,.374,.0025)]:
                    B.line([(r*cos(t),r*sin(t),z*sign) for t in np.linspace(0,2*pi,61)],rd,'lightgold',4)
        for sign in (-1,1):
            B.cyl(0,0,sign*.317-.023,.238,.045,'gold',n)
            B.cyl(0,0,sign*.344-.017,.195,.04,'brass',n)
    else:
        B.lathe(0,0,[(-.291,.271),(.283,.29)],key,6,False)
        for c,s in circle(6):
            B.tube((.272*c,.272*s,-.31),(.292*c,.292*s,.33),.025,'brass',6)
            if detailed:
                for t in (-1,1):
                    x,y=.278*c,.278*s
                    B.line([(x+t*.027*s,y-t*.027*c,-.242),(x+t*.03*s,y-t*.03*c,.236)],.009,'gold',5)
        for s in (-1,1):
            B.cyl(0,0,.271*s-.021,.31,.046,'red3',6)
            B.cyl(0,0,.225*s-.008,.293,.014,'gold',6)
        B.lathe(0,0,[(.311,.411),(.337,.404),(.384,.245),(.52,.071)],['brass','gold','red3'],6,False)
        B.cyl(0,0,-.336,.34,.045,'brass',6)
        B.lathe(0,0,[(-.427,.085),(-.367,.202),(-.336,.32)],'brass',6)
        for s,c in circle(6):
            B.sphere((s*.396,c*.396,.35),(.028,.028,.057),'gold',7,4)
            if detailed:
                B.tube((s*.318,c*.318,-.305),(s*.32,c*.32,-.473),.009,'gold',4)
                B.cyl(s*.32,c*.32,-.64,.026,.182,'tassel',6,.013)
    B.lathe(0,0,[(-.511,.039),(-.471,.049),(-.43,.023),(-.376,.084),(-.344,.048)],'brass',10)
    B.cyl(0,0,-.844,.076,.348,'tassel',9,.038)
    B.cyl(0,0,-.527,.05,.035,'gold',9)
    if detailed:
        for c,s in circle(12):
            B.tube((.081*c,.081*s,-.839+.03*s),(.036*c,.036*s,-.522),.007,'tassel' if s>-.3 else 'gold',4)
    B.tube((0,0,.349 if red else .406),(0,0,1.04),.013,'brass',5)
    return B.make(('绛纱球灯' if red else '六角宫灯')+(' · 近景' if detailed else' · 檐下'))
def lamps(asset):
    rr=deco(True,True);gg=deco(False,True);rl=deco(True,False);gl=deco(False,False)
    cx=asset.group('11','储秀宫与体和殿 · 宫灯')
    axis=asset.group('12','三大殿 · 灯彩')
    courtyards=asset.group('13','长廊与内廷 · 灯彩')
    fore=asset.group('14','外朝 · 朱纱')
    ground=asset.group('15','岁末 · 庭灯')
    arr=[]
    def hang(c,mesh,x,y,z,size,turn=0):
        m=T(x,y,z)@R(turn)@S(size)
        o=place(mesh,c,m)
        if mesh==rr or mesh==gg:
            arr.append([x,y,z,size,mesh==rr])
    for dx in [-10.08,-5.54,-2.145,2.145,5.54,10.08]:
        hang(cx,rr,-96.465+dx,332.03,5.51,.782 if abs(dx)<3 else .714)
    for dx in (-8.08,-4.35,-1.59,1.59,4.35,8.08):
        hang(cx,gg,-96.465+dx,302.61,4.865,.655)
        hang(cx,rr,-96.465+dx,310.83,4.862,.593)
    for sign in (-1,1):
        for i,y in enumerate([318.74,322.45,326.13]):
            hang(cx,gg,-96.465+sign*15.76,y,4.48,.694,pi/2)
    for x0,y0 in [(-149.56,233.8),(-149.56,287.3),(-149.56,337.8),(-96.465,233.8),(-96.465,287.35)]:
        for x in (-9.1,-5.4,-2.11,2.11,5.4,9.1):
            hang(cx,rl,x0+x,y0-5.76,5.4,.721)
    for x0 in (92.25,149.25):
        for y0 in (236.95,288.65,342.1):
            if x0==149.25 and y0<240:continue
            for x in (-8.35,-4.59,-2.21,2.21,4.59,8.35):
                hang(courtyards,rl,x0+x,y0-5.83,5.68,.681)
    for x in [-27.35,-22.3,-17.32,-12.19,-6.93,6.93,12.19,17.32,22.3,27.35]:
        for ys in (-1,1):hang(axis,rr,x,-91+ys*17.67,14.36,1.237)
    for x in [-21.35,-16.33,-10.58,-5.99,5.99,10.58,16.33,21.35]:
        for ys in (-1,1):hang(axis,rr,x,33+ys*13.21,13.94,1.001)
    for sign in (-1,1):
        for x in [-5.58,5.58]:hang(axis,gg,x,-28+sign*11.08,13.8,.92)
        for x in [-22.27,-17.22,-12.14,-7.03,7.03,12.14,17.22,22.27]:
            hang(fore,rr,x,-296+sign*11.92,9.981,1.062)
        for x in [-26.3,-20.21,-13.7,-6.6,6.6,13.7,20.21,26.3]:
            hang(fore,rr,x,-475.5+sign*12.95,18.3,1.143)
        for x in np.arange(-550.8,-487.3,4.61):
            if x< -541.9:continue
            hang(fore,rl,59.62*sign,x,16.64,.795)
    # Aisles, palace walls and the forecourts. Keep eaves clear of the central flight.
    sites=read('built')
    for i,n,x,y,z,w,d,bays,kind,double in sites:
        if i not in [2,3,4,5,6,7,8,9,10,11,12,13,15,17,18,19,20,21,22,23,24,25,26,27,28,30,32,33,34,35,36,37,39,42,43,44,45,46,47,49,52,53,54,55,56,60,61,183,184,185,188,189,190,191,192,193,194,196,200,263,290,347]:continue
        hh=max(3.85,min(7.56,2.76+d*.245))
        hh={11:6.91,26:6.91,53:8.54,54:6.61,55:7.9,32:6.55,60:6.8,5:6.43,20:6.43,12:6.3,27:6.3}.get(i,hh)
        key=fore if i<8 or 17<=i<23 else courtyards
        width=d/2+min(hh*.074,.66)
        sc=.74 if hh<5.66 else .958 if hh<7.7 else 1.15
        for a in range(bays):
            if bays>12 and a%2==1:continue
            if ('门'in n or i in (53,54,55,196,200))and a==bays//2:continue
            tx=w*((a+.5)/bays-.5)
            b=readcoords[i]
            rot=(b[3]-b[0]<b[4]-b[1])and i not in (53,54,55,32,56,60)
            if rot:
                xx=x-signum(x)*width; yy=y+tx
            else:xx=x+tx;yy=y-width
            hang(key,gl if bays>10 or i in (2,4,5,17,19,20) else rl,xx,yy,z+hh-sc*1.122,sc)
    # candle-cases on the terraces only for the winter festival
    B=Builder()
    B.box(0,0,-.074,.59,.59,.21,'stone3')
    B.box(0,0,.128,.492,.492,.139,'stone2')
    B.lathe(0,0,[(.253,.276),(.322,.252),(.367,.117),(.415,.171),(.501,.112),(1.356,.08),(1.438,.16),(1.555,.252)],'bronze2',8,False)
    B.cyl(0,0,1.543,.357,.058,'gold',8)
    B.cyl(0,0,1.591,.316,.72,silk(False,True),8)
    for c,d in circle(8):B.cyl(c*.316,d*.316,1.574,.023,.74,'brass',6)
    B.lathe(0,0,[(2.293,.326),(2.336,.461),(2.402,.292),(2.614,.037)],['brass','brass','bronze2'],8,False)
    B.sphere((0,0,2.617),(.061,.061,.1),'gold',8,4)
    m=B.make('庆夜 · 铜座八角灯')
    def stand(x,y,z,h):
        o=place(m,ground,T(x,y,z)@S(h))
        from breezes import evt
        evt(o,71.,117.)
    for x,y,z,h,kind in read('standpoints'):
        stand(x,y,z+.009,h)
    store('hero_lamps',arr)
def signum(x):return -1 if x<0 else 1
readcoords={int(i):v['foot'] for i,v in read('sites').items()}
