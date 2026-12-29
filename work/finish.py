import sys,os,bpy,math,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from job import *
from cinema import node, srgb, progress
def frame(t):return round(t*60)+1
def keys(n,values):
    for t,v in values:
        n.default_value=v
        n.keyframe_insert('default_value',frame=frame(t))
def val_input(s,v):
    if isinstance(v,bpy.types.NodeSocket):s.id_data.links.new(v,s)
    else:s.default_value=v
def ngroup(name):
    g=bpy.data.node_groups.new('四时 · '+name,'ShaderNodeTree')
    g['制作']='宫阙四时'
    return g
def inp(g,n,kind='NodeSocketColor',out=False):
    g.interface.new_socket(name=n,in_out='OUTPUT' if out else 'INPUT',socket_type=kind)
def setup(k,typ):
    g=ngroup(k)
    inp(g,'基色');inp(g,'光泽粗糙','NodeSocketFloat')
    inp(g,'颜色',out=True);inp(g,'细部','NodeSocketVector',True);inp(g,'粗糙度','NodeSocketFloat',True)
    a=node(g,'NodeGroupInput','原始表面',-1540,760)
    o=node(g,'NodeGroupOutput','饰面',1430,190)
    geo=node(g,'ShaderNodeNewGeometry','实尺度位置',-1550,220)
    p=geo.outputs['Position'];base=a.outputs[0];rough=a.outputs[1]
    def noise(n,s,d,ro,vec=p,pos=(-1150,0)):
        q=node(g,'ShaderNodeTexNoise',n,*pos)
        val_input(q.inputs['Vector'],vec);q.inputs['Scale'].default_value=s;q.inputs['Detail'].default_value=d
        q.inputs['Roughness'].default_value=ro
        return q.outputs[0]
    def mix(n,x,y,f,c,t,blend='MIX'):
        q=node(g,'ShaderNodeMixRGB',n,x,y);q.blend_type=blend
        val_input(q.inputs[0],f);val_input(q.inputs[1],c);val_input(q.inputs[2],t)
        return q.outputs[0]
    def ramp(n,x,y,fa,colors):
        q=node(g,'ShaderNodeValToRGB',n,x,y)
        val_input(q.inputs[0],fa)
        e=q.color_ramp.elements
        for i,(t,c) in enumerate(colors):
            j=e[i] if i<2 else e.new(t)
            j.position=t;j.color=srgb(c) if isinstance(c,str) else (c,c,c,1)
        return q.outputs[0]
    def mathop(op,f,v,name,x,y):
        q=node(g,'ShaderNodeMath',name,x,y);q.operation=op
        val_input(q.inputs[0],f);val_input(q.inputs[1],v)
        return q.outputs[0]
    def bump(n,x,y,f,d,strength,norm=None):
        q=node(g,'ShaderNodeBump',n,x,y)
        q.inputs['Distance'].default_value=d;q.inputs['Strength'].default_value=strength
        val_input(q.inputs['Height'],f)
        if norm:val_input(q.inputs['Normal'],norm)
        return q.outputs[0]
    def scale(vec,x,y,z):
        q=node(g,'ShaderNodeVectorMath','肌理方向',-1350,-380)
        q.operation='MULTIPLY';val_input(q.inputs[0],vec);q.inputs[1].default_value=(x,y,z)
        return q.outputs[0]
    if typ in ('square','court','walk','floor','marble','stone','slate','yard','quay'):
        flag=typ in ('square','walk','court','floor','marble','quay')
        fine=noise('砂眼',66,2,.68,p,(-1140,45))
        grain=noise('石英与云斑',3.7 if typ!='stone'else 5.6,5,.69,p,(-1140,335))
        patch=noise('雨痕',.274,6,.66,p,(-1140,-496))
        if flag:
            q=node(g,'ShaderNodeTexBrick','旧墁地',-830,920)
            q.offset=.5 if typ in ('square','walk','marble','quay')else 0
            v=p
            if typ=='quay':
                xyz=node(g,'ShaderNodeSeparateXYZ','驳岸坐标',-1660,1260)
                val_input(xyz.inputs[0],p)
                xy=mathop('ADD',xyz.outputs[0],mathop('MULTIPLY',xyz.outputs[1],.854,'纵岸',-1440,1240),'沿岸',-1240,1320)
                proj=node(g,'ShaderNodeCombineXYZ','立面投影',-993,1300)
                val_input(proj.inputs[0],xy);val_input(proj.inputs[1],xyz.outputs[2]);v=proj.outputs[0]
            val_input(q.inputs['Vector'],v)
            s={'square':(.555,.293,.0036),'court':(.516,.510,.0047),'walk':(.644,.367,.0032),'floor':(.666,.663,.0028),'marble':(2.14,1.22,.0022),'quay':(1.175,.377,.0092)}[typ]
            for nm,v in [('Scale',1.),('Mortar Size',s[2]),('Mortar Smooth',.61),('Bias',.0),('Brick Width',s[0]),('Row Height',s[1])]:q.inputs[nm].default_value=v
            q.inputs['Color1'].default_value=(.93,.91,.877,1)
            q.inputs['Color2'].default_value=(.65,.655,.658,1) if typ!='marble' else (.857,.865,.863,1)
            q.inputs['Mortar'].default_value=(.249,.241,.224,1) if typ!='marble' else (.52,.481,.435,1)
            base=mix('砖色分区',-405,903,1.,base,q.outputs[0],'MULTIPLY')
            h=mathop('SUBTRACT',1,q.outputs[1],'勾缝',-274,530)
        c1=ramp('水侵痕',-830,-475,patch,[(.29,.50),(.53,.93),(.69,1.)])
        c2=ramp('石花',-830,239,grain,[(.29,.59),(.51,.91),(.73,1.)])
        col=mix('岁月积尘',90,785,.85 if typ in ('square','court','walk') else .54,base,c1,'MULTIPLY')
        col=mix('自然风化',363,744,.78 if typ!='stone' else .55,col,c2,'MULTIPLY')
        norm=bump('细部凹凸',-430,43,fine,.0023,.43)
        norm=bump('石纹',-117,30,grain,.014,.44,norm)
        if flag:norm=bump('缝隙倒角',231,88,h,.0076,.68,norm)
        rough=mathop('ADD',mathop('MULTIPLY',grain,.19,'粗糙变化',-13,-348),.446 if typ in ('marble','floor','slate') else .62,'石材粗糙度',283,-267)
        if typ=='quay':
            hgt=mathop('ADD',xyz.outputs[2],mathop('MULTIPLY',patch,.54,'水渍尺度',-360,-650),'潮痕',-165,-670)
            rng=node(g,'ShaderNodeMapRange','水渍与青苔',41,-643)
            val_input(rng.inputs[0],hgt)
            for i,w in enumerate([-.96,-.26,1.,0.]):rng.inputs[i+1].default_value=w
            col=mix('苔色',786,530,rng.outputs[0],col,(.29,.351,.212,1),'MULTIPLY')
            rough=mix('湿痕',704,-248,rng.outputs[0],rough,(.233,.233,.233,1))
        if typ in ('square','court','walk','marble','yard','stone','floor'):
            # Broad patches of water retained after a summer shower. Smooth variation is keyed through the dark passage.
            wet=ramp('雨后水膜',-461,-484,patch,[(.32,.98),(.435,.89),(.54,.17),(.68,.0)])
            q=node(g,'ShaderNodeValue','夏雨',-194,-670)
            keys(q.outputs[0],[(0,.04),(11.5,.04),(14,.91),(30,.85),(36.7,.59),(46,.04),(80,.02)])
            mask=mathop('MULTIPLY',q.outputs[0],wet,'水膜分区',180,-634)
            if typ=='stone':mask=mathop('MULTIPLY',mask,.37,'石面残留',369,-574)
            col=mix('湿润深色',698,684,mask,col,(.56,.61,.66,1),'MULTIPLY')
            rough=mix('局部反射',676,-220,mask,rough,(.155,.155,.155,1))
    elif typ=='vermilion':
        big=noise('斑驳朱砂',.281,6,.68,p,(-1150,510));vec=scale(p,1,1,.139)
        streak=noise('檐下细雨',3.1,5,.612,vec,(-1050,-260))
        f=noise('砂灰颗粒',39.,3,.757,p,(-1080,108))
        u=ramp('层次',-722,601,big,[(.21,.55),(.4,.78),(.54,.88),(.75,.986)])
        v=ramp('流水灰渍',-695,-211,streak,[(.21,.44),(.38,.81),(.527,.979),(.74,1.)])
        col=mix('熟桐油地',-389,681,.86,base,u,'MULTIPLY')
        col=mix('压光不匀',-148,580,.52,col,v,'MULTIPLY')
        q=node(g,'ShaderNodeSeparateXYZ','相对墙脚',-850,-530)
        val_input(q.inputs[0],p)
        ft=mathop('ADD',q.outputs[2],mathop('MULTIPLY',big,1.51,'脚部漫湿',-585,-632),'高度扰动',-318,-562)
        rampn=node(g,'ShaderNodeMapRange','墙脚返碱',-64,-563)
        val_input(rampn.inputs[0],ft);rampn.inputs[1].default_value=1.74;rampn.inputs[2].default_value=2.52
        rampn.inputs[3].default_value=.41;rampn.inputs[4].default_value=.0
        col=mix('雨湿墙脚',265,616,rampn.outputs[0],col,(.47,.57,.56,1),'MULTIPLY')
        norm=bump('砂粒',-398,70,f,.0046,.56)
        norm=bump('灰浆抹子',289,112,streak,.012,.37,norm)
    elif typ in ('glaze','lacquer','bronze','wood','goldleaf'):
        glazed=typ=='glaze'
        scalev=scale(p,1,1,.162 if typ in ('wood','lacquer')else 1)
        f=noise('研磨细纹',44 if not glazed else 37,2,.679,scalev,(-1020,98))
        u=noise('窑变' if glazed else '氧化',1.69 if glazed else 4.26,5,.658,p,(-1090,480))
        aged=ramp('色差',-767,610,u,[(.26,.507),(.48,.818),(.7,1.)])
        col=mix('旧色',-462,624,.68 if glazed else .62,base,aged,'MULTIPLY')
        if typ=='bronze':
            green=ramp('孔雀石斑',-661,-427,u,[(.21,.982),(.361,.847),(.47,.271),(.584,.04)])
            col=mix('铜绿斑驳',36,548,green,col,(.051,.111,.088,1))
        if typ=='glaze':
            obj=node(g,'ShaderNodeObjectInfo','异窑随机',-642,-571)
            variation=ramp('间隔色差',-270,-551,obj.outputs['Random'],[(.01,.726),(.58,.979),(.95,1.)])
            col=mix('瓦片间',126,505,.7,col,variation,'MULTIPLY')
        strength=.16 if glazed or typ=='lacquer' else .345
        norm=bump('砂眼',-349,73,f,.0018 if glazed else .0024,strength)
        norm=bump('旧痕',12,54,u,.0034,.25,norm)
        rough=mathop('ADD',mathop('MULTIPLY',u,.305 if not glazed else .238,'反射分布',-193,-237),{'glaze':.169,'lacquer':.184,'bronze':.294,'wood':.34,'goldleaf':.154}[typ],'细光',105,-229)
    else:raise ValueError(typ)
    val_input(o.inputs[0],col);val_input(o.inputs[1],norm);val_input(o.inputs[2],rough)
    return g


