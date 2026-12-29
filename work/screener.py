"""Produce a short watch copy from real completed PNGs only, with a release-safe audio tail."""
import sys,os
from inspectfilm import *
def screener(total=726,label='午门',num=1):
    t=total/60;aim=LAB/('宫阙四时_'+label+'_1080p60.mp4')
    clean=LAB/('trial_%04d.mp4'%total)
    pic=LAB/('screen_%04d.mp4'%total)
    picture(clean,start=num,n=total,crf=15,preset='medium',threads=4)
    run_ff(['-i',clean,'-ss',f'{(num-1)/60:.8f}','-t',f'{t:.8f}','-i',SOUND,'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','320k','-ar',48000,'-ac',2,'-af',f'afade=t=out:st={t-.379:.6f}:d=0.37','-metadata','title=宫阙四时 · '+label,'-metadata','comment=试映片段  ·  60 fps','-movflags','+faststart+write_colr','-video_track_timescale','60000',pic],'trial_audio'+str(total))
    check(pic,total,True,True);inspect(pic,'screener'+str(total),total)
    need=[1,5,12,24,25,26,42,60,125,180,240,300,390,480,537,591,618,654,661,662,663,664,678,688,701,712,total]
    samples(pic,[f for f in need if f<=total],704,'screen'+str(total))
    pic.replace(aim)
    print(aim,flush=True)
if __name__=='__main__':screener(*(int(s)if i!=1 else str(s) for i,s in enumerate(sys.argv[1:])))
