from craft import *
PALETTE.update(inkTile=('琉璃 · 瓦面 · 墨釉','22252a',.32,.055),inkRib=('琉璃 · 瓦面 · 墨釉筒瓦','292e32',.271,.054),peacock=('琉璃 · 翠釉 · 剪边','176055',.33,.062))
def clamp(t,a,b):return max(a,min(t,b))
def roof(B,W,D,z,h,kind='hip',lift=None,q=1,curb=False,gray=False,green=False,formal=False):
    # A ring of surfaces with a common corner curve. W and D are finished halfspans.
    # q=0 is for distant roofs, 1 mid distance, 2 close-up, 3 close-up with detailed drip-ends.
    w,d=W,D
    col='greenTile' if green else 'roofGrey' if gray else 'tile'
    bright='greenTile' if green else 'roofPale' if gray else 'tileA'
    roc=col if gray or green else 'ridge'
    dr=col if gray or green else 'tileC'
    ink=green=='ink';lu=kind=='lu';tip=.604
    if ink:col='inkTile';bright='inkRib';dr=roc='peacock'
    under='black' if gray or ink else 'shade'
    gable=kind in ('gable','hard');peak=kind=='peak'
    hip=kind=='hip';xie=kind=='xie'
    lift=lift if lift!=None else min(.95,.105*d)*(.30 if gable else 1)
    def span(t):
        if gable:return w
        if peak:return max(.035,w*(1-t))
        if xie:return w-min(.39,t)*d*.92
        return max(.05,w-d*.88*t)
    def surf(x,y,t):
        rise=.48*t+.52*t*t if not curb else (.67*t+.33*t*t)
        return z+h*rise+lift*(abs(x/w)**5*abs(y/d)**4+.10*abs(x/w)**4)*(1-t*.75)
    def xyz(a,t,side=False,s=1):
        u=span(t);v=d*(1-t)
        x,y=(u*s,a*v) if side else (a*u,v*s)
        return x,y,surf(x,y,t)
    def off(p,delta):return (p[0],p[1],p[2]+delta)
    def eave(p,k,r):B.line(p,r,k,6)
    vcount=(4,6,9,12)[q]
    def ts(side):
        e=tip if lu else .39 if side and xie else 1.
        a=[j/vcount*e for j in range(vcount+1)]
        if xie and not side:a=sorted(a+[.39])
        return a
    for side in [False,True]:
        if side and gable:continue
        for s in (-1,1):
            leng=d if side else w; n=max(10,round(leng*1.5))
            a1=[2*j/n-1 for j in range(n+1)]
            tt=ts(side)
            B.grid([[xyz(a,t,side,s) for a in a1] for t in tt],col,True,reverse=(s<0 if side else s>0))
            if ink and not side and not curb:
                B.grid([[off(xyz(a,t,side,s),.049) for a in a1]for t in (0.,.048,.10)],'peacock',True,reverse=(s<0 if side else s>0))
            edge=[xyz(a,0,side,s)for a in a1]
            B.grid([[off(p,-e) for p in edge]for e in [0,.09,.22,.29]],lambda j,x:[under,'teal','red2'][j],False,reverse=(s>0 if side else s<0))
            if q>0:
                eave([off(p,-.105)for p in edge],'mint',.041)
                eave([off(p,-.252)for p in edge],'red',.047)
                # curved raised rolls and concave channels, following the pitch to the hip in straight courses
                spacing=(.32 if q==1 else .212 if q==2 else .18)*clamp(d/6,.76,1.17)
                nroll=max(8,round(leng*2/spacing));rr=.259*(2*leng/nroll)
                for j in range(nroll):
                    offa=((j+.5)*2/nroll-1)*leng
                    if side:last=min(tt[-1],1-abs(offa)/d)
                    elif gable or (xie and abs(offa)<=span(1)):last=1.
                    elif peak:last=1-abs(offa)/w
                    else:last=min(1.,(w-abs(offa))/(d*(.92 if xie else .88)))
                    if lu:last=min(last,tip)
                    if curb:
                        last=min(.67,last)
                    if last<.004:continue
                    ct=max(1,round(last*(vcount if q>=2 else 4)))
                    ln=[]
                    for jj in range(ct+1):
                        t=last*jj/ct
                        x,y=(span(t)*s,offa) if side else (offa,d*(1-t)*s)
                        ln.append((x,y,surf(x,y,t)+rr*.26))
                    if q==1:
                        # triangular cross-section on background tiles
                        dirs=(0,1)if side else (1,0)
                        B.grid([[(x+r*dirs[0],y+r*dirs[1],zz+h0)for r,h0 in [(-rr,-.021),(0,rr),(rr,-.021)]]for x,y,zz in ln],bright,True,reverse=(s<0 if side else s>0))
                    else:
                        B.line(ln,rr,bright if j%4!=0 else col,6)
                        if ink and not side:
                            t=min(last,.1)
                            a,b=(span(t)*s,offa) if side else (offa,d*(1-t)*s)
                            B.tube(ln[0],(a,b,surf(a,b,t)+rr*.26),rr+.012,'peacock',8)
                        a,b,zz=ln[0]
                        end=V((a,b,zz))+V((s*.105,0,-.055) if side else (0,s*.105,-.055))
                        B.tube(ln[0],end,rr*1.31,dr,8)
                        if q>=3:
                            B.sphere(tuple(end),rr*.77,roc,7,4)
                            B.tube((a,b,zz-.18),(a+.01,b+.01,zz-.29),rr*.73,'teal',6)
            # gables and hip gable
            if not side and (gable or xie):
                a=.39 if xie else 0.
                for sx in (-1,1):
                    xx=(span(a)-.10)*sx
                    tset=[a+(1-a)*ii/vcount for ii in range(vcount+1)]
                    line=[xyz(sx,t,False,s)for t in tset]
                    eave([off(p,.07)for p in line],roc,.104 if q else .08)
                    eave([off(p,-.14)for p in line],'red3',.117)
                    base=surf(xx,d*(1-a),a)-.19 if xie else z-.44
                    B.grid([[(xx,p[1],zz)for p in line for zz in [p[2]-.11 if k==0 else base]] for k in [0,1]],'wall2' if gable else 'red2',False,reverse=(s*sx<0))
                    if xie and q>0:
                        for kk in range(1,8):
                            p=line[round(kk*vcount/8)]
                            if p[2]>base+.21:B.box(xx+sx*.025,p[1],base,.11,.10,p[2]-.16-base,'red')
            if not side and not gable:
                for sx in (-1,1):
                    tmax=tip if lu else .39 if xie else .70 if curb else 1.
                    corners=[xyz(sx,tmax*j/vcount,False,s)for j in range(vcount+1)]
                    rs=clamp(d*.02,.087,.205)
                    eave([off(p,rs*.12)for p in corners],roc,rs)
                    eave([off(p,-.22)for p in corners],'red2',.127)
                    if q>0:
                        eave([off(p,rs*1.2)for p in corners],dr,rs*.52)
                        if q>1 and not formal:
                            for j in range(5 if d>6 else 3):
                                a,b,zz=xyz(sx,tmax*.22*(j+1)/5,False,s)
                                B.sphere((a,b,zz+rs*1.8),(.112,.094,.136),roc,7,4)
                                B.sphere((a+sx*.07,b+s*.072,zz+rs*1.8+.15),.085,dr,7,4)
                    a,b,zz=corners[0]
                    B.line([corners[1],(a,b,zz+.14),(a+sx*.10,b+s*.10,zz+.33)],.077,roc,6)
    if ink and not curb:
        for s in (-1,1):
            for sx in (-1,1):
                B.grid([[(sx*(w-dd),d*(1-t)*s,surf(sx*(w-dd),d*(1-t)*s,t)+.106)for dd in (.0,.368)] for t in ts(False)],'peacock',True,reverse=s*sx>0)
    if lu:
        # A rectangular flat cap with four enclosing horizontal ridges
        ax,ay=span(tip),d*(1-tip)
        zz=surf(0.,0.,tip)
        B.box(0,0,zz-.055,ax*2,ay*2,.06,'tileB')
        for sx in (-1,1):
            for sy in (-1,1):
                cx=sx*ax;cy=sy*ay
                B.lathe(cx,cy,[(zz-.02,.17),(zz+.245,.202),(zz+.331,.156),(zz+.393,.198),(zz+.479,.089),(zz+.549,.114),(zz+.769,.027)],'ridge',12)
                B.tube((cx,cy,zz+.246),(cx+sx*.26,cy+sy*.26,zz+.463),.081,'tileA',8,.02)
            for xx,yy,xlen,ylen in [(0,sx*ay,ax*2,.243),(sx*ax,0,.243,ay*2)]:
                B.box(xx,yy,zz-.02,xlen,ylen,.269,'ridge')
                B.box(xx,yy,zz+.242,xlen+.05,ylen+.05,.087,'tileC')
        for j in np.linspace(-ay+.06,ay-.06,round(ay*9)):
            B.tube((-ax+.11,j,zz+.021),(ax-.11,j,zz+.021),.034,'tileA',6)
    elif peak and not curb:
        B.lathe(0,0,[(z+h-.1,.47),(z+h+.12,.48),(z+h+.22,.32),(z+h+.32,.30),(z+h+.5,.38),(z+h+.72,.17),(z+h+.84,.24),(z+h+1.08,.065)],'gold',16)
        B.sphere((0,0,z+h+1.04),.11,'lightgold',10,5)
    elif not curb:
        l=span(1);scale=clamp(d*.066,.22,.61)
        B.box(0,0,z+h-.035,l*2,.71*scale,scale,roc)
        B.box(0,0,z+h+.84*scale,l*2+.18,scale,.27*scale,dr)
        for s in (() if formal else (-1,1)):
            x=s*(l-.05);zz=z+h
            B.line([(x-s*scale*.6,0,zz+.45*scale),(x,0,zz+.8*scale),(x+.18*s*scale,0,zz+scale*1.49),(x-.20*s*scale,0,zz+2*scale),(x-.92*s*scale,0,zz+2.42*scale)],.54*scale,roc,7,[.48*scale,.64*scale,.59*scale,.32*scale,.098*scale])
            if q>0:B.sphere((x-.33*s*scale,0,zz+.99*scale),(.62*scale,.45*scale,.72*scale),dr,8,5)
    # solid underside above the dougong and an eave return
    B.box(0,0,z-.32,2*w-.48,2*d-.48,.115,'black')
    if lift>.06:
        for s in (-1,1):
            for side in (True,False):
                f=d if side else w
                for t in range(1):
                    strand=[[(s*w, j/12*d, surf(s*w,j/12*d,0)-.27)if side else (j/12*w,s*d,surf(j/12*w,s*d,0)-.27)for j in range(-12,13)]]
                    strand.append([(x*(1-.32/w),y*(1-.32/d),z-.26)for x,y,v in strand[0]])
                    B.grid(strand,'red3',False)
