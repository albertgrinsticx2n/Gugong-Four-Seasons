"""Create and verify a local release archive without relying on the six original source paths."""
from job import *
import hashlib, os, zipfile, time, sys, shutil, csv, re
from urllib.parse import unquote, urlsplit
from html.parser import HTMLParser
from PIL import Image
from pathlib import PurePosixPath
from deliver import FILM,SILENT
DATA=PROJECT/'资料'
MANIFEST=DATA/'文件校验.sha256'
TEMP=ROOT/'checks'/'bundle.zip'
TARGET=OUT/'宫阙四时_完整工程.zip'
DEST=ROOT/'checks'/'relocate'
PREVIEW=DEST/PROJECT.name
def digest(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def matching(files,expect):
    return sorted(p.relative_to(PROJECT).as_posix()for p in files if p.is_file() and p.suffix.lower()in expect)
def selection(assembly):
    files=[p for p in PROJECT.rglob('*')if p.is_file()and p!=MANIFEST and not p.name.startswith('.') and p.name.lower()not in ['desktop.ini','thumbs.db']]
    other=[p for p in files if p.suffix.lower() not in ['.blend','.hdr','.html','.mp4','.md','.csv','.png','.wav','.pdf']]
    assert not other,other
    assert len(matching(files,{'.blend'}))==26
    assert len(list((PROJECT/'殿内细览').glob('*.blend')))==4
    assert len(list(SHOTS.glob('*.blend')))==11 and len(list(PARTS.glob('*.blend')))==10
    assert len(matching(files,{'.hdr'}))==6
    if assembly:files=[p for p in files if p.suffix.lower()in ('.blend','.hdr')]
    else:
        assert matching(files,{'.mp4'})==sorted([FILM.name,SILENT.name])
        assert all(p.is_file() and p.stat().st_size>64 for p in [FILM,SILENT,DATA/'成片校验.md',PROJECT/'飞行导览.html',PROJECT/'制作说明.md',PROJECT/'剧照'/'暮色·宫墙晚霞.png'])
        assert len(list((PROJECT/'剧照').glob('*.png')))>=8
        assert len(list((PROJECT/'殿内细览').glob('*.png')))==12
        assert (PROJECT/'殿内细览'/'细览.html').exists()
        assert len(matching(files,{'.html'}))==2
        for path in files:
            if path.suffix.lower()=='.png':
                with Image.open(path)as img:
                    assert img.size==(1920,1080),path
                    img.verify()
        links(files)
        for name,n in [('分镜表',11),('相机轨迹',6960),('补建索引',392),('原件装配记录',6),('成片渲染参数',11)]:
            with (DATA/(name+'.csv')).open('r',encoding='utf-8-sig',newline='')as f:
                assert len(list(csv.reader(f)))==n+1
    return sorted(files)
class Assets(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls=[]
    def handle_starttag(self,tag,attrs):
        self.urls.extend([v for k,v in attrs if k in ('src','href','poster') and v])
def links(files):
    links=[]
    for p in files:
        if p.suffix.lower() not in ('.html','.md'):continue
        contents=p.read_text(encoding='utf8')
        if p.suffix.lower()=='.html':
            assert '@@'not in contents and not re.search(r'file:/+|D:[/\\]|C:[/\\]',contents),p
            a=Assets();a.feed(contents);urls=a.urls
        else:urls=re.findall(r'\]\(([^)]+)\)',contents)
        for target in urls:
            u=urlsplit(target)
            if not u.path or u.scheme in ('https','http','data'):continue
            assert not u.scheme,(p.name,target)
            path=(p.parent/unquote(u.path)).resolve()
            assert path.is_relative_to(PROJECT.resolve()),(p.name,target)
            assert path in files or path==MANIFEST or path.is_dir(),(p.name,target)
            links.append(target)
    print('本地链接通过',len(links),flush=True)
def audit_copy(p,code):
    rel=p.relative_to(OUT).as_posix()
    path=(DEST/rel).resolve()
    assert not path.is_symlink()and path.is_relative_to(DEST.resolve())
    assert digest(path)==code,rel
def zip_and_check(assembly):
    files=selection(assembly)
    codes={p:digest(p)for p in files}
    if not assembly:
        previous=read('checks/relink')
        for p,code in codes.items():
            if p.suffix.lower()in ('.blend','.hdr'):
                assert code==previous['codes'][p.relative_to(PROJECT).as_posix()],p
                audit_copy(p,code)
        assert read('checks/copy-1')['missing']==[]
        assert all(read('rooms/copy'+h)['copy'] for h in 'TZBJ')
        assert read('checks/endcheck')['quality']['frames']==6960
        MANIFEST.write_text(''.join(code+'  '+p.relative_to(PROJECT).as_posix()+'\n' for p,code in codes.items()),encoding='utf8')
        files.append(MANIFEST);codes[MANIFEST]=digest(MANIFEST)
    bytes_in=sum(p.stat().st_size for p in files)
    assert shutil.disk_usage(ROOT).free>bytes_in*2+4*1024**3
    print('打包',len(files),bytes_in,flush=True)
    with zipfile.ZipFile(TEMP,'w',allowZip64=True)as pack:
        for p in files:
            comp=zipfile.ZIP_DEFLATED if p.suffix.lower() in ['.md','.sha256','.html','.csv'] else zipfile.ZIP_STORED
            pack.write(p,p.relative_to(OUT).as_posix(),compress_type=comp,compresslevel=6 if comp else None)
    with zipfile.ZipFile(TEMP,'r')as pack:
        assert pack.testzip()is None
        assert set(pack.namelist())=={p.relative_to(OUT).as_posix()for p in files}
        for p in files:
            rel=p.relative_to(OUT).as_posix()
            target=(DEST/rel).resolve()
            assert target.is_relative_to(DEST.resolve()) and '..'not in PurePosixPath(rel).parts
            if assembly or p.suffix.lower()not in ('.blend','.hdr'):
                target.parent.mkdir(parents=True,exist_ok=True)
                if target.is_file()and digest(target)!=codes[p]:
                    old=ROOT/'checks'/('prev_copy_'+str(time.time_ns())+target.suffix)
                    target.rename(old)
                pack.extract(rel,DEST)
            h=hashlib.sha256()
            with pack.open(rel)as fd:
                for chunk in iter(lambda:fd.read(1024*1024),b''):h.update(chunk)
            assert h.hexdigest()==codes[p],rel
            audit_copy(p,codes[p])
    data=dict(bytes=TEMP.stat().st_size,entries=len(files),sha256=digest(TEMP),codes={p.relative_to(PROJECT).as_posix():c for p,c in codes.items()})
    if assembly:store('checks/relink',data)
    else:
        if TARGET.exists():TARGET.rename(ROOT/'checks'/('prev_release_'+str(time.time_ns())+'.zip'))
        TEMP.replace(TARGET)
        assert digest(TARGET)==data['sha256']
        store('checks/zip',data)
    print(('工程异地解包'if assembly else'完整交付核对'),data['entries'],data['bytes'],data['sha256'],flush=True)
if __name__=='__main__':
    assert len(sys.argv)==2 and sys.argv[1]in ['model','publish']
    zip_and_check(sys.argv[1]=='model')
