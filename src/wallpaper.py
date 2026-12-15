"""Layer is mandatory. Never read unrelated or personal library metadata."""
from pathlib import Path
from .config import LAYER_WALLPAPER

def layer_wallpaper(path=None):
    file = Path(path) if path is not None else LAYER_WALLPAPER
    if not file.is_file():
        raise FileNotFoundError(
            "Layer is required: no current.bmp at " + str(file) +
            ". Start Layer and select a wallpaper first."
        )
    return file

def fingerprint(file):
    stat = file.stat()
    return (stat.st_mtime_ns, stat.st_size, stat.st_ino)
