import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import json
import tempfile
import unittest
from pathlib import Path
from src.config import load

class TestConfig(unittest.TestCase):
    def test_defaults(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(load(Path(directory) / "missing.json")["portrait_size"], 384)

    def test_overrides(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.json"
            path.write_text(json.dumps({"interval_seconds": 1.25}), encoding="utf-8")
            self.assertEqual(load(path)["interval_seconds"], 1.25)

    def test_unknown_key_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.json"
            path.write_text(json.dumps({"secret": "no"}), encoding="utf-8")
            with self.assertRaises(ValueError):
                load(path)

    def test_invalid_interval_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.json"
            path.write_text(json.dumps({"interval_seconds": 0}), encoding="utf-8")
            with self.assertRaises(ValueError):
                load(path)
