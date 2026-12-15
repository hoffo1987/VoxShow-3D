"""Macchina da proiezione con perno a destra, a 137 cm dal pavimento."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    dark, teal, gold = "MI_Metallo", "MI_Petrolio", "MI_Ottone"
    m.box(dark, (0, 0, 4), (55, 67, 8), 9, 3, 5)
    m.box(teal, (0, 0, 49), (37, 46, 85), 6, 2, 4)
    m.box(dark, (0, -23, 49), (28, 63, 2), 3, .7, 3, (90, 0, 0))
    m.box(dark, (0, 0, 92), (51, 65, 8), 5, 2)
    m.rod(dark, (0, 0, 95), (0, 0, 105), 15, 24)
    m.box(teal, (0, 0, 122), (44, 60, 43), 7, 4, 5)
    m.box(dark, (0, 0, 143.5), (39, 55, 3), 5, 1)
    m.box("MI_Legno", (0, 0, 145.4), (36, 52, 1.8), 4, .65)
    for z in (113, 118, 123):
        for side in (-1, 1):
            m.box(dark, (22*side, 8, z), (22, 2.4, .4), 1.1, steps=4, rotation=(90, 0, 90))
    for y, length, radius, slot in ((-31, 5, 15, dark), (-37, 9, 11, dark),
                                    (-42, 3, 12, gold), (-46, 5, 10.5, dark)):
        m.rod(slot, (0, y-length/2, 123), (0, y+length/2, 123), radius, 32)
    m.collar(gold, (0, -48.5, 123), (0, 1, 0), 10.9, 9, 1.9, 32)
    m.tube("MI_Schermo", [(0, -48, 123, 9.5), (0, -49.3, 123, 7.3),
                          (0, -50, 123, 3)], 32)
    m.rod(dark, (20, 0, 137), (24, 0, 137), 6, 24)
    m.rod(gold, (24, 0, 137), (32.5, 0, 137), 1.5, 20)
    for x in (-12, 0, 12):
        m.rod(dark, (x, 30, 121), (x, 33, 121), 4, 20)
        m.rod(gold, (x, 33, 121), (x, 34, 121), 3, 16)
    m.collision((0, 0, 49), (50, 64, 98))
    m.collision((0, 0, 122), (44, 60, 48))
    m.collision((0, -40, 123), (22, 20, 22))
    return m.finish(name, 5000)


if __name__ == "__main__":
    export_static(__file__, build)
