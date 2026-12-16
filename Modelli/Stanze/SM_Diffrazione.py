"""Diffusore a pozzetti di profondità variabile. Telaio in massello da 112 × 112 cm."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    m.box("MI_Noce", (0, 0, 56), (112, 3, 112), 1.2, .4)
    for s in (-1, 1):
        m.box("MI_Legno", (s*54.8, -8, 56), (2.4, 19, 112), .32, .16)
        m.box("MI_Legno", (0, -8, 56+s*54.8), (107.2, 19, 2.4), .32, .16)
    for j in range(15):
        for i in range(15):
            d = 3 + ((i*i+j*j+2*i+6*j) % 17)*.9
            m.box("MI_Legno" if (3*i+5*j)%7 else "MI_Noce",
                  ((i-7)*7.1, -1.35-d*.5, 56+(j-7)*7.1), (6.98, d, 6.98), .26, .21, 1)
    m.collision((0, -8.5, 56), (112, 20, 112))
    return m.finish(name, 90000)


if __name__ == "__main__":
    export_static(__file__, build)
