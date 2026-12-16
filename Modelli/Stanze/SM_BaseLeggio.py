"""Piede zavorrato e manicotto di regolazione del leggio."""

import sys
from math import cos, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static
from leggio import cylinder, finish, rect


def build(name):
    m = Model()
    dark, steel, brass = "MI_Metallo", "MI_Alluminio", "MI_Ottone"
    # Zavorra a campana, fascetta di serraggio e pomello laterale del tubo telescopico.
    m.tube(dark, [(0, 0, h, r) for h, r in (
        (0, 20.25), (.55, 21), (1.42, 21), (2, 20.65), (2.68, 19.2), (3.89, 11),
        (4.72, 6), (5.62, 4.3), (6.6, 3.86), (9.4, 3.86), (10.15, 3.32))], 96)
    m.collar(brass, (0, 0, 1.28), (0, 0, 1), 21.04, 20.82, .22, 96)
    m.rod(brass, (0, 0, 9.42), (0, 0, 10.09), 3.71, 40)
    # Il cursore entra in una canna cava. Luce di 0,7 mm anche in corrispondenza delle tacche.
    m.collar(dark, (0, 0, 44.75), (0, 0, 1), 2.44, 1.84, 70.5, 40)
    m.collar(brass, (0, 0, 80.175), (0, 0, 1), 3.11, 1.79, .67, 40)
    m.loft(dark, [[(r*cos(radians(i*9)), r*sin(radians(i*9)), z) for i in range(40)]
                  for z, r in ((80.4, 3), (85.1, 3), (86., 2.54), (86.12, 2.43),
                               (86.12, 1.91), (86., 1.79), (80.4, 1.79))], closed=True)
    m.rod(steel, (2.75, 0, 83.3), (4.8, 0, 83.3), .68, 20)
    m.tube(dark, [(4.5, 0, 83.3, 1.56), (4.91, 0, 83.3, 1.98),
                  (6.22, 0, 83.3, 1.98), (6.58, 0, 83.3, 1.65)], 40)
    m.rod(brass, (6.55, 0, 83.3), (6.63, 0, 83.3), 1.22, 32)
    for i in range(24):
        a = radians(i*15)
        y, z = 1.94*cos(a), 83.3+1.94*sin(a)
        m.rod(dark, (4.94, y, z), (6.17, y, z), .13, 8)
    hulls = [cylinder((0, 0, 0), (0, 0, 2.63), 20.8),
             cylinder((0, 0, 2.63), (0, 0, 10.1), 4.31),
             cylinder((0, 0, 10.1), (0, 0, 86.12), 2.52),
             rect((4.7, 0, 83.3), (3.81, 3.87, 3.87), tilted=False)]
    return finish(m, name, hulls, 9000)


if __name__ == "__main__":
    export_static(__file__, build)
