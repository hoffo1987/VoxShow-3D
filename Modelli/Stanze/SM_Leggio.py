"""Leggio per due pagine A4. Piano inclinato di 42° con luce di lettura."""

import sys
from pathlib import Path
from math import cos, radians, sin

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    m.rod("MI_Metallo", (0, 0, 0), (0, 0, 3.2), 21, 32)
    m.tube("MI_Metallo", [(0, 0, 3, 19), (0, 0, 4, 17), (0, 0, 6, 5), (0, 0, 9, 3)], 24)
    m.rod("MI_Metallo", (0, 0, 8), (0, 0, 84), 2.7)
    m.rod("MI_Alluminio", (0, 0, 83), (0, 0, 113), 1.85)
    m.rod("MI_Ottone", (0, 0, 80), (0, 0, 85), 3.1)
    m.rod("MI_Metallo", (-14, 0, 113), (14, 0, 113), 3.5, 16)
    for side in (-1, 1):
        m.rod("MI_Ottone", (14*side, 0, 113), (16*side, 0, 113), 3.1, 16)

    def board(slot, x, y, z, size, radius, roll):
        c, s = cos(radians(42)), sin(radians(42))
        m.box(slot, (x, y*c-z*s, 113+y*s+z*c), size, radius, roll, 3, (42, 0, 0))

    board("MI_Legno", 0, 0, 4.3, (61, 43, 2.2), 3, .7)
    board("MI_Legno", 0, -19.5, 7.1, (58, 2.5, 4), 1, .6)
    for x in (-11, 11):
        board("MI_Avorio", x, -3.2, 5.51, (21, 29.7, .24), .18, 0)
    for x in (-12, 12):
        board("MI_Metallo", x, 19, 8, (1.2, 1.8, 6), .4, 0)
    board("MI_Metallo", 0, 18, 11, (29, 4, 2.6), 1.5, .6)
    board("MI_Opale", 0, 17.5, 9.7, (26, 2, .4), .7, 0)
    m.collision((0, 0, 55), (11, 11, 110))
    m.collision((0, -3, 116), (60, 31, 24))
    return m.finish(name, 5000)


if __name__ == "__main__":
    export_static(__file__, build)