def snow_group():
    g=ngroup('积雪 · 迎天面与迎风缘')
    inp(g,'底面');inp(g,'粗糙度','NodeSocketFloat');inp(g,'积雪量','NodeSocketFloat');inp(g,'色',out=True);inp(g,'粗糙度','NodeSocketFloat',True)
    a=node(g,'NodeGroupInput','表面',-1080,810);out=node(g,'NodeGroupOutput','表层',810,484)
    geo=node(g,'ShaderNodeNewGeometry','法线与坐标',-1190,263)
    nz=node(g,'ShaderNodeSeparateXYZ','朝上',-970,225)
    val_input(nz.inputs[0],geo.outputs['True Normal'])
    noise=node(g,'ShaderNodeTexNoise','风蚀积雪',-952,-33)
    val_input(noise.inputs[0],geo.outputs['Position']);noise.inputs['Scale'].default_value=2.89;noise.inputs['Detail'].default_value=5.;noise.inputs['Roughness'].default_value=.688
    def op(n,x,y,method,d,e):
        u=node(g,'ShaderNodeMath',n,x,y);u.operation=method;val_input(u.inputs[0],d);val_input(u.inputs[1],e);return u.outputs[0]
    var=op('雪絮',-667,98,'MULTIPLY',noise.outputs[0],.83)
    f=op('厚薄',-495,342,'ADD',nz.outputs[2],var)
    m=node(g,'ShaderNodeMapRange','坡度阈值',-275,338)
    val_input(m.inputs[0],f);m.inputs[1].default_value=.773;m.inputs[2].default_value=1.22;m.inputs[3].default_value=0;m.inputs[4].default_value=1
    vv=node(g,'ShaderNodeValue','立冬',-458,-71)
    keys(vv.outputs[0],[(0,0.),(86.,0.),(91.,1.),(116,1.)])
    f=op('时令',-72,86,'MULTIPLY',m.outputs[0],vv.outputs[0])
    f=op('残雪',106,216,'MULTIPLY',f,a.outputs[2])
    for idx,col in enumerate([(.835,.884,.988,1),(.865,.865,.865,1)]):
        q=node(g,'ShaderNodeMixRGB','雪色'if not idx else'雪质',450,702-idx*303)
        val_input(q.inputs[0],f);val_input(q.inputs[1],a.outputs[idx]);val_input(q.inputs[2],col);val_input(out.inputs[idx],q.outputs[0])
    return g
