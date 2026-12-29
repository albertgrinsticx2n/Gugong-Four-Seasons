from flying import *
from shotdefs import bounds
from math import tan
import shutil
# Previous season and next season overlap inside gateways and under the deep eaves.
CROSS=[(11.32,12.49),(38.71,48.25),(72.67,81.23),(86.24,91.13),(93.42,103.36)]
# asset · sun azimuth (from east) · physical elevation · energy · color · angular diameter · sky multiplier · cloud stretching
SKIES=[
('sunflowers',-34.,24.,4.74,(1,.776,.527),1.27,.33,1.19),
('sunflowers',-131.,43.06,4.54,(1,.933,.799),.94,.40,1.),
('kloppenheim_06',-156.2,19.3,5.56,(1,.609,.296),1.45,.274,1.),
('grasslands_sunset',-168.,6.12,4.08,(1.,.391,.137),1.25,.281,.567),
('qwantani_dusk_2',-176.,11.8,1.02,(1.,.523,.309),6.6,.204,1.),
('qwantani_dusk_1',-42.,35.45,.421,(.458,.662,1.),4.4,.069,1.)]
LABEL=['春晓','雨霁','秋光','落霞','雪暮','夜月']
def angle(az,el):
    a,e=radians(az),radians(el)
    return (cos(a)*cos(e),sin(a)*cos(e),sin(e))
