"""Plafoniera con tre finestre per lato e diffusore inferiore separato."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    m.box("MI_Metallo", (0, 0, 5), (68, 46, 9), 7, 1.8, 4)
    m.box("MI_Opale", (0, 0, .5), (59, 37, 1), 5, .3, 4)
    m.box("MI_LED", (0, 0, 9.5), (62, 40, 1.2), 5)
    m.box("MI_Metallo", (0, 0, 11), (46, 25, 2.5), 4)
    for side in (-1, 1):
        for x in (-16, 0, 16):
            m.box("MI_LED", (x, side*23, 5.4), (12, 2.6, .24), 1.25, steps=3, rotation=(90, 0, 0))
    return m.finish(name, 1000)


if __name__ == "__main__":
    export_static(__file__, build)
