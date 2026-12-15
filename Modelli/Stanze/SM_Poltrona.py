"""Poltrona da cinema in velluto con seduta abbassata e cerniere laterali."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    dark, teal = "MI_Metallo", "MI_Petrolio"
    m.box(dark, (0, 4, 2), (54, 51, 4), 5, 1)
    m.box(dark, (0, 6, 20), (31, 24, 34), 5, 2)
    m.box(dark, (0, 21, 68), (56, 83, 12), 10, 4, 5, (80, 0, 0))
    m.box(teal, (0, 15, 73), (55, 72, 15), 12, 7, 6, (80, 0, 0))
    m.box(teal, (0, 10, 98), (44, 21, 10), 9, 4, 5, (80, 0, 0))
    m.box(dark, (0, -9, 35), (51, 51, 7), 7, 2)
    m.box(teal, (0, -9, 42), (53, 53, 12), 10, 5.8, 5)
    for side in (-1, 1):
        x = side*32
        m.box(dark, (x, 0, 38), (10, 52, 48), 4, 3, 4)
        m.box("MI_Legno", (x, -2, 62), (11, 54, 4.5), 5, 2, 4)
        m.rod(dark, (x, 7, 37), (side*38, 7, 37), 6.6, 24)
        m.rod("MI_Ottone", (side*38, 7, 37), (side*38.65, 7, 37), 3.6, 20)
        m.collision((x, 0, 55), (10, 50, 15))
    m.collision((0, -5, 23.5), (72, 59, 47))
    m.collision((0, 19, 78), (55, 23, 62))
    return m.finish(name, 5000)


if __name__ == "__main__":
    export_static(__file__, build)
