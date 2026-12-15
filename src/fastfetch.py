"""Generate Fastfetch configuration; portraits are PNG, never ASCII mosaics."""
import json
from pathlib import Path

MODULES = ["title", "separator", "os", "kernel", "uptime", "shell",
           "terminal", "display", "cpu", "gpu", "memory", "disk"]

def make_config(portrait_path, accent, body, panel=False):
    config = {
        "logo": {"type": "data-raw", "source": " " * 26, "padding": {"left": 2, "right": 3}}
                if panel else
                {"type": "iterm", "source": str(Path(portrait_path).resolve()),
                 "width": 26, "height": 12, "padding": {"left": 2, "right": 3}},
        "display": {"pipe": False, "color": {"keys": accent, "output": body, "title": accent},
                    "separator": "  ", "key": {"width": 11}},
        "modules": MODULES.copy(),
    }
    if panel:
        config["modules"] = [m for m in config["modules"] if m != "shell"]
    return config

def write_config(path, config):
    from .io import atomic_write
    atomic_write(Path(path), json.dumps(config, indent=2).encode("utf-8"))