def pillar(B,x,y,z,h,r,q=1):
    n=(8,12,18,24)[q]
    B.cyl(x,y,z,r*1.37,.115,'stone2',n)
    B.cyl(x,y,z+.115,r*1.19,h-.18,'red',n,r*.96)
    if q:
        B.lathe(x,y,[(z+.10,r*1.33),(z+.16,r*1.30),(z+.21,r*1.18),(z+.225,r*1.06)],'stone',n)
        B.cyl(x,y,z+.226,r*1.22,.044,'brass',n)
        B.cyl(x,y,z+h-.34,r*1.11,.12,'red2',n)
    if q>1:
        for a in (.04,.14):B.cyl(x,y,z+h-.365+a,r*1.147,.022,'gold',n)
def bracket(B,x,y,z,u,q=1):
    # Angled arms, crossed brackets and tie blocks
    for i,(h,l,d,k) in enumerate([(.14,.30,.34,'darkblue'),(.14,.72,.26,'teal'),(.17,.21,.99,'blue'),(.09,1.02,.23,'mint')]):
        B.box(x,y,z,l*u,d*u,h*u,k);z+=h*u
    if q>1:
        for s in [-1,1]:
            B.box(x+.30*s*u,y,z-.26*u,.15*u,.52*u,.18*u,'blue')
            B.box(x+.30*s*u,y-.25*u,z-.24*u,.13*u,.04*u,.09*u,'gold')
        B.tube((x,y-.62*u,z-.29*u),(x,y+.48*u,z+.06*u),.084*u,'sky',4)
