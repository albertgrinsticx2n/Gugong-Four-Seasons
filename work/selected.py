"""Copy exact 1080p source pictures to the stills folder without altering the render images."""
import os,sys,shutil
from production import *
from sourceaudit import sha
from PIL import Image
ALBUM=PROJECT/'剧照'
def select(stills):
    db=read('checks/stills')if (ROOT/'checks'/'stills.json').exists()else {}
    for name,i in stills.items():
        src=pathfn(i);dest=ALBUM/(name+'.png')
        assert valid_png(src)
        with Image.open(src) as img:img.verify()
        digest=sha(src)
        if dest.exists():
            if sha(dest)!=digest:raise RuntimeError((dest,'文件已存在'))
        else:shutil.copy2(src,dest)
        assert sha(dest)==digest
        db[dest.name]=dict(frame=i,seconds=round((i-1)/60,5),sha256=digest)
        print(dest.name,i,flush=True)
    store('checks/stills',db)
def catalogue():
    from dataset import csvout,tc
    data=read('checks/stills')
    rows=[]
    for f,row in sorted(data.items(),key=lambda t:t[1]['frame']):
        assert sha(ALBUM/f)==row['sha256']==sha(pathfn(row['frame']))
        i=row['frame'];rows.append([f,i,tc(i),row['seconds'],'原始渲染帧'])
    hero=ALBUM/'太和殿·蟠龙藻井.png'
    assert set(data)|{hero.name}=={f.name for f in ALBUM.glob('*.png')}
    rows.append([hero.name,2742,tc(2742),round(2741/60,5),'独立高采样静帧'])
    csvout('剧照索引',['剧照文件名','对应帧号','分:秒:帧（60 fps）','时间（秒）','说明'],sorted(rows,key=lambda v:v[1]))
if __name__=='__main__':
    if len(sys.argv)==1:select({'春·海棠与红墙':93,'午门·五凤楼':552,'夏·内金水桥':996,'太和殿·三台':1540})
    elif sys.argv[1]=='index':catalogue()
    else:
        select({s.split('=',1)[1]:int(s.split('=',1)[0]) for s in sys.argv[1:]})
