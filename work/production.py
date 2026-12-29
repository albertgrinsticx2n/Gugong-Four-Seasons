"""Local foreground renderer. Safe to resume from the first outstanding source frame."""
from shotdefs import *
import sys,os,subprocess,time,shutil,struct,collections,json,datetime
LOG=ROOT/'logs';LOG.mkdir(exist_ok=True)
RAW=ROOT/'footage'/'raw';RAW.mkdir(parents=True,exist_ok=True)
BLENDER=os.environ.get('GUGONG_BLENDER') or shutil.which('blender') or 'blender'
SAMPLES=[44,40,44,50,44,38,46,40,48,48,40]
def status(*s):
    a=' '.join(str(k) for k in s)
    print(a,flush=True)
    with open(LOG/'pipeline.txt','a',encoding='utf8') as o:
        o.write(datetime.datetime.now().isoformat(timespec='seconds')+' '+a+'\n')
def bl(args,logname):
    cmd=[BLENDER,'-b','--factory-startup','--disable-autoexec','--python-exit-code','2','-P',str(ROOT/(args[0]+'.py')),'--']+[str(i) for i in args[1:]]
    log=LOG/(logname+'.log')
    status('开始',*args)
    with log.open('a',encoding='utf8')as fd:
        fd.write('\n========== '+datetime.datetime.now().isoformat()+' =========\n');fd.flush()
        ret=subprocess.run(cmd,cwd=str(ROOT),stdout=fd,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),check=False)
    if ret.returncode:
        print(log.read_text(encoding='utf8',errors='replace')[-851:],flush=True)
        raise RuntimeError((args,ret.returncode))
    status('完成',logname)
def pathfn(i):return RAW/('g_%05d.png'%i)
def valid_png(p):
    if not p.is_file() or p.stat().st_size<1024:return False
    with p.open('rb')as f:
        head=f.read(24)
        f.seek(-12,2);tail=f.read()
    return head[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',head[16:])==(1920,1080) and tail[4:]==b'IEND\xaeB\x60\x82'
def outstanding(a,b):
    for f in range(a,b+1):
        path=pathfn(f)
        if not valid_png(path):
            if path.exists():
                folder=ROOT/'footage'/'recover';folder.mkdir(exist_ok=True)
                target=folder/('%d_%s'%(time.time_ns(),path.name))
                path.rename(target);status('移出不完整图像',path.name)
            yield f
def launch(j,a=0,b=0,samples=0,flags=()):
    f1,f2=bounds(j)
    a=a or f1;b=b or f2;samples=samples or SAMPLES[j]
    assert f1<=a<=b<=f2
    start=time.monotonic()
    todo=list(outstanding(a,b))
    if not todo:
        status('已验证画幅与帧号',j,a,b)
        return
    free=shutil.disk_usage(ROOT).free
    if free<4*1024**3+len(todo)*4.6e6:raise RuntimeError('检查素材盘空间')
    status('第',j+1,'段待渲',len(todo),'帧 / 可用',round(free/1e9,2),'GB')
    bl(['expose',j,'raw',1920,samples,todo[0],todo[-1],*flags],f'render{j:02d}')
    missing=list(outstanding(a,b))
    if missing:raise RuntimeError(('缺帧',len(missing),missing[:10]))
    status('原生序列',j,a,b,round((time.monotonic()-start)/len(todo),3),'s/f')
def parse(x):
    if '/'in x:
        label,cmd=x.split('/',1)
        bl(cmd.split(','),label)
    else:
        nums,*flags=x.split('+')
        j,*rest=map(int,nums.split(':'))
        launch(j,*rest,flags=flags)
if __name__=='__main__':
    for x in sys.argv[1:]:parse(x)
    status('队列结束')
