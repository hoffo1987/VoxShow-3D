"""Rack della regia. Origine al pavimento sotto il centro delle guide."""

import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import export_model
from regia import Rack
from cassa_rack import cabinet
from patchbay import patch
from pannelli_rack import controls
from retro_rack import rear


def build(name, sections=None):
    m=Rack()
    for module in (cabinet,controls,patch,rear):
        start=len(m.vertices)
        module(m)
        if sections is not None:
            sections[module.__name__]=range(start,len(m.vertices))
    m.collision((0,0,60),(62,58,120))
    return m.complete(name)


def assemble(name,fabric_folder):
    from banco_ottico import generate
    from serigrafia import generate as print_panels
    generate(fabric_folder,False)
    print_panels(fabric_folder)
    return build(name)


if __name__=="__main__":
    export_model(__file__,assemble,with_textures=True)
