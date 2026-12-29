import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from flying import *
from shotdefs import *
args=sys.argv[sys.argv.index('--')+1:]
j=int(args[0]);lab=args[1];w=int(args[2]);samples=int(args[3])
s=begin(w,samples,NAMES[j],motion=True)
g=load_selection(s,lambda k:valid(j,k))
camera(s,*bounds(j))
if 'rig' in args:
    from atmosphere import rig
    rig(s,j)
else:
    profile(s,('spring','summer','summer','summer','autumn','autumn','autumn','sunset','snow','night','night')[j])
    if j in (0,1,2):bounce(s)
    if j in (2,3,4):throneroom(s)
    if j==3:s.view_settings.exposure=.39
for t in args[4:]:
    try:f=frame(float(t))
    except:continue
    s.frame_set(f)
    progress('镜位',f,[round(v,3)for v in s.camera.location],round(s.camera.data.lens,2))
    render(s,'study/'+lab+'-%05d.png'%round(float(t)*100))
