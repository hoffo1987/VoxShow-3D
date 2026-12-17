"""Battente del portone largo 102 cm. Origine a piombo del cardine, anta verso +X."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from SM_Portone import BRASS, BRONZE, FRONT, INK, WOOD, Model, export_static, finish, glazing, sparkle, tambour


def screw(m, x, y, z, angle):
    m.rod(BRASS, (x, y+.05, z), (x, y-.18, z), .67, 10)
    m.box(INK, (x, y-.19, z), (.81, .153, .044), rotation=(90, angle, 0))


def pull(m):
    """Maniglione tornito, anima passante e impugnatura affusolata in noce."""
    x = 92.
    # Placca a capsula. Gli attacchi della barra sporgono da due rosette a gradini.
    m.box(BRASS, (x, -3.32, 111), (12, 118, 1.22), 5.94, .31, 5, FRONT)
    m.box(INK, (x, -3.97, 111), (9.9, 115.9, .16), 4.9, steps=5, rotation=FRONT)
    for s in (-1, 1):
        z = 111.+s*43.
        screw(m, x, -4.05, 111.+s*54., 26*s)
        m.tube(BRASS, [(x, y, z, r) for y, r in (
            (-4., 4.17), (-4.65, 4.17), (-4.95, 3.94), (-5.06, 3.21),
            (-5.47, 3.21), (-5.81, 2.92), (-6.14, 1.56), (-12.35, 1.56))], 16)
        # Terminale tornito e due anelli bruniti sul collo del raccordo.
        m.tube(BRASS, [(x, -12.35, 111+s*d, r) for d, r in (
            (35., 1.91), (35.2, 2.2), (36.2, 2.2), (36.46, 1.96),
            (41., 1.96), (41.45, 2.38), (44.7, 2.38), (45.7, 2.04),
            (46.36, 1.19), (46.57, .33))], 16)
        for d in (37.42, 38.61):
            m.rod(BRONZE, (x, -12.35, 111+s*(d-.18)), (x, -12.35, 111+s*(d+.18)), 2.02, 14)
    m.tube(WOOD, [(x, -12.35, 111+d, r) for d, r in (
        (-35.32, 1.86), (-34.8, 2.02), (-33, 2.16), (-29, 2.18),
        (-17, 1.93), (0, 1.82), (17, 1.93), (29, 2.18),
        (33, 2.16), (34.8, 2.02), (35.32, 1.86))], 16)


def build(name):
    m = Model()
    # Giochi da terra e in testa di 6,5 mm e 4,5 mm. Spessore 56 mm.
    m.box(WOOD, (51, 0, 110.9), (102, 5.6, 220.5), .49, .19, 3)
    m.collision((51, 0, 110.9), (102, 5.6, 220.5))
    glazing(m, 46, 50, 211.5, 73, 33, 7, 22, 2.8)
    for z, h in ((108., .63), (111., 1.75), (114., .63)):
        m.box(BRASS, (46, -4.46, z), (73, .72, h))
    # Due filetti ricorrono su entrambi i montanti. Ai lati dell'arco
    # i bagliori riprendono la stella incastonata nelle luci fisse.
    for x in (4.38, 99.87):
        m.box(BRASS, (x, -2.91, 116), (1.1, .52, 200), .19, steps=1)
    for x in (14.5, 77.5):
        sparkle(m, x, 205, 2.76, 3.67, 5.75)

    # La fascia inferiore in ottone è avvitata al massello sotto il canneté.
    tambour(m, 51, 18.5, 46, 91., 23, 2.8)
    m.box(BRASS, (51, -3.14, 7.5), (100.5, 13., .86), 1.31, .23, 3, FRONT)
    m.box(BRONZE, (51, -3.09, 15.12), (100.5, .76, 1.02))
    for x in (4., 51., 98.):
        for z in (3.41, 11.59):
            screw(m, x, -3.57, z, x-z)

    # Tre cardini a filo del bordo esterno del battente.
    for z in (31., 111., 193.):
        m.box(BRONZE, (3.85, -3.03, z), (6.76, .64, 15.8), .24, steps=1)
        m.rod(BRASS, (1.5, -4.18, z-8), (1.5, -4.18, z+8), 1.47, 14)
        for s in (-1, 1):
            m.rod(BRONZE, (1.5, -4.18, z+s*2.7), (1.5, -4.18, z+s*3.), 1.49, 12)
    pull(m)
    # Anche sul lato dell'atrio si vedono il pannello e l'impugnatura.
    m.box(INK, (51, 2.92, 130.75), (85, 167, .38), 9, .12, 4, FRONT)
    m.box("MI_Opale", (51, 3.17, 130.75), (81, 163, .32), 8, .13, 5, FRONT)
    m.rod(BRASS, (5, 8, 109), (97, 8, 109), 2.2, 20)
    for x in (8,94):
        m.rod(BRONZE, (x,2.7,109), (x,8,109), 2.9, 20)
    return finish(m, name)


if __name__ == "__main__":
    export_static(__file__, build)
