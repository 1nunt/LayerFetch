import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import tempfile
import unittest
from pathlib import Path
from src.wallpaper import layer_wallpaper, fingerprint

class TestLayerRequired(unittest.TestCase):
    def test_fails_without_layer(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(FileNotFoundError, "Layer is required"):
                layer_wallpaper(Path(directory) / "current.bmp")

    def test_accepts_layer_file(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "current.bmp"
            file.write_bytes(b"BMP")
            self.assertEqual(layer_wallpaper(file), file)
            self.assertEqual(fingerprint(file)[1], 3)
