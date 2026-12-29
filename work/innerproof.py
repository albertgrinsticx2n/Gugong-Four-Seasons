"""Small CPU-only daylight material and position checks for the new modules."""
import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from innercourt import *
from cinema import look,sun
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(SOURCEBLEND),load_ui=False,use_scripts=False)
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.device='CPU'
s.cycles.samples=7;s.cycles.use_adaptive_sampling=False
s.cycles.max_bounces=2;s.cycles.transparent_max_bounces=4
s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=False
s.render.use_persistent_data=False;s.render.threads_mode='FIXED';s.render.threads=2
s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.image_settings.compression=9;s.render.use_compositing=False
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.04
o=bpy.data.objects.new('校订 · 镜头',bpy.data.cameras.new('校订相机'));s.collection.objects.link(o);s.camera=o;o.rotation_mode='QUATERNION'
w=bpy.data.worlds.new('校订 · 晴');s.world=w;w.use_nodes=True
w.node_tree.nodes.get('Background').inputs['Color'].default_value=(.47,.6,.81,1)
sun(s.collection,-121,36,5.,(1,.82,.65),1.2)
s.frame_set(1383)
gs={c.get('标记'):c for parent in s.collection.children for c in parent.children}
items={32:[((17,-52,13),(0,-3,5.4),35)],53:[((-19,-67,22),(0,0,8.1),34),((13.,-31,6.1),(5,-13,5.2),24)],54:[((17.6,-30.1,7.5),(0.,0.,6.83),29),((.51,-5,1.81),(.05,-.315,2.4),17), ((.06,-3.59,2.54),(-4.15,.465,2.764),19), ((-.33,-3.45,2.21),(4.43,.411,2.64),18)],55:[((17,-59,15),(0,-.9,7.6),29),((5,-27,3.85),(3,-10,3.2),26)],60:[((21,-28,27),(0,0,7.16),29)],177:[((16,-36,19),(-2.,-2.9,3.53),26)],347:[((-19,-42,19),(0,0,6.27),32)]}
def test(n):
    print('核对',n,flush=True)
    bg=Builder()
    rec=types[n];origin=V(rec[2:5]);f=sites[str(n)]['foot']
    for k,c in gs.items():c.hide_render=k!=n
    bg.box(0,0,-3.,f[3]-f[0],f[4]-f[1],3.,'stone3')
    bg.box(0,0,-2.76,2048,2048,.141,'court')
    go=bg.make('检视地坪',s.collection,m=T(*origin))
    for i,(eye,at,mm)in enumerate(items[n]):
        look(s,origin+V(eye),origin+V(at),mm)
        if i>=1 and n==54:s.view_settings.exposure=3.35
        else:s.view_settings.exposure=0.
        s.render.filepath=str(WORK/f'proof{n:03d}_{i}.png')
        bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(go,do_unlink=True)
for v in (args if args else items):test(int(v))
print('OK',flush=True)
