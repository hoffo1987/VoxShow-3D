"""Fascia d'ottone a U. Origine al centro del raccordo, rami rettilinei verso −X."""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def strip(m, path):
    # Sezione da 22 mm. La faccia superiore sporge di 1,4 mm dalla graniglia.
    section = [(-1.1, 0), (1.1, 0), (1.1, .07), (1.04, .14), (-1.04, .14), (-1.1, .07)]
    rings = [[(x+dx*w, y+dy*w, h) for w, h in section] for x, y, dx, dy in path]
    m.loft("MI_Ottone", rings, False)


def build(name):
    m = Model()
    # Due giunti da 1,6 mm al raccordo e dopo ogni due metri di barra.
    for sign in (-1, 1):
        for a, b in ((-590, -400.08), (-399.92, -200.08), (-199.92, -.16)):
            strip(m, [(x, sign*30, 0, 1) for x in (a, b)])
    strip(m, [(30*cos(a), 30*sin(a), -cos(a), -sin(a))
              for a in ((i/64-.5)*pi for i in range(65))])
    return m.finish(name, 1000)


if __name__ == "__main__":
    export_static(__file__, build)
