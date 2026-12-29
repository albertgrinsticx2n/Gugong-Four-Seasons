"""Decode complete release at native timebase, measure continuity, and write frame-by-frame evidence for editorial review."""
import os,sys,math,hashlib,csv,json
os.environ['OPENBLAS_NUM_THREADS']='1'
from deliver import *
import cv2
cv2.setNumThreads(2)
def rowstats(idx,img,previous):
    m=cv2.mean(img)
    mean=sum(m[:3])/3
    lum=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)
    h,w=lum.shape
    low=cv2.resize(lum,(192,108),interpolation=cv2.INTER_AREA)
    stats=[idx,round((idx-1)/60,6),round(mean,3),round(lum.std(),3),round(float((lum<2).mean()),6),round(float((lum>252).mean()),6)]
    if previous is None:
        stats.extend([0.,0.,0.])
    else:
        p,prev=previous
        d=cv2.absdiff(lum,p)
        stats.extend([round(float(d.mean()),3),round(float(np.mean(d>54)),6),round(float(cv2.absdiff(prev,low).mean()),3)])
    return stats,(lum,low)
def inspect(inp,tag,expected,fullcheck=True):
    rows=[];prev=None
    with av.open(str(inp))as c:
        v=c.streams.video[0]
        assert v.average_rate==60 and v.frames==expected and v.start_time==0
        v.codec_context.thread_count=4
        last=None;stale=[]
        for i,f in enumerate(c.decode(v),1):
            assert abs(float(f.pts*f.time_base)-(i-1)/60)<.00001 and (f.width,f.height)==(1920,1080)
            if f.is_corrupt:raise ValueError(f.pts)
            if i%600==0:print('影片回读',i,flush=True)
            if fullcheck:
                sm=f.reformat(width=480,height=270,format='bgr24',src_colorspace='ITU709').to_ndarray()
                stats,prev=rowstats(i,sm,prev);rows.append(stats)
                if last is not None and not stats[-1]:stale.append(i)
                last=stats
        assert i==expected,(i,expected)
    if fullcheck:
        with (ROOT/'checks'/(tag+'.csv')).open('w',encoding='utf-8-sig',newline='')as fp:
            wr=csv.writer(fp);wr.writerow(['帧号','秒','平均亮度','灰度标准差','黑像素比例','白像素比例','相邻差值','强变化比例','缩略图差值']);wr.writerows(rows)
        v=np.asarray(rows)
        assert v[:,2].min()>3. and v[:,3].min()>1.
        assert not stale,stale[:16]
        # Compare motion over a short symmetric time window. Fast turns are reviewed by eye separately.
        d=v[:,8];p=np.pad(d,(6,6),mode='reflect');m=np.median(np.lib.stride_tricks.sliding_window_view(p,13),axis=1)
        rel=(.65+d)/(.65+m)
        report=dict(frames=len(rows),dupes=stale,min_level=round(float(v[:,2].min()),2),max_level=round(float(v[:,2].max()),2),dark=int(v[:,2].argmin()+1),bright=int(v[:,2].argmax()+1),
          peak_changes=[[int(i+1),round(float(d[i]),3),round(float(rel[i]),3)]for i in rel.argsort()[::-1][:12]],
          joins=[[j,bounds(j)[0],float(d[bounds(j)[0]-1]),round(float(rel[bounds(j)[0]-1]),3)]for j in range(1,len(NAMES))if bounds(j)[0]<=expected])
        store('checks/'+tag,report)
        print(report,flush=True)
    with av.open(str(inp))as c:
        if len(c.streams.audio):
            a=c.streams.audio[0]
            count=0;peaks=[];last=0
            for af in c.decode(a):
                ts=float(af.pts*af.time_base)
                assert abs(ts-count/48000)<1.e-5
                count+=af.samples
                signal=af.to_ndarray()
                assert np.all(np.isfinite(signal))
                peaks.append(float(np.max(np.abs(signal))))
            assert abs(count-expected*800)<=1024,(count,expected*800)
            assert max(peaks)<1.0, max(peaks)
            print('解码音频',count,round(20*math.log10(max(peaks)),3),flush=True)
def samples(inp,indices,scale=720,tag='pub'):
    root=ROOT/'footage'/tag;root.mkdir(exist_ok=True)
    with av.open(str(inp))as c:
        v=c.streams.video[0];v.codec_context.thread_count=3
        old=0;out=set();reader=c.decode(v)
        for f in sorted(set(indices)):
            if f<=0 or f>v.frames:continue
            if old+168<f or f<=old:
                reader.close()
                c.seek(int((f-1)/60/v.time_base),stream=v,backward=True,any_frame=False)
                reader=c.decode(v)
            for frame in reader:
                k=round(float(frame.pts*frame.time_base)*60)+1
                if k==f:
                    img=frame.reformat(width=scale,height=round(scale*9/16),format='bgr24',src_colorspace='ITU709').to_ndarray()
                    cv2.imencode('.jpg',img,[cv2.IMWRITE_JPEG_QUALITY,96])[1].tofile(root/('f%05d.jpg'%f))
                    out.add(f)
                if k>=f:old=k;break
    assert len(out)==len(set(indices)),sorted(set(indices)-out)
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='short':
        inspect(LAB/'mix_1.mp4','short',24)
        samples(LAB/'mix_1.mp4',list(range(1,25)),448,'quick')
    elif len(sys.argv)>1 and sys.argv[1]=='view':
        samples(FILM,[int(f)for f in sys.argv[2:]],800)
    else:
        inspect(FILM,'publish',6960)
        inspect(SILENT,'silent',6960,False)
        samples(FILM, list(range(1,6961,60))+[6960],624,'pub')
