"""Targa con due campi liberi per i widget numero e nome."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    front = (90, 0, 0)
    m.box("MI_Metallo", (0, .35, 6), (44, 12, 2.5), 1.8, .45, 3, front)
    m.box("MI_Ottone", (-15.8, -1, 6), (9.5, 9.5, .55), 1, .2, 2, front)
    m.box("MI_Avorio", (5.1, -1, 6), (30.4, 9.5, .55), 1, .2, 2, front)
    for x in (-17, 17):
        m.box("MI_Metallo", (x, 1.85, 6), (3, .5, 6))
    return m.finish(name, 1000)


if __name__ == "__main__":
    export_static(__file__, build)
