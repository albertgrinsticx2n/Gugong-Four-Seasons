"""Locations used by the public production tools. Local overrides are optional."""
import os
from pathlib import Path
import shutil


def ffmpeg():
    override = os.environ.get("GUGONG_FFMPEG") or shutil.which("ffmpeg")
    if override:
        return override
    try:
        from imageio_ffmpeg import get_ffmpeg_exe
        return get_ffmpeg_exe()
    except ImportError:
        return "ffmpeg"


def chinese_font():
    choices = [
        os.environ.get("GUGONG_FONT"),
        "C:/Windows/Fonts/STKAITI.TTF",
        "C:/Windows/Fonts/simkai.ttf",
        "/System/Library/Fonts/Supplemental/Kaiti.ttc",
        "/usr/share/fonts/truetype/arphic/ukai.ttc",
        "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
    ]
    for path in choices:
        if path and Path(path).is_file():
            return path
    raise FileNotFoundError("Set GUGONG_FONT to a CJK font to regenerate inscriptions.")
