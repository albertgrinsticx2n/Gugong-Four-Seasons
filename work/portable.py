"""Open a real second copy from a separate path, without any Blender search paths or scripts."""
from pathlib import Path
import sys, hashlib, math
sys.path.insert(0,str(Path(__file__).resolve().parent))
import assembly
import verifyassembly
from assembly import ROOT, PROJECT, CUES, frame, bounds, store, read, progress, bpy
relocated=(ROOT/'checks'/'relocate'/PROJECT.name).resolve()
assembly.PROJECT=relocated
assembly.SHOTS=relocated/'分镜'
assembly.PARTS=relocated/'构件库'
def relative_ref(item,parent):
    path=item.filepath
    assert path.startswith('//'),(item.name,path)
    resolved=Path(bpy.path.abspath(path,library=parent)).resolve(strict=True)
    assert resolved.is_relative_to(relocated),(path,resolved)
    return resolved.relative_to(relocated).as_posix()
def validate(j):
    path=assembly.shotpath(j)
    s=assembly.openunit(j)
    assert Path(bpy.data.filepath).resolve()==path.resolve()
    assert s.unit_settings.system=='METRIC' and s.unit_settings.scale_length==1
    assert s.render.resolution_percentage==100 and s.render.engine=='CYCLES'
    assert s.render.use_motion_blur and abs(s.render.motion_blur_shutter-.39)<.0001
    assert s.frame_step==1 and s.render.image_settings.file_format=='PNG'
    assert s.camera.data.clip_start<.35
    lo,hi=bounds(j)
    assert sorted((x.frame,x.name)for x in s.timeline_markers)==sorted((frame(t),n)for t,n in CUES if lo<=frame(t)<=hi)
    assert not s.render.filepath or s.render.filepath.startswith('//')
    verifyassembly.assess(s,j)
    b=bpy.data
    libs=sorted(relative_ref(li,li.parent)for li in b.libraries)
    hdr=sorted(relative_ref(im,im.library)for im in b.images if im.source=='FILE'and im.filepath and not im.packed_file)
    missing=[(k,d.name)for k in ('curves','meshes','materials','collections','objects','node_groups','actions','images','worlds','lights','libraries','textures','cameras','fonts','sounds')for d in getattr(b,k)if d.is_missing]
    assert not missing,missing[:8]
    missing_paths=[]
    for k in ('fonts','movieclips','sounds','volumes','cache_files'):
        for d in getattr(b,k):
            fp=getattr(d,'filepath','')
            if fp and fp!='<builtin>' and not getattr(d,'packed_file',None):
                missing_paths.append((k,d.name,relative_ref(d,d.library)))
    extra={}
    if j<0:
        verifyassembly.extract(s)
        assert set(libs)=={'构件库/'+f.name for f in assembly.PARTS.glob('*.blend')}
        assert set(hdr)=={'天光/'+f.name for f in (relocated/'天光').glob('*.hdr')}
        marks=sorted([int(c['标记']) for c in s.collection.children_recursive if c.name.endswith(' · 校订')and '标记'in c])
        assert marks==sorted(int(k)for k in read('inner/edits')),marks
        snd=s.sequence_editor.strips[0].sound.packed_file
        with (ROOT/'sound'/'mixfilm.wav').open('rb')as f:
            code=hashlib.file_digest(f,'sha256').hexdigest()
        assert hashlib.sha256(snd.data).hexdigest()==code
        extra=dict(updated=marks,packed_mix_sha256=code,packed_bytes=snd.size)
    result=dict(file=path.name,meters_per_unit=s.unit_settings.scale_length,libraries=libs,skies=hdr,other_paths=missing_paths,
        markers=len(s.timeline_markers),objects=len(s.objects),unique_mesh_data=len(b.meshes),missing=missing,clip=s.camera.data.clip_start,
        samples=s.cycles.samples,adaptive=s.cycles.use_adaptive_sampling,engine=s.render.engine,version=bpy.app.version_string,**extra)
    store('checks/copy%02d'%j,result)
    progress('异地打开通过',j,result)
if __name__=='__main__':
    for i in sys.argv[sys.argv.index('--')+1:]:validate(int(i))
