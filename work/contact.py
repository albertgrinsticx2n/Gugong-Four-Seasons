"""An offline contact print of existing Blender render tests with the exact path under the frame."""
import re,json,sys,os
from job import *
from atlas import flight,diagram,river
from urllib.parse import quote
rows=[]
def add(f,p):
    src=ROOT/p
    assert src.is_file(),src
    rows.append([int(f),os.path.relpath(src,ROOT/'checks').replace('\\','/')])
def edge(j,f):add(f,f'footage/edges/s{j:02d}_{f:05d}.png')
def sketch(name,t):add(round(t*60)+1,'study/%s-%05d.png'%(name,round(t*100)))
def close(f):add(f,'footage/stone/s01_%05d.png'%f)
def render(test=False):
    rows.clear()
    add(1,'footage/raw/g_00001.png')
    for t in [1.57,4.8,9.01,10.4]:sketch('pfx',t)
    close(727);sketch('bfx',14.59)
    edge(1,980);close(1192);close(1287);edge(2,1359);edge(2,1589);edge(2,2031)
    edge(3,2129);edge(3,2342);sketch('reel3',41.80)
    add(round(45.69*60)+1,PROJECT/'剧照'/'太和殿·蟠龙藻井.png')
    edge(3,2841);edge(4,3032);edge(4,3162);edge(4,3265)
    edge(4,3521);edge(4,3602);edge(5,3683);edge(5,3913);edge(5,4105)
    edge(6,4281);edge(6,4449)
    for f in [4516,4632,4778,4887,5029,5294,5437,5550]:edge(7,f)
    for f in [5607,5687,5850,5960,6024]:edge(8,f)
    for f in [6232,6386]:edge(9,f)
    for f in [6499,6763,6960]:edge(10,f)
    if test:
        avail=sorted((ROOT/'footage'/'raw').glob('g_*.png'))
        for row in rows:
            img=ROOT/'footage'/'raw'/('g_%05d.png'%row[0])
            if img.is_file()and img.stat().st_size>100000:
                row[1]='../footage/raw/'+img.name
    t=(ROOT/'player.template').read_text(encoding='utf8')
    d,line=flight()
    for k,v in dict(PATH_DATA=d,TRACK_LINE=line,WATER_LINE=river(),ROOF_PLAN=diagram()).items():
        t=t.replace('@@'+k+'@@',v)
    t=t.replace('紫禁城飞行导览','三维试光画面').replace('一镜穿行　四季昼夜','四季昼夜　分镜校样').replace('宫阙四时　·　飞行导览','宫阙四时　·　分镜校样')
    t=re.sub('<div class="actions">.*?</div>','<div class="actions"><span>分镜校样　·　共 '+str(len(rows))+' 幅</span></div>',t,1)
    t=re.sub('<video .*?<div class="under">','<img id="film" alt="宫阙四时 · 某一时刻的 Blender 试光画面"></figure><div class="under">',t,1,flags=re.S)
    t=re.sub('<div class="more">.*?</div>','<div class="more"><span id="seq"></span><button id="full">全屏　⤢</button></div>',t,1)
    t=re.sub('<footer>.*?</footer>','<footer>这些是 Blender 渲染测试图，部分画面采用了较少的采样。成片渲染中，镜位、细节与灯光以最终 MP4 为准。用左右方向键可以逐张查看。</footer>',t,1,flags=re.S)
    t=t.replace('</style>', '#film{display:block;width:100%;height:100%;object-fit:contain;cursor:pointer;user-select:none}#seq{color:#cca969;font:14px Consolas,monospace}#film:fullscreen{background:#070806} </style>')
    t=t.replace('const route=','const stills='+json.dumps(rows,ensure_ascii=False)+';\nconst route=')
    t=t[:t.index('function play(){')]+"""
let selected=0;
function slide(n){
 selected=(n+stills.length)%stills.length;
 const [frame,path]=stills[selected];show((frame-1)/60);
 film.src=path;
 film.alt=byId('shot').textContent+' · 分镜校样';
 byId('seq').textContent=String(selected+1).padStart(2,'0')+' / '+stills.length;
}
function jump(sec){
 let i=stills.findIndex(([f])=>f>=Math.round(sec*60)+1);
 slide(i<0?stills.length-1:i);
}
byId('prev').onclick=()=>slide(selected-1);
byId('next').onclick=()=>slide(selected+1);
film.onclick=()=>slide(selected+1);
byId('full').onclick=()=>film.requestFullscreen?.();
document.addEventListener('keydown',e=>{
 if(e.key==='ArrowRight')slide(selected+1);
 if(e.key==='ArrowLeft')slide(selected-1);
});
"""+t[t.index('chapters.forEach(b=>b.onclick='):].replace('show(0);','slide(2);')
    assert '@@'not in t
    (ROOT/'checks'/'四时分镜.html').write_text(t,encoding='utf8')
    print('stills',len(rows))
if __name__=='__main__':render(True)
