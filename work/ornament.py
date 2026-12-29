from runtime import chinese_font
from architecture import *
def plaque(c,name,center,w,h,angle=0,vert=True):
    b=Builder()
    mat=T(*center)@R(angle)
    b.cube((0,.03,0),(w+.09,.245,h+.09),'red2')
    b.cube((0,-.11,0),(w,.13,h),'gold')
    b.cube((0,-.18,0),(w-.15,.06,h-.15),'darkblue')
    for s in [-1,1]:
        for axis in [0,1]:
            a=(w if axis==0 else h)/2
            l=h if axis==0 else w
            for sep,r,key in [(.03,.075,'brass'),(.083,.024,'lightgold'),(.143,.022,'gold'),(.215,.023,'gold')]:
                p=(s*(a-sep),-.239,0) if axis==0 else(0,-.239,s*(a-sep))
                d=(r,.045,l-.09) if axis==0 else(l-.09,.045,r)
                b.cube(p,d,key)
            for j in range(1,round(l/.21)):
                v=l*(j/round(l/.21)-.5)
                p=(s*(a-.18),-.241,v) if not axis else (v,-.241,s*(a-.18))
                b.sphere(p,(.035,.028,.043),'gold',6,4)
        for j in (1,-1):
            x=s*(w/2-.26);z=j*(h/2-.26)
            b.line([(x+.23*s,-.247,z-.13*j),(x-.135*s,-.247,z-.13*j),(x-.135*s,-.247,z+.21*j)],.018,'gold',5)
    for s in [-1,1]:b.box(s*w*.352,.131,h*.49,.075,.08,.53,'brass')
    b.make(name+' · 透雕金边匾',c,m=mat)
    font=bpy.data.fonts.get('STKaiti') or bpy.data.fonts.load(chinese_font(),check_existing=True)
    letter=min((w-.6)/(1 if vert else len(name)),(h-.44)/(len(name)if vert else 1))
    # convert to relief meshes so no installation of an external font is required
    for j,s in enumerate(name):
        cx=0 if vert else (len(name)*.5-j-.5)*letter
        cz=(len(name)*.5-j-.5)*letter if vert else 0
        if s=='門':
            # no raised hook on the last vertical stroke
            q=Builder()
            def stroke(x1,z1,x2,z2,r=.034):
                p=((x1-.47),-.01,z1-.51);e=(x2-.47,-.01,z2-.51)
                q.tube(p,e,r,'lightgold',9,r*.87);q.sphere(p,r,'lightgold',8,4)
            for x in [.115,.573]:
                stroke(x,.872,x,.46 if x>.2 else .061,.039)
                stroke(x,.858,x+.274,.872,.032)
                stroke(x+.274,.873,x+.274,.461 if x<.2 else .064,.04)
                stroke(x,.674,x+.274,.691,.027)
                stroke(x,.488,x+.274,.50,.032)
            q.make('门额 · 門',c,m=mat@T(cx,-.24,cz)@S(letter));continue
        cu=bpy.data.curves.new('字模','FONT');cu.font=font;cu.body=s;cu.align_x='CENTER';cu.align_y='CENTER';cu.size=1;cu.extrude=.022;cu.bevel_depth=.004;cu.bevel_resolution=2;cu.resolution_u=7
        obj=bpy.data.objects.new('字',cu);c.objects.link(obj)
        bpy.context.view_layer.update()
        mesh=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        if len(mesh.vertices)==0:raise ValueError('missing glyph '+s)
        pts=[v.co.copy()for v in mesh.vertices];mid=V([(min(a)+max(a))/2 for a in zip(*pts)])
        dx=max(a.x for a in pts)-min(a.x for a in pts);dy=max(a.y for a in pts)-min(a.y for a in pts)
        f=letter*.87/max(dx,dy);mesh.transform(T(-mid.x,-mid.y,0));mesh.materials.append(material('lightgold'));mesh.name='榜书 · '+s+' · 铸金'
        a=place(mesh,c,mat@T(cx,-.245,cz)@Matrix.Rotation(pi*.5,4,'X')@S(f,f,1))
        bpy.data.objects.remove(obj,do_unlink=True)
