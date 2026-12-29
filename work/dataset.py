"""Create user-facing data exports from the audited sources, eval camera and reconstructed hall records."""
import sys,os,csv,math,ast,hashlib
from pathlib import Path
from production import *
import numpy as np
DATA=PROJECT/'资料'
DATA.mkdir(exist_ok=True)
def csvout(name,head,rows):
    p=DATA/(name+'.csv')
    with p.open('w',encoding='utf-8-sig',newline='')as f:
        a=csv.writer(f);a.writerow(head);a.writerows(rows)
    with p.open(encoding='utf-8-sig',newline='')as f:
        check=list(csv.reader(f))
    assert len(check)==1+len(rows)and all(len(r)==len(head)for r in check)
    print(p.name,len(rows),flush=True)
def tc(f):
    n=int(f)-1;sec,n=divmod(n,60);m,s=divmod(sec,60)
    return f'{m:02d}:{s:02d}:{n:02d}'
def markers():
    line=next(l for l in(ROOT/'flying.py').read_text(encoding='utf8').splitlines()if l.startswith('CUES='))
    marks=ast.literal_eval(line.split('=',1)[1])
    return [(round(t*60)+1,name)for t,name in marks]
def pathdata():
    mp=dict(markers())
    a=np.load(ROOT/'flight.npy')[10:6970]
    assert np.allclose(a[:,0]*60+1,np.arange(1,6961))
    dd=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(a[:,1:4],axis=0),axis=1))]
    v=np.linalg.norm(np.gradient(a[:,1:4],axis=0)*60,axis=1)
    speed=[]
    for i,(row,length)in enumerate(zip(a,dd)):
        f=i+1;name=next(NAMES[j]for j in range(11)if bounds(j)[0]<=f<=bounds(j)[1])
        speed.append([f,tc(f),round(row[0],6),name,mp.get(f,''),*np.round(row[1:8],6).tolist(),round(float(length),4),round(float(v[i]),4)])
    csvout('相机轨迹',['帧号','分:秒:帧（60 fps）','时间（秒）','分镜','时间轴标记','向东 X（米）','向北 Y（米）','Z 高程（米）','从北顺时针方位角（度）','仰角（度）','绕镜头本地 Z 的转角（度）','焦距（毫米）','累计航程（米）','速度（米/秒）'],speed)
    rows=[]
    for i in range(11):
        a1,b1=bounds(i)
        rows.append([i+1,NAMES[i],a1,b1,tc(a1),tc(b1),b1-a1+1,round((b1-a1+1)/60,5),round(float(dd[b1-1]-dd[max(0,a1-2)]),3),f'{i+1:02d}_{NAMES[i]}.blend'])
    csvout('分镜表',['序号','分镜','首帧','末帧（含）','起始时码','末帧时码','帧数','时长（秒）','航程（米）','工程文件'],rows)
    assert sum(x[6]for x in rows)==6960
    print('轨迹',dd[-1],v.max(),a[:,3].min(),a[:,3].max())
def trace():
    roles=['地坪、城台、河道、院墙、植物、台基及石栏','殿身与内檐，配合基址既有石座','殿身与陈设，调整踏跺、槅扇和室外陈设','殿身与陈设，调整踏跺','六院，局部梁头收口','六院与东二长街，按区块平移']
    rows=[]
    for i,base in enumerate(FILES):
        f=SOURCE/(base+'.blend')
        with f.open('rb')as fp:code=hashlib.file_digest(fp,'sha256').hexdigest()
        assert code.lower()==read('audit'+str(i))['source_sha256'].lower(),f
        rows.append([f.name,libpath(i).name,*OFF[i],roles[i],f.stat().st_size,code,'公开副本校验通过'])
    csvout('原件装配记录',['原始文件名','提取后构件库','基准位移 X（米）','基准位移 Y（米）','基准位移 Z（米）','装配范围','原件大小（字节）','原件 SHA-256','复核结果'],rows)
def plots():
    details={32:'后檐三门、方格窗、八字琉璃影壁、成对鎏金铜狮',53:'九开间、上下檐彩画、脊兽、香炉、铜龟鹤、日晷与嘉量',54:'四向开门、单檐攒尖、藻井、宝座、无为匾、宝盝、自鸣钟和铜壶滴漏',55:'东次间双扇门及直棂窗',60:'重檐盝顶、四边围脊和白石栏',177:'前殿方柱、两处卷棚抱厦',347:'上下两层、黑色瓦顶和绿色剪边'}
    typ={'xie':'歇山','gable':'硬山','peak':'攒尖','hip':'庑殿','lu':'盝顶'}
    sites=read('sites');built={r[0]:r for r in read('built')};rows=[]
    assert len(built)==329 and set(map(int,sites))==set(range(1,393))
    for i in range(1,393):
        rec=sites[str(i)]
        district=rec['district'];nm=rec['name'];details0=details.get(i,'')
        whn=['','',''];shape=''
        if i in built:
            r=built[i];tag='A'+district[:2]
            typology='专项补建'if i in details else '按台基与类型补建'
            shape=('重檐' if r[9] else '单檐')+typ[r[8]]
            whn=r[5:8]
            if i==177:shape='歇山附卷棚抱厦'
            if i==347:shape='楼阁，黑琉璃瓦绿剪边'
        elif i==1:
            tag='G03 / G04';typology='专项补建';shape='重檐歇山';whn=['','',9];details0='门楼、铜狮、石亭、石匮及周边栏杆'
        elif 79<=i<=136:
            tag='W00'if i<=108 else'E01 至 E07';typology='原件片区整合';details0='原台基索引仅作定位。以六宫原件替代该片区的占位体。'
        elif i in (57,58,59):
            tag='S12';typology='原件保留';details0='高台甬路'
        elif i==310:
            tag='S18 / S39 / S39A / S39B';typology='原件保留';details0='九龙壁及琉璃构件'
        else:raise ValueError(i)
        rows.append([i,nm,district[2:].strip(),tag,typology,*[round(float(rec[u]),4)for u in 'xyz'],*whn,shape,details0])
    csvout('补建索引',['原基址编号','原基址名称','片区','构件组','处理方式','原基址 X（米）','原基址 Y（米）','原基面 Z（米）','拟配柱网面阔（米）','拟配柱网进深（米）','拟配面阔间数','模型形制','备注'],rows)
def clearance():
    a=np.load(ROOT/'collision'/'dense.npy')
    st=sorted(p.stem for p in (ROOT/'collision').glob('stat_*.json'))
    assert len(st)==18
    v=[read('collision/'+k)for k in st];assert not sum(i['hits']for i in v)
    ds=float(np.linalg.norm(np.diff(a[:,1:4],axis=0),axis=1).max())
    near=sorted([i['nearest'][:3]for i in v if i['nearest']])
    out=dict(points=len(a),maxGap=ds,shots=len(NAMES),groups=len(st),nearest=near)
    store('checks/summarybvh',out);print(out)
if __name__=='__main__':
    plots();pathdata();trace();clearance()
