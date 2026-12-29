from architecture import *
def decorate(g):
    # Use the original carpentry, polychrome and perforated casements, each as a single shared mesh.
    data={o[0]:o[3] for o in read('obs2')}
    names=['南02 大小额枋及雀替','南02 平身科01','隔扇窗 01-02']
    with bpy.data.libraries.load(str(ROOT/'cleanlibs'/libpath(2).name),link=True)as(src,dst):
        for n in names:assert n in src.objects,n
        dst.objects=names[:]
    if not all(dst.objects):raise ValueError('构件')
    refs=dst.objects
    M=[]
    for o,n in zip(refs,names):
        a=np.array(data[n]);wt=a[3:]-a[:3];origin=(a[:3]+a[3:])/2+np.asarray(OFF[2])
        M.append(S(*list(1/wt))@T(*list(-origin))@o.matrix_basis)
    def component(c,i,m,x,y,z,w,d,h,name):
        ob=place(refs[i],c,m@T(x,y,z)@S(w,d,h)@M[i])
        ob.name=name
    c=g['G02']
    e=Builder()
    # Painted rafter ends, support blocks and gilded nailheads on the eaves
    for x in np.linspace(-8.88,8.88,69):
        e.tube((x,-7.99,6.476),(x,-9.069,6.558),.088,'teal',8)
        e.tube((x,-8.911,6.54),(x,-9.071,6.558),.082,'blue',8)
        e.tube((x,-9.064,6.557),(x,-9.081,6.558),.046,'gold',8)
        e.tube((x,-9.072,6.558),(x,-9.085,6.558),.021,'red',6)
    for dx in (-7.99,-7.99/3,7.99/3):
        e.box(dx+7.99/3,-8.027,5.985,15.98/3,.34,.096,'teal')
        e.box(dx+7.99/3,-8.034,6.004,15.98/3,.359,.034,'gold')
        for i in range(6):
            x=dx+i*15.98/18
            e.box(x,-8.187,5.904,.176,.289,.109,'darkblue')
            e.box(x,-8.191,5.921,.203,.302,.029,'mint')
    frame=e.make('阙亭 · 飞椽与檐垫')
    for sx in (-1,1):
        for yy in (-475.55,-552.5):
            for k in (0,1,2,3):
                m=T(sx*65.41,yy,12.608)@R(pi/2*k)
                place(frame,c,m)
                for j in (-1,0,1):
                    x=j*15.98/3
                    component(c,0,m,x,-8.121,5.372,4.987,.424,1.359,'阙亭 · 和玺彩画及雀替')
                    for r in (-2.5,-1.5,-.5,.5,1.5,2.5):
                        component(c,1,m,x+r*15.98/18,-8.299,6.229,.677,1.373,.723,'阙亭 · 平身科')
                    if k%2==0:
                        for r in (-2.5,-1.5,-.5,.5,1.5,2.5):
                            component(c,2,m,x+r*.879,-6.148,3.438,.867,.221,3.276,'阙亭 · 槅心')
                    elif yy<-510:
                        for r in (-1.5,-.5,.5,1.5):
                            component(c,2,m,x+r*1.158,-7.832,3.115,1.149,.24,3.517,'阙亭 · 山面槅心')
                # Repeating upper eave
                upper=15.98*(1-2*.162)
                n=3 if k%2==0 else 2
                for j in range(n):
                    mid=(j-(n-1)*.5)*upper/n
                    component(c,0,m,mid,-upper/2-.128,9.189,upper/n-.24,.418,1.289,'阙亭 · 上檐彩画')
    # Eaves of the flanking pavilions
    for sx in (-1,1):
        for k in (0,1):
            m=T(sx*65.41,-514,12.09)@R(-sx*pi/2+k*pi)
            for j in range(13):
                x=(j-6)*59.84/13
                component(c,0,m,x,-5.441,4.255,4.304,.365,1.07,'雁翅楼 · 彩画')
                for r in (-1.5,-.5,.5,1.5):
                    component(c,1,m,x+r*.947,-5.554,4.893,.611,1.066,.568,'雁翅楼 · 斗栱')


    xs=[1.107*x for x in (-20.15,-14.5,-8.9,-3.4,3.4,8.9,14.5,20.15)]
    for k in range(2):
        m=T(0,-296,3.82482)@R(pi*k)
        for a,d in zip(xs,xs[1:]):
            w=d-a;x=(d+a)/2
            component(g['G03'],0,m,x,-8.28*1.016-.154,5.548,w-.317,.439,1.824,'太和门 · 檐下和玺')
            component(g['G03'],0,m,x,-.168,5.964,w-.34,.414,1.538,'太和门 · 朱扉门楣')
