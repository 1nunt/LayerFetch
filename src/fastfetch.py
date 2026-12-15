"""Generate Fastfetch configuration; portraits are PNG, never ASCII mosaics."""
import json
from pathlib import Path

MODULES = ["title", "separator", "os", "kernel", "uptime", "shell",
           "terminal", "display", "cpu", "gpu", "memory", "disk"]

def make_config(portrait_path, accent, body, panel=False):
    config = {
        "logo": {"type": "data-raw", "source": " " * 26, "padding": {"left": 1, "right": 2}}
                if panel else
                {"type": "iterm", "source": str(Path(portrait_path).resolve()),
                 "width": 26, "height": 12, "padding": {"left": 2, "right": 3}},
        "display": {"pipe": False, "color": {"keys": accent, "output": body, "title": accent},
                    "separator": "  ", "key": {"width": 11}},
        "modules": MODULES.copy(),
    }
    if panel:
        rows = [
            ("os", "Sistema"), ("kernel", "Kernel"), ("uptime", "Ligado"),
            ("datetime", "Hora"), ("terminal", "Terminal"), ("display", "Monitor"),
            ("cpu", "CPU"), ("gpu", "GPU"), ("memory", "RAM"), ("disk", "Disco"),
        ]
        formats = {"datetime": "{hour}:{minute}:{second}", "gpu": "{name}"}
        config["modules"] = ["title", "separator"]
        for kind, label in rows:
            module = {"type": kind, "key": label}
            if kind in formats:
                module["format"] = formats[kind]
            config["modules"].append(module)
    return config

def write_config(path, config):
    from .io import atomic_write
    atomic_write(Path(path), json.dumps(config, indent=2).encode("utf-8"))
