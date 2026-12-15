"""Plafoniera sospesa, con vetro opalino inferiore e luce di rimbalzo indipendente."""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def perimeter(z, w, d, r):
    # I raccordi del diffusore seguono il corpo lungo tutto il perimetro.
    return [(x*(w/2-r)+r*cos(a), y*(d/2-r)+r*sin(a), z)
            for i, (x, y) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)))
            for a in ((i+j/4)*pi/2 for j in range(5))]


def build(name):
    m = Model()
    # Campana rastremata con due nervature separate da una fuga.
    m.loft("MI_Metallo", [perimeter(*p) for p in (
        (.75, 62.4, 40.4, 5), (1.01, 64.5, 42.5, 5.65), (1.72, 67, 45, 6.5),
        (2.54, 68, 46, 7), (2.91, 68, 46, 7), (3.15, 67.23, 45.23, 6.78),
        (3.46, 68, 46, 7), (8.53, 68, 46, 7), (9.13, 67.15, 45.15, 6.47),
        (9.44, 65.76, 43.76, 5.93))])
    # La lente scende dal labbro con una spalla curva e un cuore piatto.
    m.loft("MI_Opale", [perimeter(*p) for p in (
        (0, 53.8, 31.8, 3.28), (.09, 57, 35, 4.1),
        (.43, 58.79, 36.79, 4.72), (.89, 59.4, 37.4, 5))])
    m.box("MI_LED", (0, 0, 9.84), (62, 40, 1.07), 5)
    m.box("MI_Metallo", (0, 0, 11.24), (46, 25, 2.02), 4)
    for side in (-1, 1):
        for x in (-16, 0, 16):
            m.box("MI_LED", (x, side*23, 5.98), (12, 2.64, .24), 1.25, rotation=(90, 0, 0))
        for x in (-26, 26):
            m.rod("MI_Metallo", (x, side*19.56, .83), (x, side*19.56, .54), .35, 6)
    return m.finish(name, 1000)


if __name__ == "__main__":
    export_static(__file__, build)
