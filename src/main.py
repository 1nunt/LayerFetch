"""LayerFetch generation entry point. Requires Layer to be running."""
import argparse
import json
import sys
import time
from pathlib import Path

from .config import DATA, ROOT, load
from .face_detection import crop, portrait
from .fastfetch import make_config, write_config
from .io import atomic_write
from .palette import extract
from .wallpaper import layer_wallpaper

def generate(config=None, wallpaper=None):
    import cv2 as cv
    import numpy as np
    cfg = load(config)
    source = layer_wallpaper(wallpaper)
    image = cv.imdecode(np.fromfile(str(source), dtype=np.uint8), cv.IMREAD_COLOR)
    if image is None:
        raise ValueError("Layer wallpaper is not a readable image: " + str(source))
    image_crop, mode = crop(image, DATA / "models", cfg, cv=cv, np=np)
    highres = portrait(image_crop, cfg["portrait_size"], cv=cv)
    success, png = cv.imencode(".png", highres)
    if not success:
        raise RuntimeError("Could not encode portrait PNG")
    DATA.mkdir(parents=True, exist_ok=True)
    # Versioned image name avoids WezTerm image cache retaining the previous wallpaper.
    stamp = str(time.time_ns())
    image_path = DATA / ("portrait-" + stamp + ".png")
    atomic_write(image_path, png.tobytes())
    accent, body, bg = extract(image, cfg, cv=cv, np=np)
    write_config(DATA / "fastfetch.jsonc", make_config(image_path, accent, body))
    write_config(DATA / "panel.jsonc", make_config(image_path, accent, body, panel=True))
    atomic_write(DATA / "theme.json", json.dumps(
        {"accent": accent, "foreground": body, "background": bg,
         "portrait": str(image_path), "mode": mode}, indent=2
    ).encode("utf-8"))
    # Keep no more than 4 recent generated portraits.
    old_files = sorted(DATA.glob("portrait-*.png"), key=lambda p: p.stat().st_mtime_ns)
    for old in old_files[:-4]:
        old.unlink(missing_ok=True)
    return {"image": str(image_path), "mode": mode, "accent": accent}

def main():
    parser = argparse.ArgumentParser(description="LayerFetch for Layer")
    parser.add_argument("--config", help="Path to optional JSON configuration")
    parser.add_argument("--once", action="store_true", help="Generate a single frame")
    args = parser.parse_args()
    try:
        print(json.dumps(generate(args.config)))
    except (OSError, ValueError, RuntimeError) as exc:
        print("LayerFetch: " + str(exc), file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
