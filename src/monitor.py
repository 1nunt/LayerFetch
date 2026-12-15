"""Live monitor for WezTerm's independent upper pane."""
import argparse
import base64
import os
import subprocess
import sys
import time

from .config import DATA, DEFAULTS, load
from .main import generate
from .wallpaper import fingerprint, layer_wallpaper

def run(once=False):
    if sys.platform == "win32" and sys.stdout.isatty():
        import ctypes
        kernel = ctypes.windll.kernel32
        handle = kernel.GetStdHandle(-11)
        mode = ctypes.c_ulong()
        if kernel.GetConsoleMode(handle, ctypes.byref(mode)):
            kernel.SetConsoleMode(handle, mode.value | 4)
    cfg = DEFAULTS
    last = None
    error = None
    while True:
        try:
            cfg = load()
            source = layer_wallpaper()
            current = fingerprint(source)
            if current != last:
                frame = generate()
                ff = DATA / "bin" / "fastfetch.exe"
                if not ff.exists():
                    raise FileNotFoundError("Missing Fastfetch: reinstall LayerFetch")
                # Upper pane only; never clear or restart the interactive shell below.
                sys.stdout.write("\x1b[?25l\x1b[2J\x1b[H\n")
                sys.stdout.flush()
                subprocess.run([str(ff), "-c", str(DATA / "panel.jsonc")], check=True)
                # Notify background windows too. WezTerm throttles update-status without focus.
                if sys.stdout.isatty() and not once:
                    token = base64.b64encode(frame["image"].encode()).decode("ascii")
                    sys.stdout.write(f"\x1b]1337;SetUserVar=layerfetch={token}\x07")
                sys.stdout.write("\x1b[?25l")
                sys.stdout.flush()
                last = current
                error = None
                if once:
                    return 0
        except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as exc:
            if error != str(exc):
                error = str(exc)
                sys.stderr.write("LayerFetch: " + error + "\n")
            last = None
            if once:
                return 1
        time.sleep(float(cfg["interval_seconds"]))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--once", action="store_true")
    args = parser.parse_args()
    return run(args.once)

if __name__ == "__main__":
    raise SystemExit(main())
