"""Test the delivered local webpages in a clean temporary headless Chromium profile."""
from uicheck import *
import os,html,json,re
from pathlib import Path
BASE=r'''<!doctype html><meta charset="utf-8"><pre id="findings">Started</pre>
<iframe id="show" width="1390" height="980" src="@@SOURCE@@"></iframe>
<script>
'use strict';
let report=[],prefix=document.querySelector('pre'),w;
function print(s){report.push(s);prefix.textContent=JSON.stringify(report)}
const assert=(x,s)=>{if(!x)throw Error(s)};
const imgReady=im=>im.complete&&im.naturalWidth>0;
function waitUntil(ok){
 return new Promise((resolve,reject)=>{let n=0;const go=()=>{if(ok())resolve();else if(++n>600)reject(Error('Timed out'));else setTimeout(go,10)};go()});
}
async function audit(){
 w=document.getElementById('show').contentWindow;
 const d=w.document,$=id=>d.getElementById(id),qa=s=>Array.from(d.querySelectorAll(s));
 const text=id=>$(id).textContent;
 try{
 assert(d.title.includes('宫阙四时'),'page title');
 assert(d.documentElement.scrollWidth<=1392,'horizontal clipping');
 if($('film')){
    const player=$('film');player.muted=true;
    await waitUntil(()=>player.readyState>=1||player.error);
    assert(!player.error,'H.264 decoder');
    assert(player.videoWidth===1920&&player.videoHeight===1080,'dimensions');
    assert(Math.abs(player.duration-@@LENGTH@@)<.002,'duration');
    assert(qa('.chapters button').length===4,'seasons');
    assert(qa('g.location').length===10,'map');
    print(['format',player.videoWidth,player.videoHeight,player.duration]);
    $('cover').click();
    await waitUntil(()=>player.controls);
    player.pause();
    $('rate').click();assert(player.playbackRate===.5,'half rate');
    $('rate').click();assert(player.playbackRate===1,'normal rate');
    print('rate');
    const jump=async(e,t,expected)=>{
        e.dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
        player.pause();
        print(['seek',t,player.currentTime,player.seeking,player.readyState]);
        await waitUntil(()=>!player.seeking&&Math.abs(player.currentTime-t)<.07);
        assert(text('season')===expected,'season '+text('season')+' '+expected);
        assert(text('shot')&&text('meters')&&text('lens'),'readout');
        assert($('point').getAttribute('transform').includes('rotate'),'mapped');
        print([text('shot'),Math.round(player.currentTime*60)+1,text('meters')]);
    };
    await jump($('next'),3.7,'春');await jump($('prev'),0,'春');
    await jump(qa('g.location')[9],4.3,'春');
    if(@@LENGTH@@>115){
       for(let i=1;i<4;i++)await jump(qa('.chapters button')[i],[0,12.5,48.3,87.9][i],'春夏秋冬'[i]);
       await jump(qa('g.location')[0],96.28,'冬');
       await jump(qa('g.location')[4],57.55,'秋');
       await jump(qa('g.location')[6],31.18,'夏');
       const cut=[0,3.7,10.65,12.5,16.25,19.36,23.36,29.65,35.45,39.3,43.25,48.3,51.9,56.7,61.2,68.4,74.6,79.34,87.9,93.1,98.72,102.24,108.3];
       const pins=[96.28,91.46,74.5,63.7,57.55,52.33,31.18,19.45,15.1,4.3];
       const seasonAt=t=>t<12.5?'春':t<48.3?'夏':t<87.9?'秋':'冬';
       for(let i=0;i<pins.length;i++)await jump(qa('g.location')[i],pins[i],seasonAt(pins[i]));
       let all=new Set();
       await jump(qa('.chapters button')[0],0,'春');all.add(text('shot'));
       for(let k=1;k<cut.length;k++){
           await jump($('next'),cut[k],seasonAt(cut[k]));
           assert(!all.has(text('shot')),'same next title at '+k+' '+cut[k]+' '+text('shot'));
           all.add(text('shot')); assert(qa('.chapters [aria-current=step]').length===1,'chapter marker');
       }
       assert(all.size===23,'not all titles');
       for(let k=cut.length-2;k>=0;k--){
           await jump($('prev'),cut[k],seasonAt(cut[k]));
           assert(text('shot')===Array.from(all)[k],'reverse at '+cut[k]);
       }
       assert($('notice').hidden,'player error');
    }
 }else{
    let sequence=[],good=0;
    for(let i=0;i<12;i++){
        if(i%3===0)qa('nav button')[Math.floor(i/3)].click();
        else if(i%3===1)qa('#strip button')[1].click();
        else $('forward').click();
        const im=$('img');
        if(im.decode)await im.decode();
        assert(imgReady(im),'image '+i);
        if(@@LENGTH@@>115)assert(im.naturalWidth===1920&&im.naturalHeight===1080,'still format');
        assert($('count').textContent.startsWith(String(i+1).padStart(2,'0')),'still number '+i);
        assert(qa('#strip [aria-current=true]').length===1,'selection');
        assert($('open').href===im.src,'full image');
        sequence.push(im.src);
        print([text('place'),text('topic')]);
    }
    assert((new Set(sequence)).size===12,'unique stills');
    d.dispatchEvent(new w.KeyboardEvent('keydown',{key:'ArrowRight'}));
    assert(text('count').startsWith('01'),'keyboard wrap');
    $('back').click();assert(text('count').startsWith('12'),'reverse');
 }
 print('Passed');
 }catch(e){print(['failure',e.toString(),$('film')?.currentTime,$('film')?.seeking,$('film')?.readyState,$('film')?.error?.message])}
}
document.getElementById('show').addEventListener('load',audit,{once:true})
</script>'''
def probe(m,initial=False,verify_copy=False):
    proj=q/'relocate'/PROJECT.name if verify_copy else PROJECT
    src=proj/('殿内细览/细览.html'if m=='rooms'else '飞行导览.html')
    if initial:
        if m=='rooms':src=q/'roompreview.html'
        else:
            from atlas import writehtml
            writehtml(True)
            fd=q/'preview.html'
            prev=fd.read_text(encoding='utf8')
            prev=prev.replace((ROOT/'encode'/'mix_1.mp4').as_uri(),(ROOT/'encode'/'宫阙四时_午门_1080p60.mp4').as_uri())
            src=q/'videocontrol.html';src.write_text(prev,encoding='utf8')
    assert src.is_file()
    with tempfile.TemporaryDirectory(dir=q,ignore_cleanup_errors=True)as temp:
        p=Path(temp)/'test.html';p.write_text(BASE.replace('@@SOURCE@@',src.as_uri()).replace('@@LENGTH@@','12.1'if initial else'116'),encoding='utf8')
        cmd=[shutil.which('node') or 'node',str(ROOT/'run_local_test.cjs'),p.as_uri()]
        proc=subprocess.run(cmd,capture_output=True,timeout=95,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        body=proc.stdout.decode('utf8',errors='replace')
        assert body,proc.stderr[-460:]
        answer=html.unescape(body)
        print(answer,flush=True)
        path='checks/web_'+('preview'if initial else'copy'if verify_copy else'release')+'_'+m
        if answer.startswith('['):store(path,json.loads(answer))
        assert 'Passed'in answer,(answer,proc.returncode)
if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else'release'
    for m in sys.argv[2:]or ('movie','rooms'):
        probe(m,mode=='test',mode=='copy')
