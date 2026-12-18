"""Coppia di cifre 05 della sala prove."""

import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from SM_NicchiaStudio import assemble, export_model

if __name__=="__main__":
    export_model(__file__,assemble,with_textures=True)
