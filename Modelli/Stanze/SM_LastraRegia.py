"""Vetro traslucido della regia, separato dal telaio Nanite."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from SM_Vetrata import glass
from comune import export_model

if __name__ == "__main__":
    export_model(__file__, glass)
