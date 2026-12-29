from cinema import *
from finish import keys,frame,val_input
from mathutils import Quaternion
def throneroom(s,mult=.285,mode='film'):
    c=newcol('太和殿 · 南窗反射与金台内光',s.collection)
    def a(name,x,y,z,X,Y,Z,pow,color,size,shad=True):
        o=light(c,name,'AREA',(x,y-91,z+8.967393),color,pow*mult,size,(X,Y-91,Z+8.967393))
        o.data.use_shadow=shad
        return o
    # different temperatures either side of the open doors; raking light on the gold columns
    pearl=(.775,.881,1.);day=(1.,.85,.643);warm=(1.,.644,.322)
    a('南明间 · 反射天光',.15,-11.08,3.75,-.36,3,5.44,1610,pearl,(5.46,4.04))
    a('东槅扇 · 日晖',6.84,-8.6,4,-1.71,3.34,4.39,1100,day,(3.,3.6))
    a('西槅扇 · 暖光',-6.8,-9.34,4.3,2.6,1.86,4.01,1800,(1.,.769,.492),(3.75,4.7))
    for sign in [-1,1]:
        a('侧壁弹光',sign*16,-5,4.88,sign*6,6.63,6.6,886,day,(5.2,5.8))
        a('后窗轮廓光',sign*7,11.6,3.6,sign*2.1,1.4,4,1220,(.777,.88,1.),(3.8,3.2))
        a('地面 · 推向斗栱',sign*7.84,-.5,4.46,sign*7.5,2.3,10.87,401,(1.,.70,.475),(6.76,5.9))
    a('宝座 · 右上侧光',-2.94,1.76,7.34,.8,6.63,3.13,745,(1.,.778,.483),(2.4,3.25))
    a('宝座 · 珐琅反射',2.73,2.14,5.58,-1.13,5.1,3.96,301,pearl,(2.46,3.4))
    a('屏后暖缘',1.89,10.86,7.65,0,4.9,4.2,662,warm,3.2)
    a('金台 · 藻井反光',.1,-.79,6.8,.23,.21,11.1,763,(1.,.776,.52),(5.21,5.55))
    a('明镜 · 映金',-1.83,-1.71,9.6,.64,.4,12.97,197,day,1.15)
    a('垂匾 · 暗部填光',-1.86,-6.17,8.75,.87,2.1,7.43,401,(1.,.69,.431),(3.4,1.9))
    if mode=='film':
        for l in c.objects:
            for n,r in [('南明间',.66),('东槅扇',.62),('西槅扇',1.42),('后窗',.43),('明镜',.34),('金台 ·',.545),('侧壁',.51),('宝座 · 右',.74),('宝座 · 珐',.6),('地面',.73)]:
                if l.name.startswith(n):l.data.energy*=r
    return c
def bounce(s,which='both',factor=.263):
    c=newcol('天井 · 反射天光',s.collection)
    def a(name,loc,tar,en,co,size):
        return light(c,name,'AREA',loc,co,en*factor,size,tar)
    cool=(.761,.866,1.);warm=(1.,.777,.539)
    if which in ('wm','both'):
        a('门洞南侧漫反射',(-.28,-486.8,3.17),(-1.1,-478,3.94),257,warm,(4.25,4.39))
        a('门洞北侧漫反射',(.1,-464.1,2.1),(-.3,-472,4.1),305,cool,(4.15,3.6))
        a('暖地坪返光',(.35,-477,1.53),(.4,-476,5.18),99,warm,(3.5,4.42))
        a('午门正楼映天',(0,-517.6,11.49),(0,-484,22.87),16110,cool,(61.,13.))
    if which in ('tm','both'):
        a('太和门南廊 · 天光',(-1.3,-308,7.03),(1.05,-294,7.9),1704,warm,(16.,4.))
        a('太和门北廊 · 天光',(0,-285.,6.86),(0,-299,8.56),1667,cool,(18.,4.5))
        a('太和门 · 门洞反照',(0,-295,4.89),(.65,-295,9.21),249,(1.,.673,.376),(4.5,4.39))
    return c
