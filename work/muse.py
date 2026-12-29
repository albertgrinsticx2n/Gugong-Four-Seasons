"""Angle studies for the supplementary exhibit only; no output into the published movie or linked assets."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import rooms
from rooms import POSITIONS,begin,install,bpy,ROOT,HALLS,progress
CHOICES={
'B':[
((-1.98,.22,2.61),(-.62,3.86,2.06),31,5.6),
((-3.69,2.395,2.38),(-.92,3.99,2.272),21.45,5.6),
((-1.53,-.22,2.68),(-.61,3.71,2.066),32.7,4.8),
((-.8,.65,2.17),(-.86,3.94,2.255),25.,5.6)],
'T':[
((-5.,-4.16,3.55),(-.36,4.04,5.18),17.75,6.3),
((-3.23,-4.64,3.72),(-.27,3.85,5.04),17.66,6.3),
((-6.96,-2.4,3.08),(.1,4.16,5.04),17.32,6.3),
((-3.3,-6.36,3.1),(-.21,4.3,5.0),19.9,6.3)]
}
CHOICES={
'B':[
((-1.75,.21,2.90),(-.47,3.86,2.06),26.55,5.6),
((-1.84,.58,2.49),(-.1,3.83,2.19),40.5,4.8),
((-1.60,1.25,2.54),(-.02,3.87,2.303),34.5,4.2),
((-1.67,.1,2.25),(-.36,3.83,2.097),22.62,5.6)],
'T':[
((-5.,-4.16,3.55),(-.36,4.04,5.48),17.1,6.3),
((-4.45,-4.34,3.15),(-.36,4.05,5.19),16.6,6.3),
((-5.62,-3.75,3.78),(-.36,4.24,5.34),16.66,6.3),
((1.99,1.02,3.58),(.02,6.74,3.393),36.95,4.5)]
}
def trials(h):
    path=ROOT/'rooms'/'framing';path.mkdir(parents=True,exist_ok=True)
    POSITIONS[h]=[('机位'+str(i+1),*q)for i,q in enumerate(CHOICES[h])]
    s=begin(736,12,HALLS[h]+' · 静帧试镜',motion=False)
    install(s,h)
    s.render.resolution_x=736;s.render.resolution_y=414
    s.cycles.use_adaptive_sampling=False;s.cycles.samples=12
    s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;s.cycles.denoiser='OPTIX'
    s.render.use_persistent_data=True
    for i in range(1,len(CHOICES[h])+1):
        s.frame_set(i)
        p=path/(h+str(i)+'.png')
        progress('试镜',h,i,s.cycles.device)
        s.render.filepath=str(p);bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    for k in sys.argv[sys.argv.index('--')+1:]:trials(k)
