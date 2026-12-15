"""Configuration and user-local paths. No machine-specific paths."""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCAL = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local")))
DATA = LOCAL / "LayerFetch"
LAYER_WALLPAPER = LOCAL / "WiredWalls" / "current.bmp"
DEFAULTS = {"portrait_size": 384, "detector_max_side": 1024, "face_threshold": 0.72,
            "face_padding": 1.19, "interval_seconds": 0.6, "random_patches": 6,
            "accent_brightness": 240, "shell": "powershell", "panel_rows": 15}

def load(path=None):
    cfg = dict(DEFAULTS)
    file = Path(path) if path else DATA / "config.json"
    if file.exists():
        raw = json.loads(file.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise ValueError("LayerFetch config must be an object")
        unknown = set(raw) - set(DEFAULTS)
        if unknown:
            raise ValueError("Unknown configuration keys: " + ", ".join(sorted(unknown)))
        cfg.update(raw)
    for key in ("portrait_size", "detector_max_side", "random_patches", "panel_rows"):
        if not isinstance(cfg[key], int) or not 1 <= cfg[key] <= 4096:
            raise ValueError(f"Invalid {key}")
    if not 0.1 <= float(cfg["face_threshold"]) <= 1:
        raise ValueError("face_threshold must be between 0.1 and 1")
    if not 0.1 <= float(cfg["interval_seconds"]) <= 60:
        raise ValueError("interval_seconds must be between 0.1 and 60")
    if not 1 <= float(cfg["face_padding"]) <= 4:
        raise ValueError("face_padding must be between 1 and 4")
    if cfg["shell"] not in ("powershell", "cmd"):
        raise ValueError("shell must be powershell or cmd")
    return cfg