def shan(B,cx,y,z,w,h,q=1,door=False,paper='pane'):
    # a recessed lattice window or central leaf
    d=.09;num=6 if w>4.4 else 4 if w>2.6 else 2
    rail=h*(.30 if not door else .18)
    B.box(cx,y,z,w,d,h,'wall' if not door else 'red2')
    top=h*.90
    B.box(cx,y-.066,z+rail,w-.17,.07,top-rail,paper)
    for i in range(num+1):
        x=cx-w/2+w*i/num;B.box(x,y-.13,z,.086,.105,h,'red')
    for j in [rail,top,h-.075]:
        B.box(cx,y-.134,z+j-.06,w,.095,.122,'red2')
    if q:
        for i in range(num):
            x=cx-w/2+w*(i+.5)/num
            B.box(x,y-.118,z+rail,.042,.052,top-rail,'red')
            if q>1:
                for k in [-.26,.26]:B.box(x+k*w/num,y-.115,z+rail,.035,.04,top-rail,'red2')
                B.box(x,y-.08,z+.07,w/num-.14,.07,rail-.17,'red3')
                B.box(x,y-.13,z+.103,w/num-.195,.05,rail-.241,'red')
                B.sphere((x,y-.167,z+rail*.5),(.081,.022,.081),'brass',7,4)
        for j in range(1,6 if q>1 else 3):
            B.box(cx,y-.123,z+rail+(top-rail)*j/(6 if q>1 else 3),w-.17,.044,.034,'red')
    if not door:B.box(cx,y-.06,z,w,.29,rail*.58,'wall2')


