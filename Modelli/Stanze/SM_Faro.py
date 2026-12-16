"""Faretto cilindrico su giunto orientabile con lente opalina incassata."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    m.box("MI_Metallo", (0, 0, -2), (7, 12, 4), 1.5, .6)
    m.rod("MI_Ottone", (0, 0, -9), (0, 0, -3), 1.5)
    m.tube("MI_Metallo", [(0,0,z,r) for z,r in [(-24,6.1),(-23.5,6.5),(-11,6.5),(-10,6),(-9,4)]], 32)
    for j in range(4):
        m.collar("MI_Alluminio", (0, 0, -11.9-j*.86), (0,0,1), 6.6, 6.3, .25, 32)
    m.collar("MI_Metallo", (0,0,-25), (0,0,1), 6.45, 5.2, 3, 36)
    m.collar("MI_Ottone", (0,0,-26.4), (0,0,1), 6.49, 5.2, .5, 36)
    m.rod("MI_Opale", (0,0,-25.5), (0,0,-23), 5.3, 36)
    return m.finish(name, 90000)


if __name__ == "__main__":
    export_static(__file__, build)