def lion(b,sex=1):
    # Cast Imperial guardian model. Front is local -Y. A male with silk ball and a female with cub, on carved limestone pedestals.
    for z,w,d,h,k in [(0,2.47,3.25,.13,'stone2'),(.13,2.41,3.18,.13,'stone'),(.26,2.31,3.07,.1,'stone3'),(.36,2.11,2.89,.14,'stone'),(.50,1.91,2.64,.69,'stone2'),(1.19,2.06,2.8,.09,'stone'),(1.28,2.28,3.00,.13,'stone3'),(1.41,2.39,3.14,.15,'stone'),(1.56,2.14,2.83,.12,'bronze2'),(1.68,1.96,2.70,.114,'bronze3')]:
        b.box(0,0,z,w,d,h,k)
    for j in range(4):
        b.shift(R(j*pi*.5));w,d=(1.91,2.64)if j%2==0 else(2.64,1.91)
        for x in [-1,1]:
            b.box(x*(w*.5-.062),-d/2,.52,.127,.122,.651,'stone')
        b.box(0,-d*.5,.57,w-.25,.064,.588,'stone')
        b.box(0,-d*.5-.02,.64,w-.39,.06,.43,'stone3')
        b.line([((w-.43)*(i/48-.5),-d*.5-.047,.86+.135*sin(i/48*6*pi)) for i in range(49)],.031,'stone',6)
        for x in [-.3,0,.3]:
            b.sphere((w*x,-d/2-.06,.855),(.133,.037,.091),'stone',10,6)
        for x in range(11):b.sphere(((w+.014)*(x/10-.5),-d/2-.112,1.339),(.079,.067,.069),'stone',8,4)
        b.reset()
    metal='bronze';dk='bronze3';gleam='brass'
    def l(p,r,k=metal,n=20,m=12):b.sphere(p,r,k,n,m)
    l((0,.35,2.36),(.73,.84,.59))
    l((0,.14,2.76),(.63,.74,.80))
    l((0,-.125,3.19),(.73,.651,.632))
    for s in [-1,1]:
        l((s*.516,.617,2.285),(.354,.607,.489))
        l((s*.615,.01,1.98),(.24,.44,.18))
        l((s*.735,.545,2.22),(.157,.466,.21))
        l((s*.46,-.24,2.96),(.29,.38,.492))
        lifted=s==sex
        p=(s*.469,-.736,2.509 if lifted else 1.936)
        b.line([(s*.415,-.31,3.19),(s*.493,-.31,2.88),(s*.499,-.457,2.64),(p[0],-.655,p[2]+.11),p],.214,metal,15,[.278,.274,.245,.165,.195])
        l(p,(.251,.323,.185))
        for t in (-1.5,-.5,.5,1.5):
            l((p[0]+t*.107,p[1]-.211,p[2]-.043),(.076,.138,.088),metal,11,7)
            l((p[0]+t*.107,p[1]-.302,p[2]-.078),(.032,.067,.04),gleam,9,5)
        for j in range(3):
            b.line([(s*.664,-.11,3.08-j*.112),(s*.76,-.244,2.99-j*.108),(s*.775,-.47,2.89-j*.104),(s*.81,-.37,2.735-j*.108)],.043,gleam,7,[.042,.064,.052,.011])
    # mane bands and breast bell
    for a in (-.095,0,.095):
        b.line([(.725*sin(t*pi/40),.695*cos(t*pi/40)-.084,3.212+.30*cos(t*pi/40)+a)for t in range(81)],.04 if a else .078,dk if a else gleam,9)
    l((0,-.866,2.736),(.174,.14,.163),gleam)
    b.lathe(0,-.86,[(2.64,.144),(2.753,.157),(2.821,.084),(2.88,.069)],metal,16)
    l((0,-.88,2.61),.062,gleam)
    # face and high relief brows
    b.shift(T(0,-.371,3.72)@R(-.166*sex))
    l((0,0,0),(.651,.625,.607))
    l((0,-.456,-.13),(.534,.347,.354))
    for s in (-1,1):
        l((s*.53,.0,.4),(.212,.133,.196))
        l((s*.53,-.08,.408),(.151,.087,.103),dk)
        l((s*.303,-.561,.094),(.166,.144,.167))
        l((s*.3,-.653,.088),(.117,.085,.125),gleam)
        l((s*.287,-.727,.09),(.057,.024,.074),dk)
        b.line([(s*.064,-.61,.148),(s*.147,-.675,.23),(s*.294,-.684,.291),(s*.442,-.618,.237),(s*.528,-.429,.287)],.065,metal,11,[.029,.078,.081,.053,.018])
        l((s*.191,-.697,-.097),(.247,.16,.135))
        l((s*.451,-.383,-.168),(.135,.234,.209))
        for i in range(3):
            b.line([(s*.19,-.816,-.124-i*.05),(s*.386,-.763,-.127-i*.043),(s*.537,-.578,-.104-i*.049),(s*.608,-.36,-.07-i*.046)],.022,gleam,6)
    l((0,-.738,-.254),(.352,.085,.126),dk)
    l((0,-.741,-.336),(.326,.089,.084),metal)
    l((0,-.76,-.032),(.171,.132,.126),dk)
    for s in (-1,1):
        l((s*.103,-.831,-.057),(.067,.038,.045),gleam,10,6)
        b.tube((s*.216,-.815,-.171),(s*.178,-.835,-.295),.05,gleam,10,.011)
        for j in range(3):
            l(((.024+j*.052)*s,-.823,-.202),(.026,.019,.038),gleam,9,4)
    # curls follow the spheroid, not a billboard
    for lat in range(-5,7):
        a=lat*.23;num=max(6,round(25*cos(a)))
        for j in range(num):
            u=(j+lat*.5)*2*pi/num
            dx,dy,dz=cos(a)*sin(u),cos(a)*cos(u),sin(a)
            if dy<-.28 and dz<.61:continue
            pos=V((dx*.644,dy*.618,dz*.605));normal=V((dx,dy,dz))
            x=V((cos(u),-sin(u),0));y=normal.cross(x)
            l(pos,.096,metal,9,6)
            b.line([pos+normal*(.053+.0034*t)+(x*cos(t*.55)+y*sin(t*.55))*(.085-.00465*t) for t in range(17)],.017,gleam,5)
    b.reset()
    # ball and cub
    if sex>0:
        center=V((.465,-.81,2.103))
        l(center,.338,metal)
        for j in range(6):
            p=pi*j/6
            b.line([center+V((.343*cos(a)*cos(p),.343*cos(a)*sin(p),.343*sin(a)))for a in [k*2*pi/36 for k in range(37)]],.016,gleam,6)
        for j in range(-2,3):
            a=pi*j/6
            b.line([center+V((.343*cos(a)*cos(p),.343*cos(a)*sin(p),.343*sin(a)))for p in [k*2*pi/36 for k in range(37)]],.013,gleam,6)
    else:
        l((-.49,-.747,2.05),(.286,.322,.255))
        l((-.327,-.938,2.166),(.211,.188,.206))
        for j in [-1,1]:
            l((-.327+j*.156,-.941,2.302),.065)
            l((-.327+j*.09,-1.102,2.19),.035,dk)
            l((-.51+j*.191,-.911,1.944),(.078,.179,.094))
    b.line([(.27,1.016,2.193),(.09,1.22,2.388),(-.267,1.296,2.582),(-.467,1.109,2.802),(-.445,.895,2.929)],.098,metal,10)
