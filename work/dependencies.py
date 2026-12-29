"""Build the list of external project files from verified Blender copies, not from expectations."""
from job import *
from roomdata import HALLS,POSITIONS,GALLERY,picture
from shotdefs import bounds,NAMES
from sourceaudit import sha
from PIL import Image
import csv
def record():
    supplied=read('checks/relink')['codes']
    rows=[]
    for j in range(-1,11):
        ref=read('checks/copy%02d'%j)
        fn=('分镜/' if j!=-1 else '')+ref['file']
        assert not ref['missing'] and not ref['other_paths'] and ref['meters_per_unit']==1
        assert sha(PROJECT/fn)==supplied[fn]
        v=read('checks/view%02d'%j)
        a,b=bounds(j)
        assert v['frames']==b-a+1 and v['position_error']<.0005
        assert v['lens_error']<.0001 and v['quaternion_error']<.0002
        if j>=0:
            assert ref['samples']==read('checks/framesources')[str(j)]['file_samples']
        linked=sorted(ref['libraries']);sky=sorted(ref['skies'])
        assert linked and sky
        deps=linked+sky
        assert len(deps)==len(set(deps))
        assert all(s in supplied for s in deps)
        size=sum((PROJECT/s).stat().st_size for s in [fn,*deps])
        rows.append(['总装'if j<0 else'分镜',fn,a,b,ref['objects'],len(linked),len(sky),'、'.join(linked),'、'.join(sky),round(size/1e6,2),'已内置混音'if j<0 else'无'])
    for key in HALLS:
        ref=read('rooms/copy'+key)
        assert ref['copy'] and ref['markers']==len(POSITIONS[key])==3
        fn='殿内细览/'+ref['project']
        assert sha(PROJECT/fn)==supplied[fn]
        linked=sorted('构件库/'+x for x in ref['deps']if x.endswith('.blend'))
        sky=sorted('天光/'+x for x in ref['deps'] if x.endswith('.hdr'))
        deps=linked+sky
        assert len(deps)==len(ref['deps']) and all(s in supplied for s in deps)
        size=sum((PROJECT/s).stat().st_size for s in [fn,*deps])
        rows.append(['殿内细览',fn,1,ref['markers'],ref['objects'],len(linked),len(sky),'、'.join(linked),'、'.join(sky),round(size/1e6,2),'无'])
        for i,c in enumerate(POSITIONS[key]):
            p=picture(key,i)
            with Image.open(p)as img:
                assert img.size==(1920,1080)
                cam=img.info['Camera']
                if max(map(ord,cam))<256:cam=cam.encode('latin1').decode('utf8')
                assert int(img.info['Frame'])==i+1 and cam.endswith(c[0]),(p.name,cam)
                img.verify()
    assert len(rows)==16
    with (PROJECT/'资料'/'工程依赖.csv').open('w',newline='',encoding='utf-8-sig')as f:
        w=csv.writer(f)
        w.writerow(['用途','工程文件','起始帧','结束帧（含）','场景对象数','链接库数','外部天光数','所需构件库（相对工程根目录）','所需天光（相对工程根目录）','含依赖合计（MB）','音轨'])
        w.writerows(rows)
    print('检查入口',len(rows),'总装和各段相机、依赖、十二张静帧均匹配。')
if __name__=='__main__':record()
