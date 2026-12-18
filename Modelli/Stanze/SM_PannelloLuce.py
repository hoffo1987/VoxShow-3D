"""Esportazione del controllo della luce. Fronte +X e asse verticale Z."""

import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import export_model
from pannello_luce import export_part

if __name__=="__main__":
    export_model(__file__,export_part,with_textures=True)
