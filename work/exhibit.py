"""Offline detail index for the four sets of stationary companion cameras."""
from roomdata import *
import html
from urllib.parse import quote
import sys
def render(test=False):
    base=(ROOT/'player.template').read_text(encoding='utf8')
    css=base.split('<style>',1)[1].split('.actions .action{',1)[0]
    captions={
      'T':['从西侧斜看金龙柱与宝座，留意朱漆、贴金和蓝绿彩画在不同入射角下的反光。','从金台东侧看御座。座后屏风的金龙逐扇展开，两侧高几上各有一头驮瓶铜象。','从金台上方斜仰。天花方格向内收拢，金龙与悬珠位于藻井中心。'],
      'Z':['从明间望去，先看黄地黑字的匾联，再看座后地屏与两侧槅扇。','近看御座、地衣和高几上的香具。座前留出的空间能从侧面看清。','转向西侧，肩舆长杆沿着柱列伸出。肩舆保留原模型的示意造型。'],
      'B':['从明间向北看，宝座上方悬有「皇建有极」匾。两侧的珐琅香筒和纱罩宫灯分立在朱柱之前。','从西侧近看宝座的圈背和扶手。镂雕金龙从椅背延伸到扶手端头，右侧是纱罩宫灯。','转向东暖阁。门楣上的金龙和两侧额枋的蓝绿彩画连成一线，抬头可见井口天花。'],
      'J':['从明间看无为匾与宝座。团龙天花取自太和殿模型，屏心节录《交泰殿铭》开篇十六字。','西次间的自鸣钟正对东侧滴漏。看表盘的罗马数字、两道围廊与描金栏板。','东次间的重檐木亭内置数层方壶。近处可见圆形受水壶及抱箭铜人。']}
    index=[]
    for h,nm in HALLS.items():
        for k,row in enumerate(POSITIONS[h]):
            path=picture(h,k)
            if test:
                alt={'T':['footage/proof/g_02289.png','study/reel3-04180.png','../outputs/宫阙四时/剧照/太和殿·蟠龙藻井.png'],
                    'Z':['rooms/Z1.png','rooms/Z2.png','rooms/Z3.png'],'B':['footage/edges/s04_03521.png','footage/edges/s04_03602.png','footage/edges/s05_03683.png'],'J':['rooms/J1.png','rooms/new_J2.png','rooms/new_J3.png']}
                url=(ROOT/alt[h][k]).resolve().as_uri()
            else:
                assert path.exists() and roomfile(h).is_file(),path
                url=path.name
            index.append([nm,row[0],captions[h][k],url,roomfile(h).name,k+1,row[3]])
    template=(ROOT/'exhibit.template').read_text(encoding='utf8')
    nav=''.join(f'<button data-n="{3*i}" aria-pressed="false">{nm}</button>'for i,nm in enumerate(HALLS.values()))
    src=template.replace('@@CSS@@',css).replace('@@INDEX@@',json.dumps(index,ensure_ascii=False)).replace('@@NAV@@',nav)
    for k,v in {'URL':index[0][3],'TITLE':index[0][1],'DESC':index[0][2]}.items():src=src.replace('@@'+k+'@@',v)
    assert '@@' not in src
    if not test:assert 'file:'not in src
    out=(ROOT/'checks'/'roompreview.html')if test else GALLERY/'细览.html'
    out.write_text(src,encoding='utf8');print(out,flush=True)
if __name__=='__main__':render('test'in sys.argv)
