"""Regenerate a browser-native companion player from the model footprint and the exact flight track."""
import json, math, sys, csv,os
from pathlib import Path
import numpy as np
from shotdefs import *
from deliver import FILM,SILENT
from collections import Counter
def river():
    a=np.load(ROOT/'checks'/'river-vertices.npy')
    fs=read('checks/river-faces')
    edges=Counter()
    for f in fs:
        if min(a[f,2])< -1.8:continue
        points=a[f,:2]
        if abs(float(np.linalg.det(np.c_[points[:3],np.ones(3)])))<.0001:continue
        for p,q in zip(f,f[1:]+[f[0]]):edges[tuple(sorted((p,q)))]+=1
    paths=[]
    remaining=set(k for k,v in edges.items()if v==1)
    graph={}
    for u,v in remaining:
        graph.setdefault(u,[]).append(v)
        graph.setdefault(v,[]).append(u)
    while remaining:
        i,j=min(remaining);chain=[i,j]
        remaining.remove((i,j))
        while j!=i:
            rec=next((k for k in graph.get(j,[]) if tuple(sorted((k,j)))in remaining),None)
            if rec==None:break
            remaining.discard(tuple(sorted((rec,j))))
            chain.append(rec);j=rec
        if len(chain)>2:paths.append('M'+' '.join(f'{a[j,0]:.2f},{-a[j,1]:.2f}'for j in chain)+'Z')
    return ''.join(paths)
def diagram():
    site=read('sites')
    roofs=[]
    for k,row in site.items():
        if int(k) in (57,58,59,310):continue
        xa,ya,z,xb,yb,w=row['foot'];cx=(xa+xb)*.5;cy=(ya+yb)*.5
        roofs.append([cx,cy,xb-xa,yb-ya,1 if abs(cx)<9 or 79<=int(k)<=136 else 0])
    roofs+=[[0,-91,63.5,35.5,2],[0,-28,22.,22.,2],[0,33,48.3,24.1,2],[0,-475.5,61.,24.9,2],[0,475,37.5,15.65,1]]
    for s in (-1,1):
        roofs.extend([[371*s,-340,14.68,30.8,1],[43*s,-475,9.7,9.7,1],[65*s,-515,11.9,61,1]])
        for y in (-475.55,-552.5):roofs.append([65.41*s,y,17,17,1])
        for y in (471,-471):roofs.append([367*s,y,17.8,17.8,1])
    form=[]
    for x,y,w,d,v in roofs:
        w=max(w-1.9,3);d=max(d-1.9,3)
        x1=-w*.5;x2=w*.5;y1=-d*.5;y2=d*.5
        r=max(w,d)*.5-min(w,d)*.42
        if w>=d:a,b,c,e=-r,0.,r,0.
        else:a,b,c,e=0.,-r,0.,r
        path=f'M{a:.2f} {b:.2f}L{c:.2f} {e:.2f}'
        for u,t,f,h in [(x1,y1,a,b),(x2,y2,c,e),(x1,y2,a if w>=d else c,b if w>=d else e),(x2,y1,c if w>=d else a,e if w>=d else b)]:
            path+=f'M{u:.2f} {t:.2f}L{f:.2f} {h:.2f}'
        form.append(f'<g transform="translate({x:.1f} {-y:.1f})" class="r{v}"><rect x="{x1:.2f}" y="{y1:.2f}" width="{w:.2f}" height="{d:.2f}"/><path d="{path}"/></g>')
    return ''.join(form)
def flight():
    a=np.load(ROOT/'flight.npy')[10:6970]
    track=a[:,1:4]
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(track,axis=0),axis=1))]
    proj=np.r_[0,np.cumsum(np.linalg.norm(np.diff(track[:,:2],axis=0),axis=1))]
    arr=np.c_[track[:,0],-track[:,1],track[:,2],a[:,4],a[:,7],d,proj]
    return json.dumps(np.round(arr,3).tolist(),separators=(',',':')), 'M'+' '.join('%.2f,%.2f'%tuple(u[:2])for u in np.vstack((arr[::3],arr[-1])))
def writehtml(test=False):
    html=(ROOT/'player.template').read_text(encoding='utf8')
    data,line=flight()
    repl=dict(PATH_DATA=data,TRACK_LINE=line,ROOF_PLAN=diagram(),WATER_LINE=river(),MOVIE=FILM.name,CLEAN=SILENT.name,POSTER='剧照/暮色·宫墙晚霞.png')
    if test:
        repl.update(MOVIE=(ROOT/'encode'/'mix_1.mp4').as_uri(),POSTER=(ROOT/'study'/'falling-08140.png').as_uri())
    for n,v in repl.items():html=html.replace('@@'+n+'@@',v)
    dst=(ROOT/'checks'/'preview.html' if test else PROJECT/'飞行导览.html')
    dst.write_text(html,encoding='utf8')
    print(dst.stat().st_size,len(repl['WATER_LINE']))
if __name__=='__main__':writehtml('test'in sys.argv)
