from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from job import *
import bpy
def audio_track(s):
    seq=s.sequence_editor_create()
    soundname='宫阙四时 · 配乐与环境声'
    strip=seq.strips.new_sound(soundname,str(ROOT/'sound'/'mixfilm.wav'),1,1)
    sound=strip.sound
    sound.name=soundname
    sound.pack()
    assert sound.packed_file and sound.packed_file.size>1e6
    sound.filepath='//宫阙四时·混音.wav'
    s.render.use_sequencer=False
    s.render.fps=60;s.render.fps_base=1
    s.sync_mode='AUDIO_SYNC'
    s.render.ffmpeg.audio_mixrate=48000
    s.render.ffmpeg.audio_channels='STEREO'
    s.render.ffmpeg.audio_codec='AAC'
    s.render.ffmpeg.audio_bitrate=320
    print('混音',strip.frame_final_start,strip.frame_final_end,strip.frame_final_duration,sound.packed_file.size,flush=True)
    assert strip.frame_final_duration==6960
def sound_check(s):
    strip=s.sequence_editor.strips[0]
    assert strip.sound.packed_file and strip.sound.packed_file.size>1e6
    assert strip.frame_final_duration==6960 and strip.frame_final_start==1
    print('音轨内置',strip.name,strip.sound.filepath,strip.sound.packed_file.size,flush=True)
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.fps=60;s.render.fps_base=1;s.frame_end=6960
    audio_track(s)
    f=ROOT/'checks'/'audio_check.blend'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(f),relative_remap=False,compress=False)
    bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
    sound_check(bpy.context.scene)
