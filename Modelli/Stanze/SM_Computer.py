"""Terminale da studio con tastiera, mouse e superficie video da 60 × 33,75 cm."""

import sys
from math import cos, radians, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def keyboard(m, dark, steel, brass):
    # Scocca a cuneo, fianchi in alluminio. Il bordo basso guarda il doppiatore.
    tilt = 4
    c, s = cos(radians(tilt)), sin(radians(tilt))

    def local(x, y, z):
        return (x-4, y*c-z*s-19, 1.03+y*s+z*c)

    m.box(dark, local(0, 0, 0), (36.8, 13.4, 1.12), 1.2, .28, 3, (tilt, 0, 0))
    for side in (-1, 1):
        m.box(steel, local(side*18.1, 0, 0), (.65, 12.2, 1.15), .29, .1, 1, (tilt, 0, 0))
        m.box(dark, (side*11-4, -14, .45), (4.4, 1.3, .9), .45)
    # I tasti si allargano alla base e hanno una vera fuga tra le file.
    rows = (
        [1.4, 1.25, 1.25, 6, 1.25, 1.25, 1.1, 1, 1, 1],
        [2.4] + [1]*10 + [2.1, 1, 1.5],
        [1.8] + [1]*11 + [2.2, 1, 1],
        [1.5] + [1]*12 + [1.5, 1, 1],
        [1]*13 + [2, 1, 1],
    )
    for row, widths in enumerate(rows):
        x = -sum(widths)*.98
        y = (row-2)*1.98-.7
        for key, width in enumerate(widths):
            w = width*.98
            slot = brass if row == 2 and width == 2.2 else dark
            if row == 0 and key >= 7:
                slot = steel
            m.loft(slot, [[local(x+w+i*(w-d), y+j*(.99-d), h)
                           for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
                          for d, h in ((.07, .51), (.21, 1.16), (.31, 1.23))], False)
            x += 2*w
    for i in range(12):
        m.box(brass if i == 0 else dark, local((i-5.5)*2.12-4, 5.1, .77),
              (1.84, 1.26, .6), rotation=(tilt, 0, 0))
    for i in range(3):
        m.box(steel, local(11+i*1.6, 5.15, .58), (1, .24, .12), rotation=(tilt, 0, 0))


def mouse(m, dark, steel, brass):
    # La gobba è arretrata verso il palmo e scende sotto l'indice.
    profiles = ((0, 2.55, 4.93, 0), (.32, 3.17, 5.41, 0), (.54, 3.22, 5.48, 0),
                (1.1, 3.19, 5.44, 0), (2.12, 3.1, 4.75, -.25),
                (3.17, 2.66, 3.32, -.88), (3.81, 1.71, 2.12, -1.31),
                (4.07, .83, 1, -1.47))
    m.loft(dark, [[(23+w*cos(i*tau/16), -19+dy+l*sin(i*tau/16), h)
                   for i in range(16)] for h, w, l, dy in profiles])
    m.rod(brass, (22.68, -16.9, 2.68), (23.32, -16.9, 2.68), .74, 12)
    m.tube(steel, [(23, -13.6, .9, .07), (23, -14.5, 2.3, .07),
                   (23, -15.7, 2.87, .07), (23, -16.42, 3.07, .07)], 5)


def build(name):
    m = Model()
    dark, steel, brass = "MI_Metallo", "MI_Alluminio", "MI_Ottone"
    front = (90, 0, 0)
    m.box(dark, (0, 0, .76), (32, 21, 1.52), 4, .45, 3)
    m.box(dark, (0, 4.75, 14), (9, 3.3, 26), 1.6, .44, 2)
    m.box(dark, (0, -1, 30), (63, 39, 3.9), 2.6, .8, 3, front)
    m.box(dark, (0, -2.97, 31), (60.86, 34.58, .34), .86, .14, 3, front)
    m.box("MI_Schermo", (0, -3.1, 31), (60, 33.75, .25), .53, rotation=front)
    m.rod(brass, (26, -2.9, 12.35), (26, -3.35, 12.35), 1.04, 20)
    m.rod(dark, (26, -3.32, 12.35), (26, -3.47, 12.35), .77, 20)
    m.box(steel, (26, -3.48, 12.63), (.14, .64, .06), rotation=front)
    # Piedistallo, snodo inclinabile e feritoie di raffreddamento.
    m.box(steel, (0, 0, 1.48), (30.4, 19.4, .44), 3.55, .18, 3)
    m.box(dark, (0, 4.75, 2.2), (11, 5, 1.3), 2, .4)
    m.box(dark, (0, 2.47, 29), (43, 26, 4.2), 3, 1.2, 3, front)
    m.rod(dark, (-5.35, 5, 26), (5.35, 5, 26), 2.36, 16)
    for side in (-1, 1):
        m.rod(steel, (5.3*side, 5, 26), (5.62*side, 5, 26), 1.63, 16)
        m.box(steel, (side*14, 4.59, 35.5), (10.6, 4, .28), .89, rotation=front)
        for i in range(4):
            m.box(dark, (side*14, 4.72, 34.24+.84*i), (9.74, .56, .17), .26, steps=1, rotation=front)
    for i in range(9):
        m.box(steel, (-25+1.06*i, -2.96, 12.32), (.49, 1.17, .08), .19, steps=1, rotation=front)
    keyboard(m, dark, steel, brass)
    mouse(m, dark, steel, brass)
    return m.finish(name, 5000)


if __name__ == "__main__":
    export_static(__file__, build)
