"""Tubo graduato, perno fisso e battute della cerniera del leggio."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static
from leggio import AXLE_HEIGHT, cylinder, finish


def build(name):
    m = Model()
    dark, steel, brass = "MI_Metallo", "MI_Alluminio", "MI_Ottone"
    # Alla massima estensione (+12 cm) restano almeno 6 cm nel manicotto.
    m.rod(steel, (0, 0, 68), (0, 0, 111.54), 1.65, 36)
    for i in range(-12, 24):
        m.box(dark, (0, -1.65, i+86.6), (.76 if i%5 == 0 else .44, .12, .08))
    # Il cilindro ha un asse passante che lascia spazio alle due staffe del piano.
    m.rod(dark, (-14, 0, AXLE_HEIGHT), (14, 0, AXLE_HEIGHT), 1.88, 40)
    m.tube(dark, [(x, 0, AXLE_HEIGHT, r) for x, r in (
        (-6.94, 2.11), (-6.45, 2.59), (6.45, 2.59), (6.94, 2.11))], 40)
    for side in (-1, 1):
        m.collar(brass, (side*7.04, 0, AXLE_HEIGHT), (1, 0, 0), 2.56, 1.86, .22, 32)
        m.rod(dark, (side*12.05, 0, 113), (side*14, 0, 113), 2.62, 40)
        m.rod(brass, (side*14, 0, 113), (side*14.64, 0, 113), 3.1, 32)
        m.rod(dark, (side*14.62, 0, 113), (side*15.46, 0, 113), 2.13, 32)
        m.collar(steel, (side*15.71, 0, 113), (1, 0, 0), 1.18, .64, .62, 6)
    hulls = [cylinder((0, 0, 68), (0, 0, 111.), 1.65),
             cylinder((-15.73, 0, 113), (15.73, 0, 113), 2.58)]
    return finish(m, name, hulls, 5600)


if __name__ == "__main__":
    export_static(__file__, build)
