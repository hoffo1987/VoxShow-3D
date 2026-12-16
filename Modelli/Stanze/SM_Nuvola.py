"""Isola sospesa, assorbitore imbottito, quattro tiranti e cornice per il rimbalzo della luce."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    m.box("MI_Metallo", (0, 0, -14), (218, 117, 5), 14, 1, 7)
    m.box("MI_LED", (0, 0, -12), (216, 115, 2.8), 13, .6, 7)
    m.box("MI_Legno", (0, 0, -18), (222, 121, 8), 15, 1.3, 7)
    m.box("MI_Tela", (0, 0, -21), (216, 115, 4), 12, 1.5, 7)
    m.box("MI_Petrolio", (0, 0, -23), (213, 112, 7), 11, 2.7, 7)
    for s in (-1,1):
        for t in (-1,1):
            m.rod("MI_Metallo", (87*s, 42*t, -12), (87*s, 42*t, 0), .4)
            m.rod("MI_Metallo", (87*s, 42*t, -3), (87*s, 42*t, 0), 2)
    for i in range(-4, 5):
        m.box("MI_Legno", (22*i, 0, -26.6), (2.65, 103, 1.77), 1.12, .42, 4)
    return m.finish(name, 90000)


if __name__ == "__main__":
    export_static(__file__, build)
