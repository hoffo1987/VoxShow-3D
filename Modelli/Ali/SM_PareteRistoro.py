"""Parete Ristoro. Geometria in galleria.py."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from galleria import build, export_static


if __name__ == "__main__":
    export_static(__file__, build)
