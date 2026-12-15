"""Bobina smontabile con tre finestre, passaggio libero centrale di 34 mm."""

import sys
from pathlib import Path
from math import cos, degrees, sin, tau

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    silver = "MI_Alluminio"
    for y in (-2.55, 2.55):
        m.collar(silver, (0, y, 18), (0, 1, 0), 18, 15.7, .8, 24)
        for i in range(3):
            a = i*tau/3
            m.box(silver, (10*cos(a), y, 18+10*sin(a)), (13, 4, .73),
                  1.85, steps=2, rotation=(90, -degrees(a), 0))
    m.collar(silver, (0, 0, 18), (0, 1, 0), 5, 1.7, 6, 16)
    m.collar("MI_Metallo", (0, 0, 18), (0, 1, 0), 16.8, 5, 4.4, 20)
    m.box("MI_Ottone", (-17.1, 0, 18), (1.15, 4, 5))
    return m.finish(name, 1000)


if __name__ == "__main__":
    export_static(__file__, build)
