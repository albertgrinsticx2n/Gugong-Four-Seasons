"""Check only existing renders. Compare interrupted runs on one camera with their immediate neighbours."""
from production import *
import re,csv
os.environ['OPENBLAS_NUM_THREADS']='1'
import cv2
import numpy as np
cv2.setNumThreads(1)
def points(end):
    # A new audit writes its own pipeline log even when it renders no frames.
    # Retain all published restart points alongside any later local renders.
    sources=(ROOT/'checks'/'production_ranges.txt', ROOT/'logs'/'pipeline.txt')
    lines='\n'.join(p.read_text(encoding='utf8') for p in sources if p.is_file())
    return sorted(set((int(first),int(j)) for j,first in re.findall(r'开始 expose (\d+) raw 1920 \d+ (\d+) \d+',lines) if bounds(int(j))[0]<int(first) and int(first)+6<=end))
def measured(i):
    values=[]
    last=None
    for k in range(i-7,i+7):
        img=cv2.imdecode(np.fromfile(pathfn(k),dtype=np.uint8),cv2.IMREAD_COLOR)
        assert img.shape==(1080,1920,3),k
        g=cv2.resize(cv2.cvtColor(img,cv2.COLOR_BGR2GRAY),(192,108),interpolation=cv2.INTER_AREA)
        if last is not None:
            values.append(float(cv2.absdiff(last,g).mean()))
        last=g
    return stats(values)
def stats(v):
    assert len(v)==13 and v[6]>0
    x=np.asarray(v[:6]+v[7:])
    return dict(delta=round(v[6],4),median=round(float(np.median(x)),4),lo=round(float(x.min()),4),hi=round(float(x.max()),4))
def verify(n=6960,master=False):
    lst=points(n);res=[]
    if master:
        with (ROOT/'checks'/'publish.csv').open('r',encoding='utf-8-sig',newline='') as f:
            data={int(row['帧号']):float(row['缩略图差值']) for row in csv.DictReader(f)}
        assert len(data)==6960 and n==6960
    for i,j in lst:
        x=dict(frame=i,shot=j,raw=measured(i))
        if master:x['mp4']=stats([data[k]for k in range(i-6,i+7)])
        res.append(x)
        print(i,NAMES[j],x,flush=True)
    if master:store('checks/resume_summary',res)
    return res
if __name__=='__main__':
    if len(sys.argv)==1:verify(master=True)
    else:verify(int(sys.argv[1]))