def mapped(mat,gcache):
    nt=mat.node_tree
    if not nt:return
    b=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not b:return
    k=mat.name;tag=mat.get('工种','')
    typ=None;base=None;snow=0
    if '广场 · 青墁' in k:typ='square';base='9a9792';snow=.89
    elif '庭院 · 方砖' in k or tag=='court':typ='court';base='94908a';snow=.89
    elif '石街 · 顺砖' in k:typ='walk';base='a3a19a';snow=.916
    elif '廊下 · 金砖' in k or tag=='floor':typ='floor';base='897d71';snow=.15
    elif re.search('地被 · 苔草|花池 · 泥土|土壤',k) or tag in ('grass',):snow=.95
    elif re.search('庭院墁地|澄浆砖',k):typ='yard';snow=.878
    elif ('云石 |' in k or '石作 · 青白石' in k or tag=='marble'):typ='marble';base='c8c5bb';snow=.79
    elif tag=='quay':typ='quay';base='938f84';snow=.46
    elif re.search('(^白石 |^云石 |^青白石 )',k):typ='stone';base='d0ccc0' if '白石 |'in k else 'c7c2b6';snow=.71
    elif re.search(r'石材 \||灰白压顶|券脸石|汉白玉|白石 ·|石作 ·|青白石 ·|青灰城砖|老化 ｜|白石阴面|石作 · 下碱|城砖|砖作 · 墨灰',k)or tag in ['stone','stone2','stone3','plinth']:
        typ='stone';snow=.64
        if '汉白玉 ·' in k and '｜'in k:base='d2cec3'
        if '青灰城砖' in k:snow=0.
    elif re.search('城垣 · 铁红|宫墙 · 朱|宫墙朱砂|墙体 · 红|库墙 · 红',k)or tag=='wall':
        typ='vermilion';base='9f3e30' if '城垣' in k else 'a53d30'
    elif re.search('黄釉|釉陶|琉璃黄|琉璃 · (明黄|[亮阴]|顶脊|瓦面|翠釉)|碧绿釉',k)or tag in ('tile','tileA','tileB','tileC','ridge','greenTile','roofGrey','roofPale'):
        typ='glaze';snow=.932
    elif re.search('朱漆 · 柱身|朱红漆|朱漆边梃|朱漆 ｜|漆作 · 朱|主体朱|朱红棂条|深朱地仗',k)or tag in ('red','red2','red3'):
        typ='lacquer'
        if '柱身' in k:base='ab3526'
    elif re.search('青铜|铸铜|包浆|铜缸|铜绿',k)or tag in ('bronze','bronze2','bronze3'):
        typ='bronze'
    elif re.search('明间 · .*金箔|贴金$|^鎏金$|铜叶|沥粉.*金|泥金罩色|真金|金柱|金漆',k)or tag in ('brass','gold'):
        typ='goldleaf'
    elif re.search('磨光金砖|铺地 · 方砖|金砖 [1-6]',k):typ='slate'
    elif re.search('原木|紫檀|赤褐|楠木|老红木|朱锦',k) or tag in ('root','wood'):typ='wood'
    if re.search('针叶|柏叶|鳞叶|叶 · 松柏|松针|常绿阔叶|细枝|树皮|新梢|bark',k)or tag in ('pine','pine2','root'):snow=.59
    if tag in ('oak','leaf'):snow=.72
    bc=b.inputs['Base Color'];rg=b.inputs['Roughness'];nn=b.inputs['Normal']
    def fetch(socket):
        if socket.is_linked:return socket.links[0].from_socket
        return socket.default_value[:] if socket.type=='RGBA' else socket.default_value
    rgb=fetch(bc) if base==None else srgb(base)
    rs=fetch(rg)
    if typ!=None:
        if typ not in gcache:gcache[typ]=setup(typ,typ)
        q=node(nt,'ShaderNodeGroup','实际米制纹理',b.location.x-505,b.location.y+153);q.node_tree=gcache[typ]
        val_input(q.inputs[0],rgb)
        val_input(q.inputs[1],rs)
        val_input(nn,q.outputs[1])
        rgb=q.outputs[0];rs=q.outputs[2]
        if typ=='glaze':
            b.inputs['Coat Weight'].default_value=.125
            b.inputs['Coat Roughness'].default_value=.224
    if snow:
        if 'snow'not in gcache:gcache['snow']=snow_group()
        q=node(nt,'ShaderNodeGroup','节候积雪',b.location.x-243,b.location.y+184);q.node_tree=gcache['snow']
        val_input(q.inputs[0],rgb);val_input(q.inputs[1],rs);val_input(q.inputs[2],snow)
        rgb=q.outputs[0];rs=q.outputs[1]
    if typ!=None or snow:val_input(bc,rgb);val_input(rg,rs)
    if re.search('槅扇 · 棂心暗衬|槅心 · 暖灰|窗纱 ·|槛窗 ·|棂纱|窗底|米黄纸|窗纸|窗绢|糊纸',k) or tag in ('pane','glass','room'):
        b.inputs['Emission Color'].default_value=(1,.374,.082,1)
        strength=.734 if tag in ('pane','glass')else 1.20
        obj=node(nt,'ShaderNodeObjectInfo','窗内明暗',b.location.x-730,b.location.y-447)
        rem=node(nt,'ShaderNodeMapRange','隔间亮度',b.location.x-510,b.location.y-442)
        val_input(rem.inputs[0],obj.outputs['Random']);rem.inputs[3].default_value=.248;rem.inputs[4].default_value=1.28
        pulse=node(nt,'ShaderNodeMath','掌灯',b.location.x-293,b.location.y-514);pulse.operation='MULTIPLY'
        val_input(pulse.inputs[0],rem.outputs[0])
        keys(pulse.inputs[1],[(0,0),(76.0,0),(83.4,.042),(91,.25*strength),(96,.685*strength),(105,1.17*strength),(116,1.18*strength)])
        val_input(b.inputs['Emission Strength'],pulse.outputs[0])
    if re.search('扇叶|^新叶|叶 · 新绿|柳芽|春叶|秋叶|^花树叶',k) or tag in ('oak','leaf','chart'):
        j=sum(ord(w)for w in k)%5
        orange=srgb((['e7ab26','f6d846','dda01f','c98627','f6c944'] if '扇叶' in k or tag=='leaf' else ['a74e21','cd7327','d29237','97462e','eaaf3b'])[j])
        fresh=srgb(['4e8520','467316','76952f','708c35','428132'][j])
        for p in [bs for bs in nt.nodes if bs.type in ('BSDF_TRANSLUCENT','BSDF_PRINCIPLED')]:
            inp0=p.inputs[0]
            init=fetch(inp0)
            co=node(nt,'ShaderNodeRGB','春夏秋',p.location.x-760,p.location.y+80)
            keys(co.outputs[0],[(0,fresh),(30.,fresh),(47.,orange),(83.,orange),(95.,srgb('7f6b42'))])
            mx=node(nt,'ShaderNodeMixRGB','叶色过渡',p.location.x-271,p.location.y+34)
            keys(mx.inputs[0],[(0,.0),(12.,.0),(16.,.78),(38.,.83),(50.,.964),(86.,.976)])
            val_input(mx.inputs[1],init);val_input(mx.inputs[2],co.outputs[0]);val_input(inp0,mx.outputs[0])
