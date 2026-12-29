import numpy as np
from job import *
from scipy.ndimage import distance_transform_edt
H=np.load('heightcheck.npy')
N=np.load('names.npy');names=read('surface')
plan=[]
t=np.load('flight.npy')
for j,(nm,x,y,z,h) in enumerate(read('locs')):
    d=H[j]
    i,jj=np.indices(d.shape)
    r=np.hypot(i-28,jj-28)*.42
    allowed=(d>.3)&(d<2.04)
    clear=distance_transform_edt(np.pad(allowed,1))[1:-1,1:-1]*.42
    d0=distance_transform_edt(np.pad(d<6.46,1))[1:-1,1:-1]*.42
    d1=distance_transform_edt(np.pad(d<8.01,1))[1:-1,1:-1]*.42
    fcost=r+.29*r**1.28+22*np.maximum(0,1.73-clear)+3*np.maximum(0,3.07-d0)+4.1*np.maximum(0,4.83-d1)
    if j>=24:fcost+=.6*np.maximum(0,4.01-d0)
    if j==13:fcost+=15*np.maximum(0,(i-26)*.42)
    if j in [8,9,10,11]:
        fcost+=np.maximum(0,6.17-abs(x+(jj-28)*.42-120.75))*31
    b,a=np.unravel_index(fcost.argmin(),fcost.shape)
    xx,yy=x+(a-28)*.42,y+(b-28)*.42
    rr=d[b,a];sc=min(1,max(.47,min(d1[b,a]/4.6,d0[b,a]/3.13)))
    if j==13:sc=.858
    if j==12:sc=.77
    if clear[b,a]<1.72 or rr>2.05 or abs(xx-120.75)<4.9 and yy>206:sc=0
    if j in (30,31,33,35,37):sc=0
    plan.append([*map(lambda a:round(float(a),4),(x,y,xx,yy,rr,sc))])
    print(j,'(%6.2f %6.2f)'%(xx,yy),'%.2f'%sc,round(d0[b,a],1),round(d1[b,a],1),names[N[j,b,a]])
store('plantplan',plan)
