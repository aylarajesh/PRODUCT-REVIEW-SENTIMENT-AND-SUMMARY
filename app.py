import sys
from pathlib import Path

# Add src/ to Python's import path so productreviewsentimentandsummary can be imported
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from productreviewsentimentandsummary.ui import build_ui

demo = build_ui()

if __name__ == "__main__":
  demo.launch()