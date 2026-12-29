import bpy, sys, os, math, re, time, collections, mathutils, numpy as np
from pathlib import Path
from mathutils import Matrix,Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from job import *
def wallremove(b,pad=0):
    x=(b[0]+b[3])/2;y=(b[1]+b[4])/2
    return (67.0-pad <x<175.4+pad and 207.2-pad<y<370.3+pad) or (-176-pad<x<-70+pad and 207.2-pad<y<370+pad)
def treeZone(b):
    x=(b[0]+b[3])/2;y=(b[1]+b[4])/2
    if abs(x)>380 or abs(y)>479:return '环城'
    if wallremove(b,0):return '西苑' if x<0 else '东苑'
    if y<-250:return '南苑'
    if y<105:return '中段'
    if abs(x)<80 and y>330:return '御苑'
    if abs(x)<80:return '内廷'
    return '西路' if x<0 else '东路'
def process(i):
    print('OPEN',i,flush=True)
    bg=str(SOURCE/(FILES[i]+'.blend'))
    bpy.ops.wm.open_mainfile(filepath=bg,load_ui=False,use_scripts=False)
    sc=bpy.data.scenes[0];bpy.context.window.scene=sc
    # Original SCENE, never saved. Copy only physical objects needed in the installation.
    prefix=IDS[i]
    tops={}; allO=[]
    tasks=collections.defaultdict(list)
    stat=collections.Counter()
    tab={o[0]:o for o in read('obs'+str(i))}
    skipwalls=set(); skiptrees=set()
    sites={}
    if i==0:
        for nm,t in tab.items():
            if nm.startswith('宫墙 ') and wallremove(t[3]):skipwalls.add(nm[3:6])
            if nm.startswith('T') and t[4][0][:2] in ('40','41','42','43','44','45') and wallremove(t[3],-.1):
                skiptrees.add(nm[:4])
            if re.search(' · 浅基$',nm) and nm[:3].isdigit():
                b=t[3]
                sites[int(nm[:3])]={'name':nm[4:-5].strip(' ·浅基'), 'foot':b, 'index':int(nm[:3])}
        for nm,t in tab.items():
            if nm[:3].isdigit() and 11<=int(t[4][0][:2])<=19 and not nm.endswith('浅基'):
                o=sc.objects[nm]; rec=sites[int(nm[:3])]
                rec.update(name=nm[4:],b=t[3],x=o.get('东_m'),y=o.get('北_m'),z=o.get('基面_m'),district=t[4][0])
        store('sites',sites)
    groups={}
    def add(code,label,o,child=''):
        if code not in groups:
            c=bpy.data.collections.new(prefix+code+' · '+label)
            groups[code]=c
        c=groups[code]
        if child:
            key=(code,child)
            if key not in tops:
                tops[key]=bpy.data.collections.new(prefix+code+' '+child)
                c.children.link(tops[key])
            c=tops[key]
        c.objects.link(o)
        stat[code]+=1
    def one(o,top,sub):
        if o.type not in {'MESH','CURVE','FONT','SURFACE'} or o.hide_render:return
        t=tab[o.name];b=t[3];nm=o.name
        if i==0:
            if not top[:2].isdigit():return
            key=int(top[:2]);pre=top[:2];lbl=top[2:].strip()
            if key in (0,7,9,49) or top.startswith('10  中和殿与'):return
            if key==14 and 79<=int(nm[:3])<=136:return
            if key==20 and 79<=int(nm[:3])<=136:return
            if key in (32,33):
                if nm[3:6] in skipwalls:return
                if wallremove(b,-.5):return
                if b[1]>70:pre+='N'
                else:pre+='S'
            if key==36:
                pre=top[:3];lbl=top[3:].strip(' ·')
                if pre=='36A':
                    if nm.startswith('太和殿'):return
                    pre+='N' if b[1]>0 else 'S'
                if pre in ('36C','36D'):
                    pre+='N' if b[1]>-20 else 'M' if b[1]>-108 else 'S'
            if key==39 and top[2] in 'AB':pre=top[:3];lbl=top[3:].strip()
            if key in (40,41,42,43,44,45,46):
                if nm[:4] in skiptrees or wallremove(b,-.5):return
                zone=treeZone(b)
                kind='枝'
                if '花与蕾' in nm or '花冠' in nm or t[7] and 'NODES' in t[7]:kind='花'
                elif '叶' in nm or '柳条' in nm:kind='叶'
                elif key in (40,46):kind='植'
                if key in (43,44,45) and kind=='花': pass
                pre+=zone+kind
                lbl=top[2:].strip()
            if key==10:pre='10';lbl='中和殿 · 石座'
            if key==8:lbl='太和殿 · 地下磉墩'
            add(pre,lbl,o, sub if key==10 else '')
            return
        if i in [1,4]:
            if not top.startswith(('XLG','ZHD')):return
            if sub[:2].isdigit() and i==1 and int(sub[:2])<=3:return
            if i==1:code=sub[:2];label=sub[2:].strip()
            else:
                code='00';label='六院原位'
            add(code,label,o,sub if i==4 else '')
        elif i in (2,3,5):
            if not top[:2].isdigit() or top[:2]=='90':return
            k=int(top[:2])
            if k in (21,25):return
            if i in (2,3) and k==1 and b[2]<-.18:
                # Refit only the stair and platform solids that reached into the old stepped terrace.
                # Draw eave and foot-height relationships from the source; the upper platform is continuous under the 3 halls.
                if '踏跺' in sub or '御路' in nm or '雕边' in nm or '垂带' in nm:
                    zp=-.12 if i==2 else 0.; r=(OFF[i][2]+zp-ZDECK)/(1.23 if i==2 else 1.24)
                    o.matrix_world=Matrix.Translation((0,0,zp))@Matrix.Diagonal((1,1,r,1))@Matrix.Translation((0,0,-zp))@o.matrix_world
            if i==2 and k==22 and b[5]<6 and b[1]<-19.1 and '匾' not in nm:
                o.location.z+=ZDECK-(OFF[i][2]-1.35)
            if i==2 and k==4 and nm.startswith('六抹槅扇 '):
                # Open each leaf on its own jamb. The six leaves fold into banks inside the threshold.
                m=re.match(r'六抹槅扇 (\d+)-(\d+)',nm)
                bay,leaf=map(int,m.groups())
                isfront=b[1]<0
                if (isfront and bay in (4,5,6)) or (not isfront and bay in (3,4,6,7)):
                    cen=(b[0]+b[3])/2; y=(b[1]+b[4])/2
                    xs=[t0[3][a]for t0 in tab.values() if t0[0].startswith('六抹槅扇 %02d-'%bay)and (t0[3][1]<0)==isfront for a in (0,3)]
                    sign=1 if cen>(max(xs)+min(xs))/2 else -1
                    edge=max(xs)if sign>0 else min(xs)
                    j=round(abs(cen-edge)/(b[3]-b[0])-.5)
                    target=Vector((edge-sign*(.13+j*.255),y+(.60 if isfront else -.60),2.34))
                    p=Vector((cen,y,2.34))
                    theta=math.radians(-90*sign*(1 if isfront else -1)*(-1 if j%2 else 1))
                    o.matrix_world=Matrix.Translation(target)@Matrix.Rotation(theta,4,'Z')@Matrix.Translation(-p)@o.matrix_world
            code=top[:2];label=top[2:].strip()
            add(code,label,o, sub if sub!=top else '')
        else:return
        if any(OFF[i]):
            o.matrix_world=Matrix.Translation(OFF[i])@o.matrix_world
    seen=set()
    def walk(c,top,sub):
        if c.hide_render:return
        for o in c.objects:
            if o.name not in seen:
                seen.add(o.name)
                one(o,top,sub)
        for cc in c.children:walk(cc,top,cc.name if sub==top else sub)
    for c in sc.collection.children:walk(c,c.name,c.name)
    new=bpy.data.scenes.new(LIBS[i]+' · 原位部件')
    new.unit_settings.system='METRIC';new.unit_settings.scale_length=1
    for k in sorted(groups):new.collection.children.link(groups[k])
    new['来源']=FILES[i]+'.blend'
    new['装配位移米']=list(OFF[i])
    bpy.context.window.scene=new
    print('WRITE',i,sum(stat.values()),len(groups),flush=True)
    store('groups'+str(i),{IDS[i]+k:[g.name,stat[k]]for k,g in groups.items()})
    bpy.data.libraries.write(str(libpath(i)),{new},path_remap='RELATIVE',fake_user=True,compress=True)
    print('DONE',i,libpath(i).stat().st_size,flush=True)
for ii in sys.argv[sys.argv.index('--')+1:]:process(int(ii))
