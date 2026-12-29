"""Promote the validated inner-court library without touching the six supplied originals."""
from job import *
import shutil,hashlib
def digest(p):
    with p.open('rb') as fd:return hashlib.file_digest(fd,'sha256').hexdigest()
def use_verified():
    path=libpath(6);src=ROOT/'inner'/path.name
    state=read('inner/verification')
    assert state['missing']==[] and state['sha256']==digest(src)
    assert path.resolve().parent==PARTS.resolve()
    assert digest(path) in {read('inner/before')['sha256'],state['sha256']}
    assert digest(ROOT/'inner'/'A_previous.blend')==read('inner/before')['sha256']
    for i in [1,2]:
        assert digest(libpath(i))==digest(ROOT/'inner'/libpath(i).name)
    if digest(path)!=state['sha256']:
        tmp=path.with_suffix('.incoming')
        shutil.copy2(src,tmp)
        assert digest(tmp)==state['sha256']
        tmp.replace(path)
    store('groups6',read('inner/aftergroups'));store('built',read('inner/afterbuilt'))
    print(path, digest(path),len(read('built')))
if __name__=='__main__':use_verified()
