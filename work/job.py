from pathlib import Path
import json, os
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'outputs'
PROJECT=OUT/'宫阙四时'
PARTS=PROJECT/'构件库'
SHOTS=PROJECT/'分镜'
SOURCE=Path(os.environ.get('GUGONG_SOURCE_DIR', ROOT.parent/'originals')).expanduser().resolve()
FILES=['Gugong-Spring-03','Zhonghedian','太和殿_整殿_V02','保和殿_整殿_V01','Xiliugong-04','东六宫_总模型_V02']
LIBS=['宫城基址','中和殿','太和殿','保和殿','西六宫','东六宫','补建宫宇','午门与太和门','远景环境','灯彩与花木']
IDS='SZTBWEAGDL'
def read(n):
    return json.loads((ROOT/(str(n)+'.json')).read_text(encoding='utf8'))
def store(n,data):
    (ROOT/(str(n)+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=None),encoding='utf8')
def libpath(i):
    return PARTS/(IDS[i]+'_'+LIBS[i]+'.blend')
def z0(y,x=0):return (y+480.5)*(1.77/961)-abs(x)*.00085
# 控制点以春景 03 地坪为基准，局部模型各自原点不同。
OFF=[(0,0,0),(0,-28,8.985393),(0,-91,8.967393),(0,33,8.765393),(0,0,0),(120.75,289.2,1.607)]
ZDECK=8.025393
for p in [PARTS,SHOTS]:p.mkdir(exist_ok=True,parents=True)
