"""Sequential foreground film render. Every completed source frame survives a manual stop, OS restart or device error."""
from production import *
import sys,os,ctypes,hashlib
from contextlib import contextmanager
@contextmanager
def active_render():
    # Like ordinary video playback: activity while plugged in. No change to display, user policy or lid operation.
    if os.name!='nt':
        yield
        return
    k=ctypes.windll.kernel32
    p=(ctypes.c_ubyte*12)()
    ok=bool(k.GetSystemPowerStatus(ctypes.byref(p))) and p[0]==1
    ret=k.SetThreadExecutionState(ctypes.c_ulong(0x80000001))if ok else 0
    try:yield
    finally:
        if ret:k.SetThreadExecutionState(ctypes.c_ulong(0x80000000))
STAGE=ROOT/'footage'/'together'
STAGE.mkdir(parents=True,exist_ok=True)
def check_and_build():
    for j in (3,4,5):
        chk=ROOT/'checks'/('shot%02d.json'%j)
        info=read('checks/shot%02d'%j)if chk.exists()else {}
        if info.get('range')!=list(bounds(j)):
            bl(['assembly',j,SAMPLES[j]],'asm%02dr'%j)
    for j in [3,4,5,6,0,1,2,7,8,9,10]:
        f1,f2=bounds(j)
        extra={5:[63.33],7:[82.81],10:[111.66]}.get(j,[])
        ids={f1,min(6960,f2+1),*[round(v*60)+1 for v in extra]}
        imgs=[STAGE/('s%02d_%05d.png'%(j,i))for i in ids]
        if all(p.is_file()and p.stat().st_size>1024 for p in imgs):
            continue
        bl(['expose',j,STAGE.name,896,12,'cross',*extra],f'dock{j:02d}')
        assert all(p.is_file()and p.stat().st_size>1024 for p in imgs)
        if j in (5,6,2,10):
            subprocess.run([sys.executable,'-X','utf8','edgecheck.py',STAGE.name],cwd=ROOT,check=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    checks=json.loads((STAGE/'seams.json').read_text(encoding='utf8'))
    if len(checks)!=10:raise RuntimeError('请确认各段交接')
    status('交接检查',len(checks),'段','最大差异像素数',max(v['count']for v in checks))
def native():
    for j in range(len(NAMES)):
        # Optional per-segment decisions taken after a visual check of passage frames.
        decision=ROOT/'sample_choices.json'
        choice=json.loads(decision.read_text(encoding='utf-8-sig')).get(str(j),str(j))if decision.exists() else str(j)
        assert '/'not in choice and int(choice.split('+')[0].split(':')[0])==j
        parse(choice)
    assert all(valid_png(pathfn(i))for i in range(1,6961))
    status('渲染完毕',6960)
def encode():
    for name in ('deliver.py','inspectfilm.py'):
        with (ROOT/'logs'/(name+'.log')).open('a',encoding='utf8')as f:
            subprocess.run([sys.executable,'-X','utf8','-u',name],cwd=ROOT,check=True,stdout=f,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        status('完成',name)
if __name__=='__main__':
    with active_render():
        for x in (sys.argv[1:]or ['prepare','footage','master']):
            {'prepare':check_and_build,'footage':native,'master':encode}[x]()
        status('队列结束')
