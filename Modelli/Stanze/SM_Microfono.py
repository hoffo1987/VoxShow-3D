"""Microfono a condensatore su braccio doppio, con sospensione elastica e filtro antipop."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    dark, gold, steel = "MI_Metallo", "MI_Ottone", "MI_Alluminio"
    # Morsetto da 42 mm sul piano da 40. Il piattello arriva alla faccia inferiore.
    m.box(dark, (30, 0, 1.5), (10, 7, 3))
    m.box(dark, (30, 0, 8.5), (10, 7, 2.6))
    m.box(dark, (26, 0, 5), (2, 7, 6))
    m.rod(steel, (32, 0, .4), (32, 0, 3.2), 1.33, 6)
    m.tube(dark, [(30, 0, 9.5, 2.57), (30, 0, 13, 2.57),
                  (30, 0, 13.8, 1.52), (30, 0, 46, 1.52)], 8)
    for x, z in ((30, 46), (14, 85), (-25, 72)):
        m.rod(dark, (x, -2.2, z), (x, 2.2, z), 2.64, 7)
        m.rod(gold, (x, -2.6, z), (x, -2.18, z), 1.1, 5)
    for y in (-1.35, 1.35):
        m.rod(dark, (30, y, 46), (14, y, 85), 1, 5)
        m.rod(dark, (14, y, 85), (-25, y, 72), 1, 5)
    # Il cavo passa dietro i bracci e scende sotto la capsula con un'ansa libera.
    m.tube(dark, [(29.6, 1, 45, .35), (18.6, 1, 66, .35), (12, 1, 78, .35),
                  (8, 1, 80, .35), (-23, 1, 71, .35), (-25, 1, 68, .35),
                  (-28, 1, 67, .35), (-30, .5, 68, .35), (-30, 0, 74, .35)], 4)
    m.rod(dark, (-25, 0, 72), (-25, 0, 79), 1, 5)
    m.collar(dark, (-30, 0, 79), (0, 0, 1), 5.5, 4.9, 1.2, 10)
    # Quattro coppie di tiranti stringono il corpo sopra e sotto l'anello.
    for i in (-1, 1):
        for j in (-1, 1):
            for z in (74.7, 82.4):
                m.rod(steel, (-30+i*3.6, j*3.6, 79), (-30+i*1.52, j*1.52, z), .21, 4)
    m.rod(dark, (-30, 0, 73), (-30, 0, 84), 2.4, 10)
    m.rod(gold, (-30, 0, 82), (-30, 0, 83.3), 2.6, 10)
    m.tube(steel, [(-30, 0, 83.9, 2.8), (-30, 0, 91.8, 2.8),
                   (-30, 0, 93.5, 2.3), (-30, 0, 94.2, 1.45)], 12)
    for x in (-32.73, -27.27):
        m.box(dark, (x, 0, 87.6), (.32, .7, 8.86))
    m.rod(dark, (-30, 0, 91.8), (-30, 0, 92.4), 2.94, 10)
    m.tube(dark, [(-25, 0, 72, .4), (-25, -5, 72, .4),
                  (-29, -9, 75, .4), (-30, -10, 80, .4)], 6)
    m.collar(dark, (-30, -10, 86), (0, 1, 0), 6.8, 6.15, 1, 14)
    m.rod(dark, (-30, -10.13, 86), (-30, -9.87, 86), 6.32, 14)
    for v in m.vertices:
        v.x += .9
        v.y += 2.5
    return m.finish(name, 1000)


if __name__ == "__main__":
    export_static(__file__, build)
