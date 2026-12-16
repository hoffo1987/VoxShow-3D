"""Boiserie da 92 × 270 cm, fresature di bordo e fondo in feltro."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    m.box("MI_Tela", (0, 0, 135), (91.98, 3, 270), .45, .2)
    for i in range(16):
        x = (i-7.5)*5.75
        m.box("MI_Legno", (x, -3, 135), (3.77, 3.78, 269.8), .39, .21)
    for z in (4, 266):
        m.box("MI_Ottone", (0, -5, z), (91.94, .72, .87), .28, .12)
    m.collision((0,-1.7,135), (92, 6.5, 270))
    return m.finish(name, 90000)


if __name__ == "__main__":
    export_static(__file__, build)