def skydome(s,j):
    f1,f2=bounds(j)
    begin=(f1-1)/60-.15;end=(f2-1)/60+.15
    lo=sum(x[1]<begin for x in CROSS)
    hi=sum(x[0]<end for x in CROSS)
    c=newcol('光影 · 太阳与月色',s.collection)
    w=bpy.data.worlds.new('天色 · 连续季候')
    w.use_nodes=True;s.world=w
    if hasattr(w.cycles,'sample_map_resolution'):w.cycles.sample_map_resolution=768
    nt=w.node_tree;nt.nodes.clear();wire=nt.links.new
    coord=node(nt,'ShaderNodeTexCoord','天球方向',-2310,25).outputs['Generated']
    vert=node(nt,'ShaderNodeSeparateXYZ','天空高度',-2070,380);val_input(vert.inputs[0],coord)
    z=vert.outputs[2]
    eye=node(nt,'ShaderNodeLightPath','相机射线',-400,540).outputs['Is Camera Ray']
    def op(n,x,y,s,a,b,limit=False):
        u=node(nt,'ShaderNodeMath',n,x,y);u.operation=s;u.use_clamp=limit
        val_input(u.inputs[0],a);val_input(u.inputs[1],b);return u.outputs[0]
    def vec(n,x,y,s,a,b):
        u=node(nt,'ShaderNodeVectorMath',n,x,y);u.operation=s
        val_input(u.inputs[0],a)
        val_input(u.inputs[3] if s=='SCALE'else u.inputs[1],b)
        return u.outputs[1] if s in ('DISTANCE','DOT_PRODUCT')else u.outputs[0]
    def mix(n,x,y,s,a,b,f=1):
        m=node(nt,'ShaderNodeMixRGB',n,x,y);m.blend_type=s
        val_input(m.inputs[0],f);val_input(m.inputs[1],a);val_input(m.inputs[2],b)
        return m.outputs[0]
    def ramp(t,cs,n,x,y):
        q=node(nt,'ShaderNodeValToRGB',n,x,y)
        val_input(q.inputs[0],t)
        e=q.color_ramp.elements
        for i,(f,v)in enumerate(cs):
            stop=e[i]if i<2 else e.new(f);stop.position=f
            stop.color=(*v,1.) if isinstance(v,tuple) else (v,v,v,1.)
        return q.outputs[0]
    def hdri(name,az,scale,x,y):
        m=read('sky')[name]
        true=vec('云层仰角',x,y,'MULTIPLY',coord,(1,1,scale))
        u=node(nt,'ShaderNodeVectorRotate','天空朝向',x+220,y);u.rotation_type='Z_AXIS'
        if name=='the_sky_is_on_fire':
            # Metered peak is a streetlamp, actual western light is at -58 degrees.
            true=vec('避开地平线',x+60,y-230,'ADD',true,(0,0,.035))
        u.inputs['Angle'].default_value=radians((-58.4 if name=='the_sky_is_on_fire'else m['az'])-az)
        val_input(u.inputs[0],true)
        src=next((ROOT/'sky').glob(name+'_*4k.hdr'))
        home=PROJECT/'天光';home.mkdir(exist_ok=True)
        fp=home/src.name
        if not fp.is_file():shutil.copy2(src,fp)
        q=node(nt,'ShaderNodeTexEnvironment','全景 · '+name,x+451,y)
        q.image=bpy.data.images.load(str(fp),check_existing=True)
        val_input(q.inputs[0],u.outputs[0])
        return vec('全景亮度归一',x+709,y,'SCALE',q.outputs[0],1/m['quant'][2])
    prev=None
    for ii in range(lo,hi+1):
        name,az,el,power,color,rad,sky,scale=SKIES[ii]
        y=-(ii-lo)*1260
        q=hdri(name,az,scale,-2050,y)
        if ii==0:
            q=vec('春寒',-1110,y,'MULTIPLY',q,(.976,.998,1.042))
        elif ii==1:
            q=vec('雨后天青',-1110,y,'MULTIPLY',q,(.934,1.,1.065))
        elif ii==2:
            q=vec('金秋',-1110,y,'MULTIPLY',q,(1.071,.992,.937))
        elif ii==3:
            # retain the sun and its spill, add higher evening cirrus
            h=hdri('the_sky_is_on_fire',-168.8,.714,-2050,y-409)
            cc=ramp(z,[(0,(3.77,1.00,.338)),(.095,(3.01,1.117,.352)),(.237,(1.68,.863,.792)),(.427,(.708,.657,1.207)),(.7,(.426,.487,.938))],'紫霞渐变',-1370,y-749)
            u=vec('天火',-1090,y,'MULTIPLY',q,cc)
            H=ramp(z,[(0,.0),(.070,.015),(.101,.37),(.215,.52),(.33,.446),(.75,.231)],'薄暮高云',-1040,y-724)
            v=vec('云边余霞',-1030,y-388,'MULTIPLY',h,(1.79,.912,.817))
            q=mix('云际',-796,y,'MIX',u,v,H)
            ds=vec('离日角',-985,y-932,'DISTANCE',coord,angle(az,el))
            ds=ramp(ds,[(0,1.),(.043,.54),(.136,.2),(.411,.012),(.56,0)],'落日辉光',-711,y-547)
            band=ramp(z,[(0,.996),(.061,.996),(.078,.762),(.091,.107),(.097,.0)],'落日 · 地气',-533,y-845)
            q=mix('余晖 · 低空云层',-502,y,'MIX',q,(2.908,1.125,.739,1.),band)
            q=mix('暖穹',-304,y,'ADD',q,(3.42,1.855,.387,1),ds)
        elif ii==4:
            cc=ramp(z,[(0,(1.047,.889,1.02)),(.106,(.852,.847,1.08)),(.33,(.571,.68,1.071)),(.71,(.441,.583,1.14))],'霜蓝',-1340,y-351)
            q=vec('暮紫',-1030,y,'MULTIPLY',q,cc)
        elif ii==5:
            cc=ramp(z,[(0,(.402,.715,1.61)),(.075,(.302,.531,1.273)),(.21,(.173,.33,.786)),(.51,(.081,.186,.533)),(.8,(.066,.136,.452))],'月色',-1320,y-405)
            q=vec('群青',-1099,y,'MULTIPLY',q,cc)
            ds=vec('望月方位',-1781,y-745,'DISTANCE',coord,angle(70.75,3.52))
            moon=op('月轮',-1383,y-730,'LESS_THAN',ds,.0143)
            rock=node(nt,'ShaderNodeTexNoise','月海',-1825,y-1048)
            val_input(rock.inputs[0],coord);rock.inputs['Scale'].default_value=195;rock.inputs['Detail'].default_value=4.2
            crater=ramp(rock.outputs[0],[(.27,.153),(.477,.411),(.554,.82),(.696,.962)],'月面',-1533,y-1005)
            halo=ramp(ds,[(0,1.),(.0143,.674),(.03,.217),(.074,.066),(.176,.006),(.25,0)],'月晕',-1088,y-634)
            q=mix('月华',-815,y-31,'ADD',q,(4.583,4.836,5.82,1.),halo)
            q=mix('霜月',-532,y-90,'ADD',q,(51.8,46.1,34.3,1.),op('月相',-920,y-911,'MULTIPLY',moon,crater))
            vv=node(nt,'ShaderNodeTexVoronoi','微星',-1881,y-140)
            vv.distance='EUCLIDEAN';vv.feature='F1';vv.inputs['Scale'].default_value=89.
            val_input(vv.inputs[0],coord)
            stars=ramp(vv.outputs['Distance'],[(.0,1.),(.018,.8),(.051,0)],'星点',-826,y-317)
            q=mix('星空',-302,y-146,'ADD',q,(4.8,5.51,7.47,1.),stars)
        if ii in (0,1,2,4):
            # Fade the lower edge of each pure-sky panorama into the same air as the ridges.
            base=[(.541,.61,.723,1),(.514,.689,.883,1),(.512,.49,.472,1),0,(.233,.276,.427,1)][ii]
            bt=ramp(z,[(0,.98),(.038,.93),(.069,.77),(.121,.36),(.191,.055),(.24,0)],'低空薄霭',-964,y-948)
            q=mix('远空散射',-513,y,'MIX',q,tuple(u/sky for u in base[:3])+(1.,),bt)
        qlim=vec('柔和天空反射',-68,y-327,'MINIMUM',q,(5.94,5.94,5.94))
        q=mix(LABEL[ii]+'全景',160,y,'MIX',qlim,q,eye)
        q=vec(LABEL[ii]+'强度',376,y,'SCALE',q,sky)
        q=vec('限制直视高光',557,y,'MINIMUM',q,(193.,138.,83.))
        if prev is None:prev=q
        else:
            trans=node(nt,'ShaderNodeMixRGB',LABEL[ii-1]+' → '+LABEL[ii],723+ii*70,y+461)
            val_input(trans.inputs[1],prev);val_input(trans.inputs[2],q)
            a,b=CROSS[ii-1]
            keys(trans.inputs[0],[(a,0.),(b,1.)]);prev=trans.outputs[0]
        ob=sun(c,az,el,power,color,rad,name=LABEL[ii]+' · 直射')
        env=[]
        if ii:env.extend([(CROSS[ii-1][0],0.),(CROSS[ii-1][1],power)])
        if ii<len(CROSS):env.extend([(CROSS[ii][0],power),(CROSS[ii][1],0.)])
        if env:envelope(ob.data,'energy',env)
    bg=node(nt,'ShaderNodeBackground','天光',1440,120+y)
    val_input(bg.inputs[0],prev);val_input(bg.inputs[1],1.)
    out=node(nt,'ShaderNodeOutputWorld','世界输出',1680,120+y)
    wire(bg.outputs[0],out.inputs[0])
