"""Plafoniera quadrata. La piastra al soffitto è a quota zero, il vetro a −13 cm."""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


METAL, BRASS, GLASS = "MI_Metallo", "MI_Ottone", "MI_Opale"


def rim(width, radius, z):
    return [(x*(width/2-radius) + radius*cos(a), y*(width/2-radius) + radius*sin(a), z)
            for i, (x, y) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)))
            for a in ((i+j/4)*pi/2 for j in range(5))]


def build(name):
    m = Model()
    m.box(METAL, (0, 0, -.75), (70, 70, 1.5), 3)
    # Telaio piegato con doppio bordo. Una traccia d'ottone segue il giro
    # della lente e rimane visibile anche sotto il diffusore acceso.
    shell = [(69, 2.2, -11.6), (78.6, 3.8, -11.6), (79.6, 4.2, -11.4),
             (80, 4.4, -10.96), (80, 4.4, -10.56), (79, 3.9, -10.25),
             (79, 3.9, -10), (79.8, 4.3, -9.75), (79.8, 4.3, -2.42),
             (79, 3.9, -2.1), (79, 3.9, -1.84), (80, 4.4, -1.6),
             (80, 4.4, -1.32), (79.4, 4.1, -1.08), (69, 2.2, -1.08)]
    m.loft(METAL, [rim(*p) for p in shell], closed=True)
    m.loft(BRASS, [rim(*p) for p in ((69, 2.2, -11.8), (70.8, 3.1, -11.8),
                                    (71, 3.2, -11.57), (69, 2.2, -11.57))], closed=True)
    m.loft(GLASS, [rim(*p) for p in ((64.8, 1.25, -13), (67.8, 1.86, -12.8),
                                    (68.86, 2.15, -12.35), (69.03, 2.21, -11.5))])
    # Tre luci con cornice ribattuta per lato. Le viti trattengono il coperchio.
    for side in (-1, 1):
        for u in (-24, 0, 24):
            for slot, distance, w, h, depth in ((BRASS, 39.89, 17.4, 4.45, .14),
                                               (GLASS, 39.94, 16.4, 3.45, .12)):
                m.box(slot, (u, side*distance, -6.14), (w, h, depth), h*.46, steps=3, rotation=(90, 0, 0))
                m.box(slot, (side*distance, u, -6.14), (w, h, depth), h*.46, steps=3, rotation=(90, 0, 90))
        for x in (-36.8, 36.8):
            m.rod(BRASS, (x, side*36.8, -11.6), (x, side*36.8, -11.88), .56, 12)
            m.box(METAL, (x, side*36.8, -11.88), (.72, .11, .04), rotation=(0, 0, side*23))
    return m.finish(name, 5000)


if __name__ == "__main__":
    export_static(__file__, build)
