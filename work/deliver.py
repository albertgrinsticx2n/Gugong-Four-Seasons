from production import *
import os,sys,re,json,hashlib,datetime
import numpy as np
import av
from runtime import ffmpeg
FF=ffmpeg()
TITLE='宫阙四时'
FILM=PROJECT/(TITLE+'｜1080p60.mp4')
SILENT=PROJECT/(TITLE+'｜无声版.mp4')
SOUND=ROOT/'sound'/'mixfilm.wav'
LAB=ROOT/'encode'
LAB.mkdir(parents=True,exist_ok=True)
def run_ff(args,label):
    log=LOG/(label+'.log')
    cmd=[FF,'-hide_banner','-loglevel','info','-stats_period','8','-nostdin','-y',*[str(v) for v in args]]
    status('编码',label)
    with log.open('wb')as fd:
        result=subprocess.run(cmd,cwd=str(ROOT),stdout=fd,stderr=subprocess.STDOUT,check=False,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    if result.returncode:raise RuntimeError(log.read_text(encoding='utf8',errors='replace')[-1500:])
def meta(title):
    return ['-metadata','title='+title,'-metadata','comment=午门至内廷  ·  60 fps  ·  116 s','-movflags','+faststart+write_colr','-video_track_timescale','60000']
def picture(out,start=1,n=6960,crf=15,preset='slow',threads=8):
    assert start>=1 and n>=1 and start+n-1<=6960
    bad=[i for i in range(start,start+n)if not valid_png(pathfn(i))]
    if bad:raise ValueError([len(bad),bad[:20]])
    vf='scale=w=1920:h=1080:flags=lanczos+accurate_rnd+full_chroma_int:in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
    run_ff(['-threads',min(4,threads),'-f','image2','-framerate','60','-start_number',start,'-i',RAW/'g_%05d.png','-an','-frames:v',n,'-filter_threads',min(4,threads),'-vf',vf,'-c:v','libx264','-threads',threads,'-profile:v','high','-level:v','4.2','-preset',preset,'-tune','film','-crf',crf,'-g',120,'-bf',4,'-maxrate','55M','-bufsize','65M','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',*meta(TITLE+' · 无声版'),out],'encode-'+out.stem)
def add_audio(img,out,n=6960,offset=0.):
    run_ff(['-i',img,'-ss',offset,'-t','%.9f'%(n/60),'-i',SOUND,'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','320k','-ar',48000,'-ac',2,'-metadata:s:a:0','title=原创配乐与环境声','-metadata:s:a:0','language=zxx',*meta(TITLE),out],'mux-'+out.stem)
def check(file,n,audio=False,verify_hash=False):
    with av.open(str(file))as c:
        v=c.streams.video[0]
        a=c.streams.audio[0]if audio else None
        report=dict(file=file.name,video=v.codec_context.name,pix_fmt=v.codec_context.pix_fmt,dimensions=[v.codec_context.width,v.codec_context.height],frames=v.frames,rate=str(v.average_rate),start_time=v.start_time,seconds=float(v.duration*v.time_base),bytes=file.stat().st_size,bt_matrix=int(v.codec_context.colorspace),bt_primaries=int(v.codec_context.color_primaries),bt_transfer=int(v.codec_context.color_trc),video_kbps=round(v.codec_context.bit_rate/1000))
        assert v.frames==n and v.codec_context.width==1920 and v.codec_context.height==1080 and v.average_rate==60 and abs(report['seconds']-n/60)<1e-6
        assert v.codec_context.name=='h264' and v.codec_context.pix_fmt=='yuv420p' and v.start_time==0
        assert len(c.streams.audio)==int(audio)
        if a:
            report.update(audio=a.codec_context.name,sample_rate=a.codec_context.sample_rate,channels=a.codec_context.channels,audio_seconds=float(a.duration*a.time_base),audio_start=a.start_time,audio_kbps=round(a.codec_context.bit_rate/1000))
            assert a.codec_context.sample_rate==48000 and a.codec_context.channels==2 and report['audio']=='aac' and abs(report['audio_seconds']-n/60)<.001
        if verify_hash:
            h=hashlib.sha256();h.update(v.codec_context.extradata)
            count=0
            for pkt in c.demux(v):
                if pkt.size>0:
                    h.update(bytes(pkt))
                    count+=1
            assert count==n
            report['elementary_stream_sha256']=h.hexdigest()
        print(json.dumps(report,ensure_ascii=False),flush=True)
        return report
def publish():
    clean=LAB/'silent60.mp4';full=LAB/'mix60.mp4'
    picture(clean,crf=14,preset='slow',threads=10)
    add_audio(clean,full)
    v1=check(clean,6960,False,True)
    v2=check(full,6960,True,True)
    assert v1['elementary_stream_sha256']==v2['elementary_stream_sha256']
    for src,dst in ((full,FILM),(clean,SILENT)):
        if dst.exists():dst.rename(LAB/(str(time.time_ns())+dst.name))
        src.replace(dst)
    v1.update(file=SILENT.name);v2.update(file=FILM.name)
    store('checks/mux',[v2,v1])
    status('封装完成')
def rehearsal(n,start,th=3):
    clean=LAB/('dry_%d.mp4'%start)
    full=LAB/('mix_%d.mp4'%start)
    picture(clean,start,n,14,'slow',th)
    add_audio(clean,full,n,(start-1)/60)
    check(clean,n);check(full,n,True,True)
if __name__=='__main__':
    if len(sys.argv)==1:publish()
    else:rehearsal(*map(int,sys.argv[1:]))
