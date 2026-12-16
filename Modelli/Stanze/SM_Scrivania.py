"""Banco da 150 cm in legno, spalle rientrate, passacavi e luce indiretta sotto il piano."""

import sys
from math import cos, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def inlay(m, slot, x, y, width, depth, radius, stroke):
    # Un filetto incassato a filo, con la stessa curvatura del bordo del piano.
    rings = []
    for inset, z in ((0, 74.93), (0, 75.03), (stroke, 75.03), (stroke, 74.93)):
        ring = []
        for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for step in range(5):
                angle = tau*(i+step/4)/4
                ring.append((x+sx*(width/2-radius)+(radius-inset)*cos(angle),
                             y+sy*(depth/2-radius)+(radius-inset)*sin(angle), z))
        rings.append(ring)
    m.loft(slot, rings, False, closed=True)


def build(name):
    m = Model()
    wood, dark, brass = "MI_Legno", "MI_Metallo", "MI_Ottone"
    # La costa continua da 4 cm lascia il fianco sinistro libero per il morsetto.
    m.box(wood, (0, 0, 73), (150, 74, 4), 3.25, .92, 5)
    inlay(m, brass, 0, 0, 146, 70, 2.8, .23)
    # Sottile costa scura a sbalzo e grembiule rastremato con presa per il cassetto.
    m.box(dark, (0, 0, 71.9), (150.06, 74.06, .42), 3.27, steps=5)
    m.box(wood, (-41.5, -12, 65.6), (39, 43, 9.84), 1.25, .55)
    m.box(dark, (-41.5, -33.58, 65.6), (38.72, 9.44, .68), 1.2, rotation=(90, 0, 0))
    m.box(wood, (-41.5, -34, 65.6), (38, 8.82, .76), .96, rotation=(90, 0, 0))
    m.box(brass, (-41.5, -34.83, 66.8), (14, 1.46, 1.16), .64)
    m.box(dark, (0, 0, 70.7), (134, 65, .68), 2.26, .21, 3)
    # Canalina a labbro aperto verso l'alto, coperta verso la seduta.
    m.box(dark, (0, 29.5, 62.4), (123, 8, 1.15), 1.4)
    m.box(dark, (0, 32.92, 65.2), (123, 1.16, 5.7), .51)
    m.box("MI_LED", (0, 33.53, 65.6), (114, 1.64, .31), .73, rotation=(90, 0, 0))
    m.box(wood, (0, 25.6, 58.2), (123, 2.4, 25.12), 1.04, .43)
    m.box(dark, (0, 25.6, 46.25), (123, 2.58, .48), .91)
    for side in (-1, 1):
        x = side*64
        # Piedini sotto le spalle, montanti con un sottile filetto in ottone.
        m.box(dark, (x, 0, 2.43), (6.2, 64, 3.34), 1.85, .62)
        m.box(wood, (x, 0, 37.4), (4.72, 56, 67), 1.2, .5)
        for y in (-29, 29):
            m.box(dark, (x, y, .49), (5.52, 5.7, .98), 2)
            m.box(dark, (x, y, 37.1), (6, 6, 66.9), 1.54, .63)
            m.box(brass, (x, y, 5.35), (6.16, 6.16, .86), 1.55, .19)
            m.box(dark, (x, y, 68.7), (6.35, 6.35, 3.62), 1.61, .35)
            for h in (9.5, 68.8):
                m.rod(brass, (x+2.9*side, y, h), (x+3.26*side, y, h), .62, 10)
        # Tappo a fessura sul passacavi.
        gx = .68*x
        m.collar(dark, (gx, 28, 75.15), (0, 0, 1), 4.2, 3.45, .55, 20)
        m.collar(brass, (gx, 28, 75.23), (0, 0, 1), 4.31, 4.09, .23, 16)
        m.rod(dark, (gx, 28, 75), (gx, 28, 75.16), 3.5, 24)
        m.box(brass, (gx, 28, 75.18), (4.6, .76, .13), .34)
        m.collision((x, 0, 35.5), (6, 64, 71))
    m.collision((0, 0, 73), (150, 74, 4))
    return m.finish(name, 5000)


if __name__ == "__main__":
    export_static(__file__, build)
