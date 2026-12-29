import json, collections,os,re,sys,math
import numpy as np
def rd(w):return json.load(open(w+'.json',encoding='utf8'))
def obs(i):return rd(f'obs{i}')
def col(i):return rd(f'colA{i}' if os.path.exists(f'colA{i}.json') else f'coll{i}')
def fmt(bb):return ' '.join('%g'%round(float(v),2)for v in bb)
def bbox(O):
    a=np.array([o[3]for o in O])
    return list(a.min(axis=0)[:3])+list(a.max(axis=0)[3:]) if len(a)else []
def show(i,pat='',cp='',n=100,ms=False):
    for o in [o for o in obs(i) if re.search(pat,o[0]) and re.search(cp,str(o[4]))][:n]: print(o[0],fmt(o[3]),o[10],' '.join(o[9]) if ms else '')
def brief(i):
    O=obs(i)
    print('\n',i,len(O),fmt(bbox([o for o in O if o[1]=='MESH'])),int(sum(o[10] for o in O)/1000))
    c={o[0]:o for o in col(i)}
    def get(nm):
        res=[nm]
        for nn in c[nm][2]:res+=get(nn)
        return res
    for nm in c["Scene Collection"][2]:
        sub=set(get(nm))
        a=[o for o in O if o[1]=='MESH' and any(c in sub for c in o[4])]
        if not a:continue
        print(nm,len(a),'%dk'%(sum(o[10]for o in a)//1000),fmt(bbox(a)))
if __name__=='__main__':
    import argparse
    cli=argparse.ArgumentParser(description='Inspect one source model by index')
    cli.add_argument('index',type=int,choices=range(6))
    cli.add_argument('--name',default='')
    cli.add_argument('--collection',default='')
    cli.add_argument('--limit',default=100,type=int)
    cli.add_argument('--materials',action='store_true')
    cli.add_argument('--summary',action='store_true')
    arg=cli.parse_args()
    if arg.summary:brief(arg.index)
    else:show(arg.index,arg.name,arg.collection,arg.limit,arg.materials)
