"""Schermo a parete con area utile 240 × 135 cm e due agganci."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    front = (90, 0, 0)
    m.box("MI_Metallo", (0, -.9, 70), (245, 140, 5), 2.2, .8, 3, front)
    m.box("MI_Schermo", (0, -3.47, 70), (240, 135, .2), rotation=front)
    for x in (-77, 77):
        m.box("MI_Metallo", (x, 2.6, 70), (7, 3, 84), 1)
        m.box("MI_Metallo", (x, 3.7, 70), (13, 1, 60), .4)
    m.box("MI_Ottone", (0, -3.5, 1.25), (9, .25, .6))
    return m.finish(name, 5000)


if __name__ == "__main__":
    export_static(__file__, build)
