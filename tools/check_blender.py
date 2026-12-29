"""Open project files with Blender 5.2 in read-only mode and check assets and cameras."""
import argparse
from pathlib import Path
from math import pi, radians
import sys
import hashlib
import json

import bpy
import numpy as np
from mathutils import Quaternion

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--root", type=Path, default=ROOT)
parser.add_argument("--scope", nargs="+", choices=["main", "shots", "gallery", "originals", "covers", "libraries", "construction"], default=["main", "shots", "gallery"])
opts = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
base = opts.root.resolve()
project = base / "outputs" / "宫阙四时"
checks = json.loads((ROOT / "tools" / "blender_reference.json").read_text(encoding="utf-8"))


def verify_motion(scene):
    frames = list(range(scene.frame_start, scene.frame_end + 1))
    params = np.load(ROOT / "work" / "flight.npy", allow_pickle=False)
    poses = params[frames[0] + 9:frames[-1] + 10]
    tracks = {}
    for obj in (scene.camera, scene.camera.data):
        ad = obj.animation_data
        curves = ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
        for curve in curves:
            tracks[curve.data_path, curve.array_index] = curve
    pos = np.asarray([[tracks["location", i].evaluate(f) for i in range(3)] for f in frames])
    quat = np.asarray([[tracks["rotation_quaternion", i].evaluate(f) for i in range(4)] for f in frames])
    lens = np.asarray([tracks["lens", 0].evaluate(f) for f in frames])
    targets = np.asarray([tuple(Quaternion((0, 0, 1), -radians(h)) @
                          Quaternion((1, 0, 0), pi * .5 + radians(e)) @
                          Quaternion((0, 0, 1), radians(r))) for h, e, r in poses[:, 4:7]])
    delta = np.linalg.norm(pos - poses[:, 1:4], axis=1)
    ang = np.minimum(np.linalg.norm(quat - targets, axis=1), np.linalg.norm(quat + targets, axis=1))
    assert delta.max() < .0005 and ang.max() < .0002
    assert abs(lens - poses[:, 7]).max() < .0001
    print("Verified camera", len(frames), "frames, max error (m)", round(float(delta.max()), 8), flush=True)


def inside(path, parent):
    p = Path(bpy.path.abspath(path, library=parent)).resolve(strict=True)
    assert path.startswith("//") and p.is_relative_to(base), (path, p)
    return p.name


def check(row):
    path = base / row["file"]
    print("Opening", row["file"], flush=True)
    assert path.is_file(), path
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    data = bpy.data
    scene = bpy.context.scene
    assert Path(data.filepath).resolve() == path.resolve()
    for group in ("objects", "collections", "meshes", "materials", "images", "actions", "cameras",
                  "libraries", "lights", "node_groups", "worlds", "sounds", "fonts", "curves"):
        missing = [o.name for o in getattr(data, group) if o.is_missing]
        assert not missing, (path.name, group, missing[:5])
    # Blender may already have rebased nested Library.filepath onto the open file.
    # Resolve that path first, then the parent library for still-relative links.
    libs = []
    for lib in data.libraries:
        direct = Path(bpy.path.abspath(lib.filepath))
        libs.append(inside(lib.filepath, None if direct.is_file() else lib.parent))
    files = [inside(im.filepath, im.library) for im in data.images
             if im.source == "FILE" and im.filepath and not im.packed_file]
    for seq in (data.fonts, data.movieclips, data.sounds, data.volumes, data.cache_files):
        for item in seq:
            fp = getattr(item, "filepath", "")
            if fp and fp != "<builtin>" and not getattr(item, "packed_file", None):
                inside(fp, item.library)
    if "dependencies" in row:
        assert sorted(libs + files) == sorted(row["dependencies"]), (libs, files)
    if "objects" in row:
        assert len(scene.objects) == row["objects"], (path, len(scene.objects), row["objects"])
    if row["kind"] == "construction":
        assert len(libs) == row["libraries"] and len(files) == row["images"]
    if row["kind"] == "covers":
        assert {o.name for o in scene.objects if o.type == "CAMERA"} == {"中轴参考 · 庭院分布", "中轴参考 · 城楼剪影"}
        assert sum(o.type == "LIGHT" and o.data.type == "SUN" for o in scene.objects) == 1
        assert abs(scene.camera.data.lens - 60.0) < .0001
    if row["kind"] == "originals":
        assert len(data.meshes) == row["meshes"] and len(data.materials) == row["materials"]
        assert len(data.scenes) == row["scenes"]
        assert sum(bool(im.packed_files) for im in data.images) == row["packed"]
    if row["kind"] in ("main", "shots"):
        render = scene.render
        assert render.resolution_percentage == 100 and render.engine == "CYCLES"
        assert (render.resolution_x, render.resolution_y, render.fps, render.fps_base) == (1920, 1080, 60, 1)
        assert scene.unit_settings.scale_length == 1 and scene.unit_settings.system == "METRIC"
        assert [scene.frame_start, scene.frame_end] == row["range"]
        assert scene.frame_step == 1 and render.use_motion_blur
        assert abs(render.motion_blur_shutter - .39) < .0001
        assert len(scene.timeline_markers) == row["markers"]
        verify_motion(scene)
    if row["kind"] == "main":
        strip = scene.sequence_editor.strips[0]
        assert strip.frame_final_start == 1 and strip.frame_final_duration == 6960
        assert hashlib.sha256(strip.sound.packed_file.data).hexdigest() == row["mix"]
    if row["kind"] == "gallery":
        assert len(scene.timeline_markers) == 3
        for n, name in enumerate(row["cameras"], 1):
            scene.frame_set(n)
            assert scene.camera.name.endswith(name)
    print("PASS", row["file"], len(scene.objects), len(libs), len(files), flush=True)


if __name__ == "__main__":
    verified = 0
    for category in opts.scope:
        for entry in checks:
            if entry["kind"] == category:
                check(entry)
                verified += 1
    print("READBACK COMPLETE", verified, flush=True)