def grade(s):
    d,col,glare=air(s,1670,(.561,.654,.787,1),.061,1.31)
    nt=s.compositing_node_group
    # Ease long distances towards a lower-density layer so that successive ridgelines retain contrast.
    divide=nt.nodes.get('能见距离')
    comp=node(nt,'ShaderNodeMath','高空气层',-740,-120);comp.operation='MULTIPLY'
    val_input(comp.inputs[0],divide.outputs[0]);val_input(comp.inputs[1],.178)
    plus=node(nt,'ShaderNodeMath','抬升高度',-560,-135);plus.operation='ADD'
    val_input(plus.inputs[0],comp.outputs[0]);val_input(plus.inputs[1],1.)
    height=node(nt,'ShaderNodeMath','空气厚度',-376,-237);height.operation='DIVIDE'
    val_input(height.inputs[0],divide.outputs[0]);val_input(height.inputs[1],plus.outputs[0])
    val_input(nt.nodes.get('传播距离').inputs[0],height.outputs[0])
    out=next(o for o in nt.nodes if o.type=='GROUP_OUTPUT')
    out.location.x+=302
    exposure=node(nt,'CompositorNodeExposure','暗适应与曝光',893,473)
    val_input(exposure.inputs['Image'],glare.outputs[0]);val_input(out.inputs[0],exposure.outputs[0])
    keys(exposure.inputs['Exposure'],[(0,-.13),(8.41,-.046),(10.84,-.047),(11.995,.384),(13.64,-.369),(20.94,-.332),(22.51,-.105),(24.,-.36),(32.,-.346),(35.3,-.321),(36.56,-.09),(37.96,.33),(41.22,.435),(45.74,.399),(48.73,.305),(50.51,.103),(52.2,-.128),(56.,-.099),(63.,-.107),(68.53,-.05),(69.67,.315),(72.77,.386),(76.1,-.105),(79.6,-.11),(82.6,-.126),(85.58,-.067),(90.,.172),(92.37,.391),(94.44,.216),(97.5,.204),(100.,.261),(102.45,.114),(106.,.208),(116.,.243)])
    vals=[(0,1560,(.563,.633,.751),.061,1.43),(11.21,1560,(.563,.633,.751),.061,1.43),(13.17,1940,(.524,.647,.829),.055,1.32),(34.27,1940,(.524,.647,.829),.055,1.32),(38.,2830,(.554,.602,.71),.045,1.24),(46.4,3660,(.617,.566,.504),.046,1.27),(52.43,1080,(.389,.388,.403),.063,1.16),(68.31,1041,(.437,.413,.382),.069,1.26),(74,917,(.484,.413,.378),.066,1.25),(81.52,812,(.625,.285,.24),.109,.883),(85.05,755,(.62,.278,.273),.124,.754),(89.01,531,(.439,.302,.411),.113,.81),(92.48,537,(.237,.287,.413),.092,.878),(94.41,553,(.168,.23,.363),.091,.83),(100.54,645,(.062,.089,.175),.106,.685),(104.5,741,(.040,.067,.144),.122,.637),(112.,1114,(.035,.056,.112),.157,.621),(116.,1106,(.032,.052,.102),.159,.612)]
    for socket,l in [(d,1),(col,2),(glare.inputs['Strength'],3),(glare.inputs['Threshold'],4)]:keys(socket,[(v[0],v[l] if l!=2 else (*v[l],1.)) for v in vals])
    glare.inputs['Size'].default_value=.568
    glare.inputs['Maximum'].default_value=12.2
def rig(s,j):
    skydome(s,j);grade(s)
    if j in (-1,0,1,2):
        c=bounce(s)
        for ob in c.objects:
            envelope(ob.data,'energy',[(70.,ob.data.energy),(93.,.0)])
    if j in (-1,1,2,3,4,10):
        c=throneroom(s)
        for ob in c.objects:
            energy=ob.data.energy
            envelope(ob.data,'energy',[(72.,energy),(92.,energy*.141),(104.,energy*.341)])
    try:from lanternlight import practicals
    except ImportError:return
    practicals(s,j)