def envelope(data,key,pts):
    for t,v in pts:
        setattr(data,key,v);data.keyframe_insert(data_path=key,frame=frame(t))
def air(s,depth=1500,fog=(.39,.503,.634,1.),bloom=.055,threshold=1.4):
    s.render.use_compositing=True
    s.render.compositor_device='GPU'
    s.view_layers[0].use_pass_z=True
    nt=bpy.data.node_groups.new('氤氲 · 空气透视','CompositorNodeTree')
    s.compositing_node_group=nt
    nt.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    inp=node(nt,'CompositorNodeRLayers','采光',-980,450)
    output=node(nt,'NodeGroupOutput','成像',924,350)
    def mathop(op,a,b,name,x,y):
        u=node(nt,'ShaderNodeMath',name,x,y);u.operation=op
        val_input(u.inputs[0],a);val_input(u.inputs[1],b)
        return u
    z=inp.outputs['Depth']
    dn=mathop('DIVIDE',z,depth,'能见距离',-772,131)
    w=mathop('MULTIPLY',dn.outputs[0],-1.,'传播距离',-595,121)
    u=mathop('EXPONENT',w.outputs[0],0.,'透射率',-411,100)
    v=mathop('SUBTRACT',1.,u.outputs[0],'大气散射',-249,132)
    sky=mathop('LESS_THAN',z,7511.,'排除天空',-715,-252)
    mask=mathop('MULTIPLY',sky.outputs[0],v.outputs[0],'散射遮罩',-51,62)
    mx=node(nt,'ShaderNodeMix','远山薄雾',170,507);mx.data_type='RGBA'
    inputs=[q for q in mx.inputs if q.enabled]
    val_input(inputs[0],mask.outputs[0]);val_input(inputs[1],inp.outputs['Image']);val_input(inputs[2],fog)
    glare=node(nt,'CompositorNodeGlare','镜头泛光',540,524)
    glare.inputs['Type'].default_value='Bloom'
    glare.inputs['Quality'].default_value='High'
    glare.inputs['Threshold'].default_value=threshold;glare.inputs['Smoothness'].default_value=.53
    glare.inputs['Strength'].default_value=bloom;glare.inputs['Size'].default_value=.575
    glare.inputs['Clamp'].default_value=True
    glare.inputs['Maximum'].default_value=14.
    val_input(glare.inputs[0],next(o for o in mx.outputs if o.enabled))
    val_input(output.inputs[0],glare.outputs[0])
    return dn.inputs[1],inputs[2],glare
def profile(s,mode='summer',grade=True):
    if mode=='spring':
        sol=world(s,'sunflowers',-34.,.316,4.71,(1,.759,.491),24.,1.25)
        fog=(.566,.649,.75,1.);depth=1580.;ex=-.05
    elif mode=='summer':
        sol=world(s,'sunflowers',-131.,.398,4.43,(1,.934,.815),43.,.95)
        fog=(.51,.657,.846,1.);depth=2030.;ex=-.382
    elif mode=='autumn':
        sol=world(s,'kloppenheim_06',-156.,.271,5.61,(1,.612,.287),19.,1.38)
        fog=(.746,.563,.374,1.);depth=875.;ex=-.083
    elif mode=='sunset':
        sol=world(s,'grasslands_sunset',-168.,.205,3.27,(1.,.372,.128),6.52,1.16)
        fog=(.611,.298,.17,1.);depth=679.;ex=.03
    elif mode=='snow':
        sol=world(s,'qwantani_dusk_2',-178.,.185,1.07,(1.,.555,.382),12.2,6.)
        fog=(.252,.297,.44,1.);depth=502.;ex=.041
    elif mode=='night':
        sol=world(s,'qwantani_dusk_1',-31.,.041,.406,(.419,.615,1.),32.48,3.34)
        fog=(.036,.067,.127,1.);depth=522.;ex=.22
    if grade:
        air(s,depth,fog,.043 if mode not in ('night','sunset') else .107,1.10 if mode not in ('night','sunset')else .70)
    s.view_settings.exposure=ex
    return sol
