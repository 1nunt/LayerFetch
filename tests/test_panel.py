"""Regression checks for the panel and launching from an unrelated directory."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from src.fastfetch import make_config

ROOT = Path(__file__).resolve().parents[1]


class PanelTests(unittest.TestCase):
    def test_start_outside_project_requires_layer(self):
        with tempfile.TemporaryDirectory() as directory:
            env = dict(os.environ, LOCALAPPDATA=directory)
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "panel.py"), "--once"],
                cwd=directory, env=env, capture_output=True, text=True, timeout=15,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("Layer is required", result.stderr)
            self.assertNotIn("ModuleNotFoundError", result.stderr)

    def test_original_panel_layout(self):
        cfg = make_config("portrait.png", "#abcdef", "#ffffff", panel=True)
        self.assertEqual(len(cfg["logo"]["source"]), 26)
        self.assertEqual(len(cfg["modules"]), 12)
        labels = [item["key"] for item in cfg["modules"][2:]]
        self.assertEqual(labels, ["Sistema", "Kernel", "Ligado", "Hora", "Terminal",
                                  "Monitor", "CPU", "GPU", "RAM", "Disco"])
        self.assertEqual(cfg["modules"][9]["format"], "{name}")
