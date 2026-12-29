from filmlight import *
def practicals(s,j):
    def c(nm):return newcol(nm,s.collection)
    amber=(1.,.341,.067);gold=(1.,.488,.147);warm=(1.,.586,.27);glow=(1.,.195,.045);cool=(.516,.736,1.)
    def emitter(col,nm,p,pow,r,colr=amber,aim=None,on=0,shadow=True,kind=0):
        o=light(col,nm,'POINT'if aim==None else 'AREA',p,colr,0,r,aim)
        o.data.use_shadow=shadow
        if hasattr(o.data,'cycles'):o.data.cycles.max_bounces=1
        if kind==0:env=[(76.4,0.),(83.4,.033),(88.65,.31),(91.69,.54),(96.7,.832),(103.42,1.)]
        elif kind==1:env=[(79.5,0.),(87.11,.013),(92.31,.124),(98.35,.389),(102.83,.836),(106.03,1.)]
        else:env=[(73.,0.),(85.,.16),(90.6,.7),(94.9,.91),(99.,1.)]
        envelope(o.data,'energy',[(t+on,v*pow)for t,v in env])
        return o
    if j in (-1,6,7,8,9,10):
        col=c('光影 · 铜灯与储秀宫内')
        for i,(x,y,z,sc,red) in enumerate(read('hero_lamps')[:24]):
            dx=0 if i<18 else .485 if x<-96 else -.485
            dy=-.42 if i<12 else .381 if i<18 else 0
            emitter(col,'悬灯 · 烛火',(x+dx,y+dy,z-.19),27.66*sc if red else 16.52*sc,.417 if red else .322,glow if red else gold,on=-.17+.36*cos(x*3.5))
        for sign in (-1,1):
            emitter(col,'储秀宫 · 落地宫灯',(-96.47+sign*1.91,338.09,3.83),21.6,.323,gold,on=sign*.35)
            emitter(col,'储秀宫 · 抹角灯',(-96.47+sign*7.9,333.52,4.11),83.,(6.62,1.65),amber,(-96.47+sign*6.85,327.,3.1),on=sign*.28)
            emitter(col,'庭院 · 廊下反光',(-96.47+sign*10.3,321.97,3.28),68.,(5.51,2.64),warm,(-96.47+sign*15.7,322.43,4.25))
        emitter(col,'镜心屏 · 补光',(-96.71,335.67,4.75),36.,(2.16,1.26),warm,(-96.39,339.8,3.46),kind=2)
        emitter(col,'隔心 · 环境光',(-97.32,339.,3.64),19.34,2.46,warm,(-96.65,336.89,5.55),kind=2)
        emitter(col,'内檐 · 宫匾',(-96.59,329.02,4.62),34.,(4.1,2.76),gold,(-96.5,333.63,6.67),kind=2)
        emitter(col,'体和殿 · 穿堂门洞',(-96.22,306.15,4.69),36.,(3.43,2.1),gold,(-96.2,306.74,2.39),kind=2)
        emitter(col,'前檐 · 楹联',(-96.46,300.42,4.07),31.,(3.32,2.75),warm,(-96.46,303.39,5.01),kind=2)
        emitter(col,'储秀宫 · 外檐雪光',(-96.37,321.21,11.57),166.,(19.,5.6),cool,(-96.46,332,4.6))
    if j in (-1,6,7,8,9,10):
        col=c('光影 · 廊庑烛影')
        def strip(nm,p,a,w,d,energy,color=amber,offset=0.):return emitter(col,nm,p,energy,(w,d),color,a,kind=1,on=offset)
        def court(nm,x,y,d,sx,level,key,shift=0):
            b=y-d*.5
            strip(nm+' · 檐口',(x,b-4.99,level+1.56),(x,b+.91,level+5.91),sx*.853,2.83,key,gold,shift)
            strip(nm+' · 阶前',(x,b-1.97,level+3.4),(x,b-6.36,level-.64),sx*.71,1.44,key*.59,amber,shift)
            strip(nm+' · 暖色坡面',(x,b-8.31,level+10.45),(x,y-1.15,level+11.24),sx*.72,5.02,key*.615,(1.,.585,.235),shift)
        for x0 in (-149.57,-96.465,92.25,149.25):
            for y0 in (234.3,287.24,337.9):
                if x0==-96.465 and y0>300:continue
                if x0>0:y0=y0+(2.64 if y0<240 else 1.38 if y0<300 else 4.16)
                court('六宫',x0,y0,12.0,21.,1.33,148.,.93*cos(x0*.4+y0*.03))
        for name,y0,sz,dy,z in [('乾清门',122,26.5,11.2,2.62),('乾清宫',208,49.7,24.4,3.14),('交泰殿',257,16.5,16.5,2.86),('坤宁宫',294,49.7,21.7,3.16),('坤宁门',333,19.2,6.43,2.),('钦安殿',394.27,20.6,13.47,2.64)]:
            court(name,0,y0,dy,sz,z,16.7*sz+.65*sz*(sz>30),.5-y0/200)
        for sign in (-1,1):
            for y0 in [155,200,247,294]:
                strip('内廷 · 长廊',(44.38*sign,y0,5.94),(54.*sign,y0,4.5),34.,3.35,279.,gold)
                strip('内廷 · 甬道',(46.96*sign,y0,5.41),(38.91*sign,y0,1.51),37.,2.4,208.)
            for y0 in [-260.,-209.,-156.,-99.,-48.,8.,57.]:
                strip('外朝 · 廊下',(97.58*sign,y0,4.26),(110.*sign,y0,6.94),40,3.07,566.,gold,1.3)
                strip('外朝 · 返光',(100.38*sign,y0,5.53),(94.45*sign,y0,.97),40,2.31,283.,amber,1.3)
            for yy in [-195.,55.,140.,228.,356.]:
                xx=sign*(184.+sin(yy*.68)*41.)
                strip('诸院 · 遥光',(xx,yy,18.03),(xx+2.42,yy+19.23,2.2),56,11.,1842.,gold,.4)
        for name,y0,sz,dy,z in [('太和殿',-91,62.3,34.34,8.78),('中和殿',-28,21.31,21.2,8.84),('保和殿',33,48.14,26.5,8.68)]:
            court(name,0,y0,dy,sz,z,25.7*sz,1.)
            yy=y0-dy*.5
            for a in [-1,1]:
                strip(name+' · 侧廊',(a*(sz/2+7.9),y0,10.1),(a*sz/2,y0,13.05),dy*.84,3.42,457.,gold,.82)
                if name!='中和殿':strip(name+' · 上檐',(a*sz*.302,yy-7.51,18.6),(a*sz*.247,y0,23.01),sz*.41,4.76,583.,amber,.39)
        for x,y,z,h,kind in read('standpoints'):
            if kind=='台' and y in (-132,-115.67,-92,-61,-26,-7,27,49.4):
                emitter(col,'三台 · 石灯',(x,y-.524,z+h*1.955),44.,.482,gold,kind=1)
            if kind=='道':emitter(col,'御道 · 铜灯',(x,y-.45,z+h*1.915),66.,.581,amber,kind=1,on=-y*.004)
        for i,y in enumerate([-151.2,-142.73,-135.22,-122.31]):
            for sg in (-1,1):
                emitter(col,'丹陛 · 足下灯',(sg*(7.33 if i<2 else 9.58),y,[4.72,8.68,10.33,10.21][i]),132.,.521,gold,kind=1)
        strip('御道 · 余辉',(0,-173.5,13.14),(0,-143.,5.21),28.6,3.51,1248.,(1.,.62,.324),1.43)
        strip('神武门 · 暮城',(0,458.4,9.33),(0,475.,20.4),32.,9.,1492.,gold,1.2)
        strip('景山 · 万春亭',(0,833.7,52.),(0,866.,54.),26.,12.,3438.,warm,-1.6)
