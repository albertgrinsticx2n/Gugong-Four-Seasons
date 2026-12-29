import sys,os,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from filmlight import *
from finish import mapped
rnd=random.Random(58231);U=rnd.uniform;choice=rnd.choice
def timed(o,a,b):
    for framev,h in [(-1,True),(max(-.6,a-.12),True),(a,False),(b,False),(b+.1,True)]:
        for path in ['hide_render','hide_viewport']:
            setattr(o,path,h);o.keyframe_insert(data_path=path,frame=frame(framev))
def garden(asset):
    flowers=asset.group('P1','宫外 · 海棠与碧桃')
    leaves=asset.group('Y1','秋苑 · 银杏与古松')
    groups=load_groups(0,lambda k:k[:5]in ('S43南苑','S42中段','S40中段','S41环城'))
    trees=collections.defaultdict(list)
    for g in groups.values():
        for ob in g.all_objects:trees[ob.name[:4]].append(ob)
    def tree(c,id,x,y,z,scale,angle,bloom=True):
        if c==leaves:
            pp=next(v for v in read('plantplan')if abs(v[0]-x)+abs(v[1]-y)<.003)
            _,_,x,y,ground,bs=pp
            if bs<.1:return
            z=ground-.047
            scale=(scale[0]*bs,scale[1]*bs,scale[2])if isinstance(scale,tuple) else(scale*bs,scale*bs,scale)
            if y<335:
                B=Builder()
                B.lathe(x,y,[(ground-.071,1.08),(ground+.071,1.08),(ground+.125,1.16),(ground+.174,1.126)],'stone2',16,False)
                B.cyl(x,y,ground+.174,.991,.017,'grass',20)
                B.make('方院石池 · 树穴',c)
        code='T%03d'%id
        assert trees[code],code
        for ob in trees[code]:
            if not bloom and '花与蕾'in ob.name:continue
            m=ob.matrix_basis.copy();m.translation=Vector((0,0,0))
            q=place(ob,c,T(x,y,z)@R(radians(angle))@S(*scale if isinstance(scale,tuple)else[scale]*3)@m)
            q.name=('春 · 'if c==flowers else'庭荫 · ')+ob.name
            if '花与蕾'in ob.name:timed(q,-.01,12.01)
            if '叶片' in ob.name and id in (243,255,259,273,286,37,59):timed(q,-.01,90.92)
    B=Builder()
    def bed(x,y,z,r):
        B.lathe(x,y,[(z-.175,r),(z+.064,r),(z+.119,r+.027),(z+.168,r)],['plinth','stone3','stone2'],24,False)
        B.cyl(x,y,z+.17,r-.147,.015,'grass',24)
        for j in range(round(125*r)):
            a=U(0,2*pi);f=U(.15,1.)**.51*(r-.16)
            xx=x+f*cos(a);yy=y+f*sin(a);zz=z+.178
            for l in range(5):
                t=U(0,2*pi);h=U(.03,.216);w=U(.009,.026)
                B.poly([(xx,yy,zz),(xx+w*cos(t),yy+w*sin(t),zz),(xx+sin(t)*h*.6,yy-cos(t)*h*.6,zz+h)],choice(['grass','leaf','pine2','oak']))
    for id,x,y,h,rot in [(56,96.26,-572.18,1.35,-12),(48,89.6,-571.31,1.46,37),(58,83.44,-571.93,1.417,97),(49,102.87,-572.91,1.1,183),(56,76.6,-570.63,1.223,14),(50,82.04,-582.64,1.13,-52),(58,91.84,-583.54,1.279,-176),(49,100.13,-583.26,1.165,-62),(48,109.37,-573.7,.921,76),(56,114.61,-579.3,.977,117)]:
        z=z0(y,x)+.011
        bed(x,y,z,2.19*h)
        tree(flowers,id,x,y,z+.156,h,rot)
    for id,x,y,h,rot in [(775,109,-563.7,1.22,20),(776,123.4,-569.8,1.063,80),(778,138,-557.2,1.06,73),(775,149,-556,1.25,154),(777,-121,-562,1.12,20)]:
        tree(flowers,id,x,y,z0(y,x)-.15,h,rot)
    B.make('海棠 · 青石池与簇草',flowers)
    # In the east precinct the old perimeter tree positions have been replaced by detailed original courts.
    # Scale measured ginkgo crowns more narrowly than the open-grown prototypes above the side walls.
    for id,x,y,h,rot in [(243,127.9,181.91,.962,-33),(259,109.3,201.3,.864,170),(255,133,201.47,.793,99),(273,77.31,156.81,.73,35),(243,83.,182.03,.939,276),(259,56.86,149.56,.869,263),(255,63,180.71,.857,62),(243,62.13,222.29,1.,44),(255,129.53,243.,.695,216),(286,113.1,232.19,.749,45),(243,111.4,272.74,.942,114),(273,130.1,293.41,.842,5),(243,84.5,299.97,.877,90),(255,98.1,298.79,.859,188),(259,62.33,298.97,1.209,250),(243,62.86,317.61,.882,32),(255,62.47,334.1,.821,271),(243,59.39,254.38,1.02,11),(286,-61.47,232.9,.932,-53),(255,-61.84,284.29,.978,84),(243,-63.7,321.,.83,2),(259,-60.63,307.5,.897,39),(243,188.5,253.28,.867,67),(259,-176.67,388,1.067,25)]:
        z=1.59 if 66.9<x<175 and 209<y<368 else z0(y,x)
        tree(leaves,id,x,y,z-.03,(h*.81,h*.82,h),rot)
    for x,y,h in [(-48,385,1.12),(20,351,1.03),(-22,354,1.04),(-27,408,.92),(34,370,.92),(22,405,1.12),(-56,228,.91),(74,190,1.04),(165,189,1.16),(192,264,.86),(-36,374,1.13),(-62,257,1.05),(150,176,1.06),(109,104,.95),(68,106,1.14)]:
        tree(leaves,244,x,y,z0(y,x)-.05,h,U(0,360))
def main():
    asset=Asset(9)
    garden(asset)
    try:from palace_lamps import lamps
    except ImportError:pass
    else:lamps(asset)
    try:from breezes import effects
    except ImportError:pass
    else:effects(asset)
    cache={}
    for m in list(bpy.data.materials):
        if m.library is None:mapped(m,cache)
    s=asset.s;s.render.fps=60;s.render.fps_base=1;s.frame_end=6960
    s.frame_set(1)
    for li in bpy.data.libraries:
        if not li.parent:li.filepath='//'+li.filepath.replace(chr(92),'/').split('/')[-1]
    bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
    bpy.context.view_layer.update()
    print('引用',[(li.filepath,li.is_missing)for li in bpy.data.libraries])
    table={k:[c.name,len(c.all_objects)]for k,c in asset.g.items()}
    store('groups9',table);print('GROUPS',table,flush=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(libpath(9)),compress=True,check_existing=False,relative_remap=False)
if __name__=='__main__':main()
