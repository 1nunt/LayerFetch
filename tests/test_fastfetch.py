import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import unittest
from src.fastfetch import make_config

class TestFastfetch(unittest.TestCase):
    def test_hd_image_uses_iterm(self):
        cfg = make_config("portrait.png", "#ffffff", "#aaaaaa")
        self.assertEqual(cfg["logo"]["type"], "iterm")
        self.assertNotEqual(cfg["logo"]["type"], "file-raw")

    def test_panel_does_not_render_ascii_image(self):
        cfg = make_config("portrait.png", "#ffffff", "#aaaaaa", panel=True)
        self.assertEqual(cfg["logo"]["type"], "data-raw")
        self.assertNotIn("shell", cfg["modules"])
