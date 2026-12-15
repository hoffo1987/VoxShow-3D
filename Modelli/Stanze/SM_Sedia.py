"""Sedia da studio a cinque razze. Schienale avvolgente e altezza seduta 48 cm."""

import sys
from pathlib import Path
from math import cos, sin, tau

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    dark, teal = "MI_Metallo", "MI_Petrolio"
    for i in range(5):
        a = i*tau/5
        x, y = 30*cos(a), 30*sin(a)
        m.tube(dark, [(0, 0, 12, 3.25), (.55*x, .55*y, 11, 2.6), (x, y, 8, 2)], 8)
        m.rod(dark, (x, y, 3), (x, y, 9), 1.2, 8)
        for side in (-1, 1):
            ends = [(x-d*side*sin(a), y+d*side*cos(a), 3.35) for d in (.5, 3)]
            m.rod(dark, *ends, 3.35, 12)
            m.rod("MI_Alluminio", ends[1], (x-3.3*side*sin(a), y+3.3*side*cos(a), 3.35), 1.5, 10)
    m.rod(dark, (0, 0, 7), (0, 0, 26), 4, 16)
    m.rod("MI_Alluminio", (0, 0, 26), (0, 0, 38), 2.8, 16)
    m.box(dark, (0, 2, 38), (39, 38, 6), 8, 1.8, 3)
    m.box(teal, (0, 0, 44), (50, 49, 9), 10, 4, 5)
    m.box(dark, (0, 22, 53), (12, 5, 38), 2, 1.5, 3, (-11, 0, 0))
    start = len(m.vertices)
    m.box(teal, (0, 23, 72), (49, 36, 8), 10, 3.8, 6, (80, 0, 0))
    for v in m.vertices[start:]:
        v.y -= .009*v.x*v.x
    for side in (-1, 1):
        m.tube(dark, [(side*16, 5, 38, 2), (side*26, 5, 39, 1.9),
                      (side*28, 5, 44, 1.8), (side*28, 5, 64, 1.7)])
        m.box(dark, (side*28, 1, 64), (6.5, 29, 4), 3, 1.5, 3)
    m.collision((0, 0, 24), (50, 49, 48))
    m.collision((0, 21, 69), (48, 9, 42))
    return m.finish(name, 5000)


if __name__ == "__main__":
    export_static(__file__, build)
