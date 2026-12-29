import bpy, sys, time, os, pathlib
from mathutils import Vector
s=bpy.context.scene
c=bpy.context.preferences.addons['cycles'].preferences
c.compute_device_type='OPTIX'
c.refresh_devices()
for d in c.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU'
s.render.engine='CYCLES'
s.cycles.samples=10
s.cycles.max_bounces=3
s.cycles.diffuse_bounces=2
s.cycles.glossy_bounces=2
s.cycles.use_denoising=True
s.cycles.denoiser='OPTIX'
s.cycles.use_adaptive_sampling=False
s.render.use_persistent_data=True
s.render.resolution_x=1920
s.render.resolution_y=1080
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.color_depth='8'
s.render.image_settings.compression=10
s.render.film_transparent=False
s.render.use_compositing=False
s.render.use_sequencer=False
s.render.use_motion_blur=False
s.camera.data.type='PERSP'
s.camera.data.lens=19
for j,loc in enumerate([(1,-60,4),(0,-58,5),(.15,-11,2.8),(.18,-10,2.9)]):
    s.camera.location=loc
    s.camera.rotation_euler=(Vector((0,3,10 if j<2 else 5))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=os.path.abspath(f'bench{j}.png')
    st=time.time()
    bpy.ops.render.render(write_still=True)
    print('BENCH',j,time.time()-st,flush=True)
