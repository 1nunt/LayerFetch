"""Start the monitor independently of the terminal's working directory."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.monitor import main

if __name__ == "__main__":
    raise SystemExit(main())
