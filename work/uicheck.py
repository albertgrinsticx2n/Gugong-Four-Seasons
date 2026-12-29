from job import *
import subprocess,sys,tempfile,shutil
import os
exe=(os.environ.get("GUGONG_CHROME") or shutil.which('google-chrome') or shutil.which('chromium')
     or ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" if sys.platform=="darwin"
         else "C:/Program Files/Google/Chrome/Application/chrome.exe"))
flags=['--headless=new','--disable-gpu','--disable-background-networking','--disable-component-update','--disable-sync','--no-first-run','--no-default-browser-check','--hide-scrollbars','--allow-file-access-from-files','--mute-audio','--disable-extensions']
q=ROOT/'checks'
def check(local=True,sizes=('1500,968','414,1470')):
    page=(q/'preview.html'if local else PROJECT/'飞行导览.html')
    if 'stills'in sys.argv:page=q/'四时分镜.html'
    if 'rooms'in sys.argv:page=(q/'roompreview.html'if local else PROJECT/'殿内细览'/'细览.html')
    if 'copy'in sys.argv:page=q/'relocate'/PROJECT.name/page.relative_to(PROJECT)
    with tempfile.TemporaryDirectory(dir=q,ignore_cleanup_errors=True) as temp:
        for size in sizes:
            out=q/(('roomcheck'if 'rooms'in sys.argv else 'screen')+size.split(',')[0]+'.png')
            src=page
            if int(size.split(',')[0])<500:
                width,height=map(int,size.split(','))
                src=q/'sim-phone.html'
                src.write_text(f'<html><style>body{{margin:0}}</style><iframe src="{page.as_uri()}" width="{width}" height="{height}" style="border:none"></iframe></html>',encoding='utf8')
            cmd=[exe,*flags,'--user-data-dir='+str(temp),'--window-size='+size,'--screenshot='+str(out),'--virtual-time-budget=800',src.as_uri()]
            p=subprocess.run(cmd,timeout=35,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),capture_output=True)
            print(size,p.returncode,out.stat().st_size if out.is_file() else p.stderr[-390:])
if __name__=='__main__':check('final'not in sys.argv)
