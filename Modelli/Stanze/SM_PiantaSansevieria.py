"""Sansevieria con sottovaso in gres, per gli otto studi."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import export_model
from chiome import build

if __name__=="__main__":
    export_model(__file__,build,with_textures=True)
