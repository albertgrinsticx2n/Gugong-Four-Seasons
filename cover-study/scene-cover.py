from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'work'))
from cinema import *
out=Path(__file__).resolve().parent
target=out/'reference-hill.blend'
if target.exists(): raise FileExistsError(target)
sc=begin(1920,24,'宫阙四时 · 封面建筑构图参考',motion=False)
def select(k):
    if k[0] in 'DGAZ':return True
    if k[0]=='S':return not k.startswith(('S4','S36C','S36D','S39A','S39B')) and k not in {'S04','S08','S20','S38','S39'}
    return False
group=load_selection(sc,select)
print('Reference geometry',len(group),len(sc.objects),flush=True)
sc.render.resolution_y=1440
sc.render.resolution_x=1920
world(sc,hdri='sunflowers',az=-150,sky=.38,strength=3.35,color=(1,.791,.53),el=27,ang=1.8)
sc.frame_start=sc.frame_end=1
sc.frame_set(1)
look(sc,(0,-1690,1120),(0,-75,1),60)
sc.camera.name='中轴参考 · 庭院分布'
sc.camera.data.clip_end=9500
low=sc.camera.copy()
low.data=sc.camera.data.copy()
low.name='中轴参考 · 城楼剪影'
sc.collection.objects.link(low)
low.location=(0,-1370,528)
low.rotation_quaternion=(V((0,-28,4))-V(low.location)).to_track_quat('-Z','Y')
low.data.lens=41
sc.render.filepath='//单帧参考.png'
sc.render.use_overwrite=False
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False,relative_remap=True)
