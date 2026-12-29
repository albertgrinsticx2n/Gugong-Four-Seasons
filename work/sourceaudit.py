"""Read-only inventory of production frames, input assets and preserved settings.
Works while a single live render continues; never identifies its currently open file as complete.
"""
from job import *
from PIL import Image
from shotdefs import *
import hashlib, zlib, os, struct, csv, time, sys
from production import valid_png,pathfn,RAW,SAMPLES
def sha(p):
    with p.open('rb')as fd:return hashlib.file_digest(fd,'sha256').hexdigest()
def locked():
    files=[PROJECT/'宫阙四时_总装.blend',*sorted(SHOTS.glob('*.blend')),*sorted(PARTS.glob('*.blend')),*sorted((PROJECT/'天光').glob('*.hdr'))]
    assert len(files)==28
    copy={path.relative_to(PROJECT).as_posix():sha(path)for path in files}
    copy['@settings']=sha(ROOT/'sample_choices.json')
    copy['@sound']=sha(ROOT/'sound'/'mixfilm.wav')
    copy['@camera']=sha(ROOT/'flight.npy')
    current=ROOT/'checks'/'frozen.json'
    if current.is_file():
        old=read('checks/frozen')
        assert old==copy,[k for k in old if old[k]!=copy.get(k)]
    else:store('checks/frozen',copy)
    print('既有工程、天光、混音、轨迹、参数一致',len(copy),flush=True)
def png_frame(i):
    f=pathfn(i)
    b=f.read_bytes()
    head=b[:8]
    assert head==b'\x89PNG\r\n\x1a\n',i
    pos=8;pixelhash=hashlib.sha256()
    nd=0
    while pos+12<=len(b):
        n,tag=struct.unpack_from('>I4s',b,pos)
        end=pos+8+n
        checksum=struct.unpack_from('>I',b,end)[0]
        assert zlib.crc32(memoryview(b)[pos+4:end])==checksum,(i,tag)
        if tag==b'IHDR':
            assert struct.unpack('>IIBB',b[pos+8:pos+18])==(1920,1080,8,2),i
        if tag==b'IDAT':
            nd+=n
            pixelhash.update(memoryview(b)[pos+8:end])
        pos=end+4
        if tag==b'IEND':break
    assert tag==b'IEND' and pos==len(b) and nd>5000,i
    return [len(b),pixelhash.hexdigest(),f.stat().st_mtime_ns]
def inventory(end):
    assert 1<=end<=6960
    db=read('checks/frameproof')if(ROOT/'checks'/'frameproof.json').exists()else {}
    rows=read('checks/framesources')
    expected={i:v['samples']for v in rows.values()for i in range(v['start'],v['end']+1)}
    new=0
    for i in range(1,end+1):
        prev=db.get(str(i))
        same=False;path=pathfn(i)
        if prev:
            info=path.stat()
            same=info.st_mtime_ns==prev[2]and info.st_size==prev[0]
            if same and len(prev)==5 and prev[3]==i and prev[4]==expected[i]:continue
        x=prev[:3] if same else png_frame(i)
        with Image.open(path)as im:
            listed=int(im.info['Frame'])
            samps=[int(v)for k,v in im.info.items()if k.startswith('cycles.')and k.endswith('.samples')]
            assert listed==i and samps==[expected[i]],(i,listed,samps)
            x += [listed,samps[0]]
        if prev and prev[1]!=x[1]:raise RuntimeError(('帧数据不同',i))
        db[str(i)]=x
        new+=1
        if new%300==0:print('读回 PNG',i,flush=True);store('checks/frameproof',db)
    store('checks/frameproof',db)
    dupe=[];seen={}
    for i in range(1,end+1):
        code=db[str(i)][1]
        if code in seen:dupe.append((i,seen[code]))
        seen[code]=i
    summary=dict(scanned=end,embedded_match=end,unique=len(seen),duplicates=dupe,total_bytes=sum(db[str(i)][0]for i in range(1,end+1)))
    print('图像数据校验',summary,flush=True)
    store('checks/png_proof',summary)
    assert not dupe
    return db
def records(end):
    labels={}
    choice=read('sample_choices')
    for j,nm in enumerate(NAMES):
        left,right=bounds(j)
        if left>end:break
        last=min(right,end);seen={}
        for l in (RAW/('run-%02d.jsonl'%j)).read_text(encoding='utf8').splitlines():
            if not l:continue
            q=json.loads(l)
            i=q['frame']
            if i>last:continue
            assert i>=left and q['shot']==j and q['file']==pathfn(i).name and i not in seen
            seen[i]=q['samples']
        assert list(sorted(seen))==list(range(left,last+1)),(nm,[i for i in range(left,last+1)if i not in seen][:5])
        targets={int(choice[str(j)].split(':')[-1])if str(j)in choice else SAMPLES[j]}
        assert set(seen.values())==targets,(nm,set(seen.values()),targets)
        labels[str(j)]=dict(name=nm,start=left,end=last,frames=last-left+1,samples=list(targets)[0],file_samples=SAMPLES[j])
    store('checks/framesources',labels)
    print('拍摄记录',[(j,v['frames'],v['samples'])for j,v in labels.items()],flush=True)
    if end==6960:
        assert len(labels)==11 and sum(it['frames']for it in labels.values())==6960
        with (PROJECT/'资料'/'成片渲染参数.csv').open('w',encoding='utf-8-sig',newline='')as out:
            w=csv.writer(out)
            w.writerow(['序号','镜段','起始帧','末帧（含）','帧数','成片采样数','工程初设采样数','画幅','帧率','引擎','快门长度（帧）','降噪','色彩变换'])
            for j,item in labels.items():
                w.writerow([int(j)+1,item['name'],item['start'],item['end'],item['frames'],item['samples'],item['file_samples'],'1920×1080',60,'Cycles',.39,'OptiX','AgX'])
if __name__=='__main__':
    for arg in sys.argv[1:]:
        if arg=='locked':locked()
        elif arg=='originals':
            before=[read('audit'+str(i))['source_sha256'].lower()for i in range(6)]
            assert before==[sha(SOURCE/(n+'.blend'))for n in FILES]
            print('原件复核通过',len(before),flush=True)
        else:
            end=int(arg);records(end);inventory(end)
