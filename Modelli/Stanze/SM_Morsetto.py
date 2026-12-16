"""Morsetto sul piatto, montante fisso e primo perno della postazione."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from braccio import BASE, BLACK, BRASS, STEEL, box, cylinder, finish, guide, pivot, pivot_hull
from comune import Model, export_static


def build(name):
    m = Model()
    # La ganascia lascia 42 mm liberi. Il piattello tocca il piano a quota
    # 3,2 cm, il pattino di gomma sotto la ganascia superiore a quota 7,28.
    jaws = [((30, 0, 1.5), (10, 7, 3)),
            ((30, 0, 8.555), (10, 7, 2.49)),
            ((26, 0, 5), (2, 7, 6))]
    for (center, size), radius, roll in zip(jaws, (.87, .87, .48), (.35, .35, .23)):
        m.box(BLACK, center, size, radius, roll, 5)
    m.box("MI_Tela", (31.08, 0, 7.31), (6.98, 6.43, .06), .52, .023, 5)
    m.rod(STEEL, (32, 0, .4), (32, 0, 3.2), 1.33, 28)
    m.rod(BRASS, (24.63, 0, 4.94), (25.1, 0, 4.94), 1.14, 28)
    m.rod(BLACK, (24.23, 0, 4.94), (24.65, 0, 4.94), .72, 6)
    for x in (26.45, 33.55):
        for y in (-2.03, 2.03):
            m.rod(STEEL, (x, y, 9.77), (x, y, 9.93), .59, 16)
            m.rod(BLACK, (x, y, 9.91), (x, y, 9.98), .31, 6)

    m.tube(BLACK, [(30, 0, h, r) for h, r in (
        (9.5, 2.57), (13, 2.57), (13.8, 1.52), (41.67, 1.52),
        (42.68, 1.05), (44.24, 1.05))], 40)
    m.rod(BRASS, (30, 0, 11.6), (30, 0, 12.35), 2.64, 40)
    for h in (14.3, 14.8, 15.3, 41.5):
        m.rod(STEEL, (30, 0, h), (30, 0, h+.16), 1.59, 32)
    # Il cavo sale oltre i due passanti e compie un'ansa dietro al perno.
    for h in (18, 38.5):
        m.collar(BLACK, (30, 0, h), (0, 0, 1), 1.58, 1.46, 1.54, 32)
        guide(m, (30, 2, h), (0, 0, 1))
    pivot(m, BASE)

    hulls = [box(center, size) for center, size in jaws]
    hulls.extend((cylinder((30, 0, 9.8), (30, 0, 13.46), 2.57),
                  cylinder((30, 0, 13.46), (30, 0, 43.94), 1.56),
                  pivot_hull(BASE)))
    return finish(m, name, hulls)


if __name__ == "__main__":
    export_static(__file__, build)