def beam(B,x,y,z,w,h,u,q):
    B.box(x,y,z,w,.30*u,h,'blue')
    B.box(x,y,z-.035*u,w,.335*u,.112*u,'red2')
    B.box(x,y,z+h-.12*u,w,.339*u,.11*u,'teal')
    if q>0:
        B.box(x,y-.155*u,z+.125*u,w,.025*u,.035*u,'gold')
        B.box(x,y-.156*u,z+h-.158*u,w,.025*u,.039*u,'gold')
        B.box(x,y-.163*u,z+h*.235,w*.57,.034*u,h*.53,'teal')
        for s in (-1,1):
            a=x+s*w*.37
            B.box(a,y-.17*u,z+h*.18,.075*u,.032*u,h*.61,'mint')
            B.box(x+s*w*.452,y-.17*u,z+h*.18,.037*u,.032*u,h*.61,'gold')
    if q>1:
        B.box(x,y-.17*u,z+h*.29,w*.52,.04*u,h*.4,'darkblue')
        for a in [-.41,0,.41]:
            B.sphere((x+a*w,y-.197*u,z+h*.5),(.13*u,.018*u,.13*u),'gold',10,4)
        for s in (-1,1):
            B.line([(x+s*w*t*.25,y-.199*u,z+h*(.5+.12*sin(t*3*pi)))for t in [i/12 for i in range(13)]],.019*u,'lightgold',4)
            B.line([(x+s*(w*.5-.1*u),y,z-.55*u),(x+s*w*.405,y,z-.16*u),(x+s*w*.344,y,z-.09*u),(x+s*w*.23,y,z)],.12*u,'teal',6)
