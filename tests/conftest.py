import sys
from pathlib import Path

# Project root directory (where 'app' folder is located)
ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))
