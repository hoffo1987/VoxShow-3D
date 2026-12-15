"""Morsetto sul bordo sinistro della scrivania. Il filtro rimane dal lato del doppiatore."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    # Piede avvitato, apertura 4,2 cm. Due coppie di bracci paralleli.
    dark, gold, steel = "MI_Metallo", "MI_Ottone", "MI_Alluminio"
    m.box(dark, (30, 0, 1.5), (10, 7, 3))
    m.box(dark, (30, 0, 8.5), (10, 7, 2.6))
    m.box(dark, (26, 0, 5), (2, 7, 6))
    m.rod(steel, (32, 0, .4), (32, 0, 3.25), 1.3, 8)
    m.rod(dark, (30, 0, 9), (30, 0, 46), 1.6, 10)
    for x, z in ((30, 46), (14, 85), (-25, 72)):
        m.rod(dark, (x, -2.2, z), (x, 2.2, z), 2.6, 8)
        m.rod(gold, (x, -2.6, z), (x, -2.2, z), 1.15, 6)
    for y in (-1.35, 1.35):
        m.rod(dark, (30, y, 46), (14, y, 85), 1, 5)
        m.rod(dark, (14, y, 85), (-25, y, 72), 1, 5)
    m.rod(dark, (-25, 0, 72), (-25, 0, 79), 1, 8)
    m.collar(dark, (-30, 0, 79), (0, 0, 1), 5.5, 4.9, 1.2, 12)
    for i in (-1, 1):
        for j in (-1, 1):
            m.rod(steel, (-30+i*3.6, j*3.6, 79), (-30+i*1.6, j*1.6, 75.5), .21, 5)
    m.rod(dark, (-30, 0, 73), (-30, 0, 84), 2.4)
    m.rod(gold, (-30, 0, 82), (-30, 0, 83.3), 2.6)
    m.tube(steel, [(-30, 0, 84, 2.8), (-30, 0, 92, 2.8),
                   (-30, 0, 93.5, 2.3), (-30, 0, 94.2, 1.45)], 12)
    # Le due coste laterali tengono la calotta sopra la griglia satinata.
    for x in (-32.8, -27.2):
        m.box(dark, (x, 0, 88), (.27, .7, 8.5))
    m.rod(dark, (-30, 0, 91.8), (-30, 0, 92.4), 2.94)
    m.tube(dark, [(-25, 0, 72, .4), (-25, -5, 72, .4),
                  (-29, -9, 75, .4), (-30, -10, 80, .4)], 6)
    m.collar(dark, (-30, -10, 86), (0, 1, 0), 6.8, 6.15, 1, 14)
    m.rod(dark, (-30, -10.13, 86), (-30, -9.87, 86), 6.2, 16)
    # Ricentra l'ingombro sul pavimento locale.
    for v in m.vertices:
        v.x += .9
        v.y += 2.5
    return m.finish(name, 1000)


if __name__ == "__main__":
    export_static(__file__, build)
