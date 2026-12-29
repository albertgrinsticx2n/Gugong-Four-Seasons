import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from filmlight import *
args=sys.argv[sys.argv.index('--')+1:];sc=args[0];lab=args[1];w=int(args[2]);samples=int(args[3])
s=begin(w,samples)
def pick(k):
    z,n=k[0],k[1:]
    if k in ['S01','S06','S11','S21','S20','S22','S31','S30','S34','S36B','A11','S39']:return True
    if sc=='int':
        return z in 'TZ' or k in ('S10','A12','S12','S32S','S33S','S36DS','S36DM')
    if sc=='hall':
        return z in 'TZ' or k in ('S10','S36DS','S36CS','S36AS','S36DM','S36CM','A12','S12','S32S','S33S')
    return (z=='T' and n in ['02','03','04','05','06','15','16','17','18','19','20','22']) or z=='G' or k in ('S02','S03','S05','S19','S32S','S33S','S35','S37','A19','A01','A02','S36DS')
groups=load_selection(s,pick)
if sc=='int':
    shots=[((-.25,-114.7,11),(0,-99,12.1),17),((.32,-101,11.78),(0,-86,14.01),19),((.62,-96.1,11.08),(0,-85.5,13.61),21),((-.14,-92.46,12.88),(0,-84.71,12.51),24),((.13,-91.9,14.1),(.1,-90.39,20.6),16),((6.8,-88.7,13.58),(1.3,-84.7,13.16),20),((7.01,-82.56,11.18),(6.3,-46.,13.2),17)]
    profile(s,'summer');throneroom(s,.285 if 'soft' not in args else .168)
    s.frame_set(frame(40));s.view_settings.exposure=.39
elif sc=='hall':
    shots=[((26,-240,35),(0,-91,15.9),27),((0,-185,7.9),(0,-91,19),22),((3,-147,8.9),(1,-91,19),20),((-.43,-117,11),(0,-100,12.5),19)]
    profile(s,'summer');throneroom(s);s.frame_set(frame(32))
else:
    shots=[((16,-582,16),(0,-485,16),19),((-4,-530,5),(0,-485,12),18),((.2,-499,2.33),(0,-467,3.9),17),((-.33,-481,2.4),(0,-406,5.0),17),((9,-447,8),(0,-319,6),20),((1,-395,2.36),(0,-330,5.3),22),((7,-375,6),(0,-297,11),23),((.3,-342,3),(0,-298,10.1),21),((3,-326,3.3),(1.5,-300,8.9),19),((0,-310,6.08),(0,-277,7),17),((-.6,-300,6.27),(2,-284,7),18)]
    profile(s,sc);bounce(s);s.frame_set(frame(8 if sc=='spring' else 20))
for j,shot in enumerate(shots):
    if any(k.isnumeric()for k in args[4:])and str(j)not in args[4:]:continue
    look(s,*shot)
    render(s,'study/'+lab+'-%02d.png'%j)
