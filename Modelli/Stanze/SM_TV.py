"""Televisore del ristoro, pannello 16:9 con staffa snodata."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    front = (90, 0, 0)
    m.box("MI_Avorio", (0, -3, 44), (138, 88, 8), 5, 1.6, 4, front)
    m.box("MI_Metallo", (0, -7, 47), (130, 74, 1), 2.2, .35, 3, front)
    m.box("MI_Schermo", (0, -7.5, 47), (128, 72, .35), rotation=front)
    for x in (-11, 0, 11):
        m.box("MI_Metallo", (x, -7, 5.2), (8, 1.8, .38), .85, steps=3, rotation=front)
    m.rod("MI_Ottone", (57, -7, 5.2), (57, -7.5, 5.2), 1.1)
    m.box("MI_Metallo", (0, 6.8, 44), (42, 2, 33), .7)
    for x in (-13, 13):
        m.box("MI_Metallo", (x, 3.5, 44), (4.5, 5, 26), 1)
        m.rod("MI_Alluminio", (x-3, 4, 44), (x+3, 4, 44), 3.3)
    return m.finish(name, 5000)


if __name__ == "__main__":
    export_static(__file__, build)
