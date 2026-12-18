"""Punto di esportazione della nicchia. Identico riferimento per tutte le cifre."""

import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import export_model
from nicchia import BODY, build
from finiture_nicchia import generate


def assemble(name,fabric_folder):
    generate(fabric_folder,name==BODY)
    return build(name)


if __name__=="__main__":
    export_model(__file__,assemble,with_textures=True)
