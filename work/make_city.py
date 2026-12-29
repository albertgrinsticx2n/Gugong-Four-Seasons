import sys,os,re,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from architecture import *
asset=Asset(6)
sites=read('sites')
report=[];cache={}
def build(w,d,h,n,style,q,double,gate,open_,grey,high,green,mat,c,lab):
    key=(round(w,3),round(d,3),round(h,3),n,style,q,double,gate,open_,grey,high,green)
    if key not in cache:
        B=Builder()
        total=hall(B,w,d,h,n,style,q,double,gate,open_,grey,high,green)
        cache[key]=(B.make(lab),total)
    m,t=cache[key]
    o=place(m,c,mat);o.name=lab
    o['控制面阔及进深']=[w,d]
    o['屋顶']='重檐' if double else '单檐'
    o['形制']={'gage':'硬山','hip':'庑殿','xie':'歇山','peak':'攒尖','gable':'硬山','hard':'硬山'}[style]
    o['通面阔间数']=n
    o['性质']='台基原位 · 上部类型推演'
    return o,t
zones=collections.Counter()
for k,v in sites.items():
    i=int(k);x=v['x'];y=v['y'];z=v['z']+.043
    nm=v['name'];foot=v['foot']
    if 79<=i<=136 or i in (57,58,59,310,1):continue
    u=round(foot[3]-foot[0],3);w=round(foot[4]-foot[1],3)
    # long edge usually parallel to the front unless it is a passage building
    rot=(pi/2 if x<0 else -pi/2) if u<w else 0.
    if rot:u,w=w,u
    if i in (76,68,311):rot=0
    label='%03d  '%i+nm
    g=asset.group(v['district'][:2],v['district'][2:].strip())
    important=i in (2,5,11,12,13,14,17,20,26,27,28,29,32,53,54,55,56,60,61,70,78,177,183,184,196,200,208,254,256,263,284,287,289,290,333,341,347,385)
    grey=bool(re.search('房|库|仓|务府',nm)) and i>68 and not '长房' in nm
    gate=('门' in nm or nm=='顺贞门')and '房' not in nm
    porch=bool('亭基' in nm or '御景亭' in nm or nm in ['临溪亭','箭亭'])
    high=i in (11,26,347,263)
    double=i in [11,26,53,54,55,60,196,200,290,347,263]
    green=i==347
    if i<32 or i in (32,53,54,55,56,60,70):q=2 if important else 1
    else:q=1 if important or gate or x*x<115**2 or i in (42,52) else 0
    if i in (11,26):q=2
    if i in (2,5,17,20):q=2
    if x*x>150**2 and i not in (290,347,333,341) and not gate:q=0
    if '廊' in nm or '庑' in nm:kind='gable'
    elif porch:kind='peak'
    elif gate or high or important:kind='xie'
    elif u>21 or w<7:kind='gable'
    else:kind='xie' if w>10.6 else 'gable'
    A=u-min(2.28,u*.09);D=w-min(2.36,w*.16)
    H=clamp(2.76+D*.245,3.85,7.56)
    n=max(1,round(A/3.62))
    if n%2==0:n+=1
    n=clamp(n,1,41)
    if porch:n=3
    if gate and u<11:n=1 if u<6.8 else 3
    if gate and 16<=u<23:n=5
    spec={2:(17.8,9.3,5.64,5,'xie'),17:(17.8,9.3,5.64,5,'xie'),
        5:(24.9,12.5,6.43,5,'xie'),20:(24.9,12.5,6.43,5,'xie'),
        11:(36.9,16.8,7.85,9,'xie'),26:(36.9,16.8,7.85,9,'xie'),
        12:(22.8,13.7,6.3,5,'xie'),27:(22.8,13.7,6.3,5,'xie'),
        32:(26.5,11.2,6.55,5,'xie'),53:(49.7,24.4,8.54,9,'hip'),
        54:(16.5,16.5,6.61,3,'peak'),55:(49.7,21.7,7.9,9,'hip'),56:(19.2,6.43,5.43,3,'xie'),60:(20.6,13.47,6.8,5,'hip'),
        70:(6.24,6.24,4.79,3,'peak'),177:(38.3,11.1,5.45,3,'xie'),
        290:(43.5,21.3,8.0,9,'hip'),347:(31.4,13.2,6.85,6,'xie'),385:(35.8,11.2,5.65,9,'xie')}
    if i in spec:A,D,H,n,kind=spec[i]
    if i in (30,15):kind='hip'
    if i in (3,4,18,19):n=5
    if i in (53,54,55,32,56,60):rot=0
    if i==70:x=(v['b'][0]+v['b'][3])/2;y=(v['b'][1]+v['b'][4])/2
    if 277<=i<=283:kind=('xie' if u>18 else 'peak')
    if i in (53,55,54):z+=.006
    m=T(x,y,z)@R(rot)
    o,height=build(A,D,H,n,kind,q,double,gate,porch,grey,high,green,m,g,label)
    report.append([i,nm,x,y,z,round(A,2),round(D,2),n,kind,double])
    zones[str(v['district'][:2])]+=1
    if i in (32,53,54,55,56):
        h=Builder()
        sw=foot[3]-foot[0];sd=foot[4]-foot[1]
        for sign in [-1,1]:
            parapet(h,(sign*(sw*.5-.31),-sd*.5+.4),(sign*(sw*.5-.31),sd*.5-.4),0,.82,1.85)
            if i!=54:
                for j in [-1,1]:
                    a=sw*.5-.31; b=sw*.365
                    parapet(h,(sign*b,j*(sd*.5-.35)),(sign*a,j*(sd*.5-.35)),0,.77,1.85)
        h.make(nm+' · 白石栏楯',g,m=m)
    if i%50==0:print('Geometry',i,flush=True)