def hall(B,w,d,h,bays=5,kind='hip',q=1,double=False,gate=False,porch=False,gray=False,high=False,green=False,site=None):
    # w and d enclose the eave columns. The eave extension is independent of the plinth.
    u=clamp(h/6,.58,1.43); r=.249*u
    ext=(1.28 if gate else 1.12)*u
    if high:ext*=1.28
    W=w/2+ext;D=d/2+ext
    tierH=h if not high else h*.88
    de=clamp(d*.145,.47,2.15) if not porch else d*.41
    nd=2 if d<10.2 else 3 if d<16 else 5
    ht=tierH
    B.box(0,0,-.058,w+.51,d+.48,.098,'stone3')
    # eave pillars and axial tie beams
    for face,rot in enumerate([0,pi,pi/2,-pi/2]):
        B.shift(R(rot));front=face<2
        wid,dep,N=(w,d,bays)if front else(d,w,nd)
        sp=wid/N;py=-dep/2
        B.box(0,py,ht-.245*u,wid+.40*u,.57*u,.19*u,'red')
        for j in range(N+1):
            x=-wid*.5+j*sp
            if front or 0<j<N:pillar(B,x,py,.04,ht-.28*u,r,q)
            if j<N:
                a=x+.5*sp
                beam(B,a,py,ht-1.54*u,sp,.66*u,u,q if front or q>1 else 0)
                if q>0 or gate:
                    bracket(B,x,py,ht-.91*u,u,q)
                    if q>1:
                        for c in (.32,.68):bracket(B,x+c*sp,py,ht-.91*u,u*.94,q)
                    elif sp>3.65:bracket(B,a,py,ht-.91*u,u,q)
                else:
                    B.box(a,py,ht-.92*u,sp,.38*u,.68*u,'teal')
                if front and not porch and not gate and site==55:
                    knfront(B,a,py+de,.032,sp,ht-.37*u,face==0 and j==5)
                if front and not porch and not gate and site not in (55,53):
                    if N>=5 and j in (0,N-1):
                        B.box(a,py+de,.03,sp,.27,ht-.38,'wall')
                        B.box(a,py+de-.12,.03,sp,.15,.58*u,'plinth')
                    else:
                        shan(B,a,py+de,.036,sp,ht-.36*u,q,abs(j-(N-1)*.5)<.55)
                if not front and not porch:
                    B.box(a,py+.35*u,.03,sp,.24*u,ht-.23,'wall' if not gray else 'wall2')
                    B.box(a,py+.266*u,.03,sp,.3,.62*u,'plinth')
        if not front and not porch and de>.35:
            pass
        B.reset()
    if site==32:
        qcm_portal(B,w,d,ht,u)
    if gate and site!=32:
        for j in range(bays):
            a=(j-(bays-1)/2)*w/bays
            if abs(a)<w/bays*.54:
                for s in [-1,1]:
                    B.box(a+s*(.5*w/bays-.16),.765,.05,.16,1.55,ht-1.4*u,'red')
            else:
                if abs(a)<=w/bays*1.3:
                    B.box(a,0,.05,w/bays,.31,ht-1.15*u,'red')
                    if q>0:
                        for ii in range(-4,5):
                            for rr in range(7):B.sphere((a+w/bays*ii/11,-.16,.55+rr*(ht-2*u)/7),.044*u,'brass',5,3)
                else:B.box(a,0,.05,w/bays,.3,ht-1.13*u,'wall')
        B.box(0,0,ht-1.38*u,w,.42,1.31*u,'red2')
    if not gate and not porch:
        # seal eaves against backlight
        B.box(0,0,.07,w-.64*u,max(.2,d-2*de-.25),ht-.42*u,'groove')
    B.box(0,0,ht-.46*u,w+.4,d+.4,.25*u,'darkblue')
    rs=clamp(D*.672,1.35,7.7)
    if double:
        if high:
            dem=max(.63,d*.112)
            secondH=ht+clamp(h*.74,3.38,6.05)
        else:
            dem=min(d*.162,2.95);secondH=ht+max(2.74,min(h*.544,5.4))
        # The hipped skirt returns to the high wall.
        ln=.45; depth=dem+ext
        roof(B,W,D,ht, min(D*.58,(secondH-ht)*1.22),'peak' if kind=='peak' else 'hip',q=q,curb=True,gray=gray,green=green,formal=site in (53,55))
        uw,ud=w-2*dem,d-2*dem
        B.box(0,0,ht+.04,uw,ud,secondH-ht-.17,'red2' if not high else 'glass')
        for a,rot in enumerate((0,pi,pi/2,-pi/2)):
            B.shift(R(rot));wid,dep,N=(uw,ud,max(3,bays-2)) if a<2 else(ud,uw,max(nd-2,2))
            for j in range(N):
                x=wid*(j/N-.5); y=-dep*.5
                B.cyl(x,y,ht+.2,r*.92,secondH-ht-.38,'red',12)
                beam(B,x+wid*.5/N,y,secondH-1.48*u,wid/N,.662*u,u,min(2,q))
                if high:
                    shan(B,x+wid*.5/N,y,ht+.73,wid/N,secondH-ht-2.14*u,q,False)
                    B.box(x+.5*wid/N,y-.10,ht+.89,wid/N,.26,.55,'red')
                else:B.box(x+wid*.5/N,y,ht+.19,wid/N,.19,max(.24,secondH-ht-1.62*u),'blue')
                if q:bracket(B,x,y,secondH-.86*u,u*.91,q)
            B.box(0,-dep*.5,secondH-.35*u,wid,.42,.23*u,'teal')
            B.reset()
        W-=dem*.91;D-=dem*.91;ht=secondH;rs=clamp(D*.656,1.6,8.56)
    roof(B,W,D,ht,rs,kind,q=q,gray=gray,green=green,formal=site in (53,55))
    return ht+rs
