"""Compare decoded H.264 to the source PNG at every frame, measure the stereo track, and check the two deliverables."""
import sys, re, os, math, subprocess, hashlib, statistics
from deliver import *
from sourceaudit import sha
def measure(file,tag,n):
    # The very same RGB to 4:2:0 matrix, range, siting and scaling used for the master.
    rf='scale=w=1920:h=1080:flags=lanczos+accurate_rnd+full_chroma_int:in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
    graph=(f'[0:v]{rf},settb=1/60,setpts=N,split=2[r1][r2];'
       f'[1:v]settb=1/60,setpts=N,split=2[l1][l2];'
       f'[l1][r1]ssim=stats_file=checks/{tag}_ssim.txt:shortest=1:repeatlast=0[q];'
       f'[l2][r2]psnr=stats_file=checks/{tag}_psnr.txt:shortest=1:repeatlast=0,blackdetect=d=0.04:pix_th=0.018:pic_th=.999[u];'
       '[1:a]ebur128=peak=true:framelog=verbose[a]')
    label=tag+'-picture-score'
    run_ff(['-xerror','-threads',3,'-f','image2','-framerate',60,'-start_number','1','-t',f'{n/60:.8f}','-i',RAW/'g_%05d.png',
            '-threads',4,'-err_detect','explode','-i',file,'-filter_complex_threads',4,'-filter_complex',graph,
            '-map','[q]','-map','[u]','-map','[a]','-c:v','wrapped_avframe','-fps_mode','passthrough','-f','null','-'],label)
    log=(LOG/(label+'.log')).read_text(encoding='utf8',errors='replace')
    if 'black_start:'in log:raise RuntimeError('检测到近黑画面')
    def parse(path,field):
        txt=(ROOT/'checks'/path).read_text(encoding='utf8')
        vals=[(int(m[1]),float(m[2])) for m in re.finditer(r'n:\s*(\d+)\s+[^\n]*?\b'+field+r':\s*([0-9.]+|inf)',txt)]
        assert [a for a,b in vals]==list(range(1,n+1)),(path,len(vals),n)
        assert all(b>0. for a,b in vals)
        return np.array([b for a,b in vals])
    ss=parse(tag+'_ssim.txt','All');ps=parse(tag+'_psnr.txt','psnr_avg')
    def last(pattern):return float(re.findall(pattern,log)[-1])
    report=dict(frames=n,mean_ssim=round(float(ss.mean()),6),min_ssim=float(ss.min()),
       percent01_ssim=round(float(np.percentile(ss,1)),6),min_ssim_frame=int(ss.argmin()+1),
       mean_psnr_db=last(r'PSNR y:[^\r\n]+?average:([\d.]+)'),min_psnr_db=float(ps.min()),
       min_psnr_frame=int(ps.argmin()+1),integrated_lufs=last(r'I:\s*(-?[\d.]+) LUFS'),
       range_lu=last(r'LRA:\s*([\d.]+) LU'),true_peak_dbtp=last(r'Peak:\s*([\d.-]+) dBFS'),
       black_segments=0)
    print('对照及电平',report,flush=True)
    assert report['true_peak_dbtp']<0. and -55.<report['integrated_lufs']<-6.
    assert np.isfinite(ss).all()
    store('checks/'+tag+'_metrics',report)
    return report
def decodetest(path,label):
    # Independent decoder pass on every picture packet in the clean copy, with errors fatal.
    log=LOG/(label+'.log')
    with log.open('wb')as fp:
        proc=subprocess.run([FF,'-hide_banner','-nostdin','-threads','4','-v','error','-xerror','-err_detect','explode','-i',str(path),'-map','0:v:0','-c:v','wrapped_avframe','-f','null','-'],stdin=subprocess.DEVNULL,stdout=fp,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    assert not proc.returncode and not log.read_bytes().strip(),log.read_text(encoding='utf8',errors='replace')[-500:]
def full():
    assert read('checks/publish')['frames']==6960 and read('checks/png_proof')['scanned']==6960
    r=[]
    for f,snd in ((FILM,True),(SILENT,False)):
        x=check(f,6960,snd,True)
        assert x['bt_matrix']==x['bt_primaries']==x['bt_transfer']==1
        with av.open(str(f))as c:
            v=c.streams.video[0]
            assert 'High' in v.codec_context.profile,v.codec_context.profile
            assert v.sample_aspect_ratio==1
            if snd:assert c.streams.audio[0].start_time==0
            dts=[];pts=[]
            for packet in c.demux(v):
                if not packet.size:continue
                dts.append(packet.dts);pts.append(packet.pts)
            assert len(dts)==6960 and all(b-a==1000 for a,b in zip(dts,dts[1:]))
            assert sorted(pts)==list(range(0,6960000,1000))
        with f.open('rb')as fd:
            head=fd.read(3*1024**2)
            assert head.index(b'moov')<head.index(b'mdat')
        if snd:
            with av.open(str(f)) as c:
                v=c.streams.video[0];v.codec_context.thread_count=4
                for frame_count,picture in enumerate(c.decode(v),1):
                    assert not picture.interlaced_frame and not picture.is_corrupt,frame_count
                    assert picture.pts==(frame_count-1)*1000,picture.pts
                assert frame_count==6960
        x.update(sha256=sha(f),video_packets=len(dts),progressive=True,fast_start=True)
        r.append(x)
    assert r[0]['elementary_stream_sha256']==r[1]['elementary_stream_sha256']
    m=measure(FILM,'master',6960)
    decodetest(SILENT,'full_silent_decode')
    store('checks/endcheck',dict(versions=r,quality=m))
    print('完成回读验证',flush=True)
if __name__=='__main__':
    if len(sys.argv)>1:measure(LAB/'宫阙四时_午门_1080p60.mp4','gate',726)
    else:full()