g=asset.group('01','神武门与东西华门')
for name,x,y,z,w,d,h,N,rot in [('神武门',0,475,13.04,37.5,15.65,7.95,5,pi),
    ('东华门',371,-340,10.697,30.8,14.68,7.42,5,pi/2),('西华门',-371,-340,10.697,30.8,14.68,7.42,5,-pi/2)]:
    o,height=build(w,d,h,N,'hip',2,True,False,False,False,False,False,T(x,y,z)@R(rot),g,name+' · 重檐门楼')
g=asset.group('02','四隅角楼 · 交叉抱厦')
b=Builder()
hall(b,14.4,14.4,4.95,3,'peak',2,True,False,False,False)
for r in range(4):
    m=R(pi*.5*r)
    q=Builder()
    for x in (-3.3,3.3):
        pillar(q,x,-8.89,0,4.82,.22,2)
    beam(q,0,-8.89,3.34,6.6,.58,.84,2)
    shan(q,0,-8.61,.08,6.6,3.51,1)
    roof(q,4.4,3.21,5.48,2.49,'xie',q=2,lift=.61)
    m2=R(pi*.5*r)@T(0,-7.09,0)
    # architectural projection on four sides
    a=b.verts([tuple((m2 if v[2]>4.89 else m)@V(v))for v in q.p]);rev=list(q.order)
    for f,k,s in zip(q.f,q.mat,q.sm):b.face(tuple(j+a for j in f),rev[k],s)
roof(b,6.77,4.6,9.44,3.33,'xie',q=2,lift=.91)
q=Builder()
roof(q,6.77,4.6,9.448,3.325,'xie',q=2,lift=.902)
a=b.verts([(-v[1],v[0],v[2]) for v in q.p]);rev=list(q.order)
for f,k,s in zip(q.f,q.mat,q.sm):b.face(tuple(j+a for j in f),rev[k],s)
b.lathe(0,0,[(12.86,.55),(13.22,.37),(13.5,.44),(13.94,.14),(14.44,.0)],'gold',16)
me=b.make('角楼交叉屋面 · 类型推演')
for x in [-367,367]:
    for y in [-471,471]:
        ob=place(me,g,T(x,y,10.53 if y<0 else 12.25));ob.name=('西'if x<0 else '东')+('北' if y>0 else '南')+'角楼'
store('built',report)
print('sites',len(report),zones,flush=True)
asset.save()