def parapet(B,a,b,z,scale=1,spacing=1.95,level=None,deep=1):
    # Qing stone parapet with coping, recessed panels, balusters and lotus head
    A=V((a[0],a[1],z));C=V((b[0],b[1],z if level==None else level))
    d=C-A;l=math.hypot(d.x,d.y)
    cnt=max(1,round(l/spacing))
    for j in range(cnt+1):
        p=A+d*(j/cnt);x,y,zz=p
        B.box(x,y,zz-.035*scale,.245*scale,.245*scale,1.17*scale,'stone')
        B.box(x,y,zz+.055*scale,.37*scale,.37*scale,.137*scale,'stone2')
        B.box(x,y,zz+scale,.3*scale,.3*scale,.113*scale,'stone')
        B.lathe(x,y,[(zz+h*scale,r*scale)for h,r in [(1.1,.14),(1.17,.13),(1.25,.196),(1.36,.155),(1.44,.03)]],'stone',12)
        if j>=cnt:continue
        t=d/cnt
        old=B.trans
        M=T(x,y,zz)@R(atan2(d.y,d.x))@Matrix.Rotation(-atan2(t.z,l/cnt),4,'Y')
        B.shift(M if old==None else old@M)
        w=t.length
        for h,d0,h0,k in [(0,.31,.14,'stone2'),(.14,.215,.094,'stone'),(.24,.11,.49,'stone3'),(.7,.205,.102,'stone'),(.822,.165,.098,'stone')]:
            B.box(w/2,0,h*scale,w,d0*scale,h0*scale,k)
        if deep>0:
            for sign in (-1,1):
                B.box(w/2,.061*sign*scale,.285*scale,w-.24*scale,.023*scale,.372*scale,'stone')
                B.sphere((w/2,.09*sign*scale,.48*scale),(.31*scale,.042*scale,.105*scale),'stone',8,4)
        B.trans=old

def knfront(B,x,y,z,w,h,entry):
    # Kunninggong: the door is one bay east of the middle. Straight hanging ventilation grilles fill the other bays.
    for s in (-1,1):
        B.box(x+s*(w*.5-.06),y,z,.132,.357,h,'red3')
    B.box(x,y,z+h-.26,w,.337,.26,'red2')
    B.box(x,y,z+h-1.02,w,.299,.92,'red3')
    B.box(x,y-.143,z+h-1.1,w,.116,.184,'red')
    B.box(x,y-.18,z+h-.389,w,.059,.035,'gold')
    if entry:
        B.box(x,y,z,w,.42,.18,'red2')
        for s in (-1,1):
            dx=x+s*w*.241
            B.box(dx,y,z+.144,w*.476,.178,h-1.22,'red')
            for j in range(8):
                B.box(dx+w*.059*(j-3.5),y-.10,z+.177,w*.055,.042,h-1.28,'red2')
            for j in (0,1):
                B.box(dx,y-.119,z+.22+(h-1.67)*j,w*.443,.075,.145,'red')
            B.box(x+s*.095,y-.128,z+.144,.111,.113,h-1.22,'red')
            B.box(x+s*.674,y-.18,z+1.66,.432,.032,.523,'bronze3')
            B.sphere((x+s*.674,y-.215,z+1.88),(.149,.091,.149),'brass',12,8)
            B.line([(x+s*.674+.139*cos(t),y-.296,z+1.766+.139*sin(t))for t in np.linspace(0,2*pi,21)],.0214,'gold',7)
        return
    top=z+h-1.155;bot=z+1.21
    B.box(x,y,z,w,.309,1.21,'wall2')
    B.box(x,y-.069,z,w,.32,.303,'plinth')
    B.box(x,y-.119,bot-.17,w,.308,.196,'red2')
    B.box(x,y,bot,w,.126,top-bot,'pane')
    for j in range(5):B.box(x+w*(j/4-.5),y-.115,bot,.125,.111,top-bot,'red2')
    for j in range(4):
        for a in range(1,10):
            B.box(x+w*((j+a*.1)/4-.5),y-.109,bot,.043,.092,top-bot,'red')
    for t in (.0,.49,1):
        B.box(x,y-.135,bot+(top-bot)*t-.058,w,.128,.116,'red')
        B.box(x,y-.194,bot+(top-bot)*t+.057,w,.035,.027,'brass')

