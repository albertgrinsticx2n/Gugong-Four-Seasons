from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys,math
root=Path(__file__).resolve().parent
def seq(names,w,n,out,tag=True,onefile=False):
    w=int(w);n=int(n);h=round(w*9/16)
    ds=Image.new('RGB',(w*n,math.ceil(len(names)/n)*h),(9,12,14))
    dd=ImageDraw.Draw(ds)
    for i,file in enumerate(names):
        x=(i%n)*w;y=i//n*h
        if not file.exists():continue
        with Image.open(file)as a:
            ds.paste(a.convert('RGB').resize((w,h),Image.Resampling.LANCZOS),(x,y))
        if tag:
            dd.rectangle((x,y,x+min(100,.28*w),y+14),(7,10,14))
            dd.text((x+2,y-1),file.stem,fill='white',font=ImageFont.load_default(size=12))
    ds.save(out,quality=95)
if __name__=='__main__':
    files=[]
    for expr in sys.argv[4:]:
        if '*'in expr:files.extend(sorted(root.glob(expr)))
        else:files.append(root/expr)
    seq(files,sys.argv[1],sys.argv[2],sys.argv[3])
