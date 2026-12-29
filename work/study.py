import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cinema import *
args=sys.argv[sys.argv.index('--')+1:]
mode=args[0];label=args[1];width=int(args[2]);ns=int(args[3]);s=begin(width,ns)
start=perf_counter()
def choose(k):
    a=k[0];n=k[1:]
    if a=='S':
        if n[:2] in ('01','02','03','05','06','20','11','12','19','21','22','30','31','32S','33S','34','35','37','39'):return n not in ('39A','39B')
        if n in ('32S','33S','36B') or n.startswith('36D'):return True
        if n.startswith('4') and '花' not in n and '南苑' in n and n[:2] not in ('46','45'):return True
        if mode=='hall' and n in ('36AS','36CS','36CM'):return True
    if a=='A':return n in ('11','12','19','01','02','15')
    if a=='G':return True
    if a=='T':return n not in ('07','08','10','11','12','13','14') if mode!='hall' else True
    if a=='Z':return True
    if a=='B' and mode=='hall':return n in ('16','18','20','19')
    return False
groups=load_selection(s,choose,link=True)
progress('载入耗时',perf_counter()-start)
if mode in ('wm','both'):
    shots=[((16,-582,16),(0,-485,16),19),((-4,-530,5),(0,-485,12),18),((.2,-499,2.33),(0,-467,3.9),17),((-.33,-481,2.4),(0,-406,5.0),17),((9,-447,8),(0,-319,6),20),((1,-395,2.36),(0,-330,5.3),22)]
if mode in ('tm','both'):
    shots=(shots if mode=='both' else [])+[((7,-375,6),(0,-297,11),23),((.3,-342,3),(0,-298,10.1),21),((3,-326,3.3),(1.5,-300,8.9),19),((0,-310,6.08),(0,-277,7),17),((-.6,-300,6.27),(2,-284,7),18),((2,-283,6.2),(4,-130,12),21),((20,-239,33),(0,-91,13),23)]
elif mode=='hall':
    shots=[((0,-185,7.9),(0,-91,19),22),((3,-147,8.9),(1,-91,19),20),((-.43,-117,11),(0,-100,12.5),19),((.23,-101,11.2),(0,-86,14.2),18)]
elif mode=='aerial':
    shots=[((310,-609,316),(0,-220,0),34),((-186,-252,158),(15,-311,0),26),((90,-35,97),(0,-158,10),24)]
sunkey=world(s,az=-36,sky=.345,strength=3.7,color=(1,.861,.686))
if 'm' in args[4:]:
    clay(s)
    look(s,*shots[0])
    render(s,'study/'+label+'-clay.png')
    s.view_layers[0].material_override=None
if 'w' in args[4:]:
    sunkey.data.energy=2.45
    sunkey.data.color=(1.,.692,.412)
    sunkey.data.angle=.034
    sunkey.rotation_euler=(V((-.90,.59,-.467))).to_track_quat('-Z','Y').to_euler()
for j,shot in enumerate(shots):
    if any(k.isnumeric() for k in args[4:])and str(j)not in args[4:]:continue
    look(s,*shot)
    render(s,'study/'+label+'-%02d.png'%j)