def process(i):
    clean=ROOT/'cleanlibs'/libpath(i).name
    progress('开始',i,clean.name)
    bpy.ops.wm.open_mainfile(filepath=str(clean),load_ui=False,use_scripts=False)
    bpy.context.preferences.filepaths.save_version=0
    if i==4:
        from roofrepair import repair
        repair()
    if i==0:
        bank=bpy.data.materials['深青石 | shale'].copy()
        bank.name='石帮 · 斧剁青条石';bank['工种']='quay'
        for nm in ('内金水河 · 石帮及压顶','内外驳岸 · 石砌'):
            for slot in bpy.data.objects[nm].material_slots:
                if slot.material and slot.material.name=='深青石 | shale':
                    slot.link='OBJECT';slot.material=bank
        # The source spring layout carries shallow placeholder foundations through both detailed inner courts.
        # Bury these prisms and walk surfaces underneath the more accurate pavements without touching the source file.
        for nm in ('院墙 · 勒脚与砖芯','宫巷与甬道','园圃 · 整地范围','庭院 · 砖地','场地土体 · 浅基预留'):
            o=bpy.data.objects[nm];me=o.data;m=o.matrix_world;mi=m.inverted_safe()
            count=0
            for v in me.vertices:
                x,y,z=m@v.co
                if (66.72<=x<=175.24 or -175.0<=x<=-70.94) and 206.51<=y<=370.58:
                    cap=1.414 if x>0 else min(1.43,1.16+(y-206)*.002)
                    if z>cap:
                        v.co=mi@__import__('mathutils').Vector((x,y,cap+.067*(z-cap)));count+=1
            me.update()
            progress('退让原有勒脚',nm,count)
    cache={}
    for m in bpy.data.materials:
        if m.library is None:mapped(m,cache)
    if i==4:
        for k in ['西内 · 米黄纸','西内 · 棂纱']:
            sheet=bpy.data.materials[k].copy()
            sheet.name=k+' · 纸张与陈设'
            p=next(n for n in sheet.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength']
            for l in list(p.links):sheet.node_tree.links.remove(l)
            p.default_value=0.
            for o in list(bpy.data.objects):
                if '书案'in o.name or '木炕'in o.name or '文具'in o.name or '书匣'in o.name:
                    for slot in list(o.material_slots):
                        if slot.material and slot.material.name==k:
                            slot.link='OBJECT';slot.material=sheet
        paper=bpy.data.materials['西内 · 窗底'].copy()
        paper.name='西内 · 启扇内侧 · 纸背'
        p=next(n for n in paper.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength']
        if p.is_linked:
            src=p.links[0].from_socket
            mul=node(paper.node_tree,'ShaderNodeMath','纸背透光',-81,-163)
            mul.operation='MULTIPLY';val_input(mul.inputs[0],src);val_input(mul.inputs[1],.204)
            val_input(p,mul.outputs[0])
        for nm in ['CX1 槅扇门.002','CX1 槅扇门.003']:
            q=bpy.data.objects[nm];q.material_slots[0].link='OBJECT';q.material_slots[0].material=paper
    progress('材质',i,len(bpy.data.materials),len(cache))
    if i==7:
        for li in bpy.data.libraries:
            assert li.filepath.startswith('//') and len(li.filepath)>4
    s=bpy.context.scene
    s.frame_end=6960;s.frame_start=1;s.frame_set(1);s.render.fps=60;s.render.fps_base=1
    s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
    bpy.ops.wm.save_as_mainfile(filepath=str(libpath(i)),check_existing=False,compress=True,relative_remap=False)
    progress('完成',i)
if __name__=='__main__':
    for i in sys.argv[sys.argv.index('--')+1:]:process(int(i))
