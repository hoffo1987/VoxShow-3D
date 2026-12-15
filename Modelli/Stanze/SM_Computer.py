"""Terminale tutto in uno. Pulsante fisico e schermo 16:9 libero per il widget."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    front = (90, 0, 0)
    m.box("MI_Metallo", (0, 0, 1.1), (32, 21, 2.2), 4, .65, 3)
    m.box("MI_Metallo", (0, 4, 14), (9, 4, 26), 1.6)
    m.box("MI_Metallo", (0, -1, 30), (63, 39, 4), 2.6, .8, 3, front)
    m.box("MI_Metallo", (0, 2.5, 29), (43, 26, 4.2), 3, 1.2, 3, front)
    m.box("MI_Schermo", (0, -3.1, 31), (60, 33.75, .25), .53, rotation=front)
    m.rod("MI_Ottone", (26, -3, 12.35), (26, -3.7, 12.35), 1.15, 16)
    for x in (-10, 0, 10):
        m.box("MI_Alluminio", (x, 4.62, 37), (7.5, .9, .18), .42, rotation=front)
    return m.finish(name, 5000)


if __name__ == "__main__":
    export_static(__file__, build)