def qcm_portal(B,w,d,h,u):
    # Three unobstructed openings. The leaves are at the rear eave, with square lattice transoms in each of the two end bays.
    sp=w/5; y=d/2-.61;top=h-1.74*u
    for i in range(-2,3):
        cx=i*sp
        if abs(i)==2:
            for sy in (-1,1):
                yy=y*sy
                B.box(cx,yy,.045,sp,.374,1.62,'wall2')
                B.box(cx,yy,1.665,sp,.21,top-1.665,'pane')
                for z in (1.66,top):B.box(cx,yy,z-.09,sp,.46,.18,'red2')
                for j in range(19):B.box(cx+sp*(j/18-.5),yy,1.66,.045,.304,top-1.66,'red')
                for z in np.linspace(1.66,top,round((top-1.66)*18/sp)+1):B.box(cx,yy,z-.024,sp,.302,.048,'red')
            B.box(cx-(1 if i>0 else -1)*sp*.5,0,.044,.307,d-.39,top-.045,'red2')
        else:
            span=sp-.55
            for s in (-1,1):
                xx=cx+s*span*.5
                B.box(xx,y,.045,.162,.615,top-.045,'red3')
                B.box(xx,y-1.19,.09,.181,2.33,top-.15,'red')
                B.cyl(xx,y-.14,.056,.122,top,'bronze3',10)
                for z in np.linspace(.54,top-.455,9):
                    for jj in range(9):B.sphere((xx-s*.101,y-.349-jj*.236,z),.041,'gold',6,4)
            B.box(cx,y,.048,span,.42,.149,'red2')
        B.box(cx,y,top,sp,.57,h-top-.23,'red2')
        B.box(cx,y-.296,top+.241,sp,.13,.145,'blue')
        for j in (-1.5,-.5,.5,1.5):B.cyl(cx+j*.56,y-.33,top-.075,.12,.262,'gold',8)

def gaigong(b,cx,y,h,w,d):
    # Curved continuous ridge, pressed-gold fascia and a glazed crest over the paired projecting bays of Yangxindian.
    dn=.5*d;wn=.5*w
    def point(x,t):
        return (cx+x,y+t*dn,h+1.61*(cos(t*pi/2)**1.17)+.295*(abs(x)/wn)**3.55*abs(t)**4)
    yy=np.linspace(-1.,1.,31)
    b.grid([[point(x,t)for x in np.linspace(-wn,wn,23)]for t in yy],'tile',True)
    for i,x in enumerate(np.linspace(-wn,wn,round(w/.174))):
        b.line([point(x,t)for t in yy],.056,'tileA'if i%3 else'tileB',6)
        b.sphere(point(x,-1),(.073,.077,.079),'tileC',9,5)
    for s in (-1,1):
        b.line([point(s*wn,t)for t in yy],.116,'ridge',8)
        b.grid([[point(s*wn,t)for t in yy],[(cx+s*wn,y+t*dn,h-.23)for t in yy]],'red2',False,reverse=s<0)
    yy=y-dn+.61
    b.box(cx,y,h-.337,w-.82,d-.7,.28,'darkblue')
    for j in range(4):
        xx=cx+(w-1.15)*(j/3-.5)
        pillar(b,xx,yy,.05,h-.375,.167,2)
        if j==3:continue
        width=(w-1.15)/3
        beam(b,xx+width*.5,yy,h-1.115,width,.595,.776,2)
        shan(b,xx+width*.5,yy+.27,.053,width,h-1.081,2,j==1)
    b.box(cx,yy,0.,w-.88,1.56,.057,'stone')
    # The stone core and risers are fitted once beneath the two projections.
