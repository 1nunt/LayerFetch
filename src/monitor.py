"""Live monitor for WezTerm's independent upper pane."""
import argparse
import json
import os
import subprocess
import sys
import time

from .config import DATA, load
from .main import generate
from .wallpaper import fingerprint, layer_wallpaper

def run(once=False):
    last = None
    while True:
        try:
            cfg = load()
            source = layer_wallpaper()
            current = fingerprint(source)
            if current != last:
                generate()
                ff = DATA / "bin" / "fastfetch.exe"
                if not ff.exists():
                    raise FileNotFoundError("Missing Fastfetch: reinstall LayerFetch")
                # Upper pane only; never clear or restart the interactive shell below.
                sys.stdout.write("\x1b[H\x1b[2J")
                sys.stdout.flush()
                subprocess.run([str(ff), "-c", str(DATA / "panel.jsonc")], check=True)
                last = current
                if once:
                    return 0
        except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as exc:
            sys.stderr.write("LayerFetch: " + str(exc) + "\n")
            if once:
                return 1
        time.sleep(float(cfg["interval_seconds"]) if "cfg" in locals() else 1)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--once", action="store_true")
    args = parser.parse_args()
    return run(args.once)

if __name__ == "__main__":
    raise SystemExit(main())
