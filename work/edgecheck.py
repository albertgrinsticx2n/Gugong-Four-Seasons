from shotdefs import *
import cv2,numpy as np,sys
cv2.setNumThreads(2)
def im(p):
    data=cv2.imdecode(np.fromfile(p,dtype=np.uint8),cv2.IMREAD_COLOR)
    if data is None:raise ValueError(p)
    return data
def test(src,limit=19):
    res=[]
    for j in range(1,len(NAMES)):
        f=bounds(j)[0]
        a,b=[src/('s%02d_%05d.png'%(k,f))for k in [j-1,j]]
        if not a.is_file() or not b.is_file():continue
        A,B=im(a),im(b)
        if A.shape!=B.shape:continue
        shift=cv2.absdiff(A,B)
        d=cv2.absdiff(*[cv2.GaussianBlur(u,(9,9),1.54)for u in (A,B)])
        lum=cv2.cvtColor(d,cv2.COLOR_BGR2GRAY)
        mask=(lum>limit).astype(np.uint8)
        n,lab,stats,cc=cv2.connectedComponentsWithStats(mask,connectivity=8)
        blobs=sorted(stats.tolist()[1:],key=lambda r:-r[-1])[:3]
        data=dict(scene=j,frame=f,mae=round(float(shift.mean()),3),mean_low=round(float(lum.mean()),3),p99=round(float(np.percentile(lum,99)),3),peak=int(lum.max()),count=int(mask.sum()),size=int(lum.size),blobs=blobs)
        print(j,f,data['mae'],data['mean_low'],data['p99'],data['peak'],data['count'],blobs[0] if blobs else '')
        res.append(data)
        diff=cv2.applyColorMap(cv2.convertScaleAbs(lum,alpha=4.),cv2.COLORMAP_INFERNO)
        out=np.hstack([cv2.resize(v,(528,297),interpolation=cv2.INTER_AREA) for v in (A,B,diff)])
        cv2.imencode('.png',out)[1].tofile(src/('edge%02d.png'%j))
    (src/'seams.json').write_text(json.dumps(res,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':test(ROOT/'footage'/(sys.argv[1] if len(sys.argv)>1 else 'edges'))
