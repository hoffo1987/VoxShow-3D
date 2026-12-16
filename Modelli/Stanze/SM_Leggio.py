"""Leggio telescopico da studio per due fogli A4, inclinato di 42° con luce di lettura."""

import sys
from math import cos, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    dark, steel, brass, wood = "MI_Metallo", "MI_Alluminio", "MI_Ottone", "MI_Legno"
    # Zavorra a campana, fascetta di serraggio e pomello laterale del tubo telescopico.
    m.tube(dark, [(0, 0, h, r) for h, r in (
        (0, 20.25), (.55, 21), (1.42, 21), (2, 20.65), (2.68, 19.2), (3.89, 11),
        (4.72, 6), (5.62, 4.3), (6.6, 3.86), (9.4, 3.86), (10.15, 3.32))], 32)
    m.rod(dark, (0, 0, 9.5), (0, 0, 84), 2.44, 16)
    m.rod(steel, (0, 0, 83), (0, 0, 113), 1.65, 16)
    for h in (9.42, 79.84):
        m.rod(brass, (0, 0, h), (0, 0, h+.67), 3.71 if h < 10 else 3.11, 20)
    m.tube(dark, [(0, 0, 80.4, 3), (0, 0, 85.1, 3), (0, 0, 86.12, 2.43)], 16)
    m.rod(steel, (2.75, 0, 83.3), (4.8, 0, 83.3), .68, 10)
    m.tube(dark, [(4.5, 0, 83.3, 1.56), (4.91, 0, 83.3, 1.98),
                  (6.22, 0, 83.3, 1.98), (6.58, 0, 83.3, 1.65)], 12, smooth=False)
    m.rod(dark, (-14, 0, 113), (14, 0, 113), 3.5, 16)
    for side in (-1, 1):
        m.rod(brass, (side*14, 0, 113), (side*14.64, 0, 113), 3.1, 16)
        m.rod(dark, (side*14.62, 0, 113), (side*15.46, 0, 113), 2.13, 12)

    c, s = cos(radians(42)), sin(radians(42))

    def local(x, y, z):
        return (x, y*c-z*s, 113+y*s+z*c)

    def board(slot, x, y, z, size, radius, roll=0):
        steps = 3 if size[0] > 28 else (2 if size[0] > 5 else 1)
        m.box(slot, local(x, y, z), size, radius, roll, steps, (42, 0, 0))

    # Cornice sottile di legno, piano opaco, battuta anteriore e viti a testa tonda.
    board(wood, 0, 0, 4.11, (61, 43, 1.83), 3, .64)
    board(dark, 0, 0, 5.13, (59.6, 41.6, .54), 2.37, .22)
    board(dark, 0, -19.5, 7.24, (58, 2.5, 4.4), 1, .6)
    board(wood, 0, -19.5, 9.48, (57.4, 2.16, .64), 1.02, .27)
    for x in (-26.5, 26.5):
        for y in (-15, 16):
            m.tube(steel, [(*local(x, y, z), r) for z, r in ((5.32, .78), (5.57, .78), (5.77, .46))], 12)
    for x in (-11, 11):
        # La seconda pagina sporge appena dalla prima. Il foglio superiore
        # resta piano, così il copione a schermo ha sempre la stessa origine.
        board("MI_Avorio", x*1.04, -2.9, 5.42, (21, 29.7, .12), .17)
        board("MI_Avorio", x, -3.2, 5.51, (21, 29.7, .24), .18)
        # Due mollette corte, con perno, sopra il margine dei fogli.
        board(dark, x, 12.62, 5.79, (6.22, 1.69, .92), .54, .24)
        board(brass, x, 11.63, 5.73, (4.2, 2.56, .26), .52, .11)
        m.rod(steel, local(x-3.32, 12.4, 6.18), local(x+3.32, 12.4, 6.18), .39, 10)
        for side in (-1, 1):
            m.rod(brass, local(x+side*2.24, 12.4, 6.18),
                  local(x+side*2.62, 12.4, 6.18), .57, 12)
        # Linguetta di presa e dentellatura per sollevare la pinza.
        board(dark, x, 13.72, 6.17, (3.3, 2.67, .46), .44)
        for y in (13.55, 14.08, 14.61):
            board(steel, x, y, 6.43, (2.43, .14, .11), 0)
    for side, y in ((-1, 6), (1, -3)):
        board(brass, side*21.84, y, 5.56, (2.47, 3.78, .08), .31)
    # Matita esagonale con ghiera, gomma e punta sul margine destro.
    # Due fermi d'ottone la sostengono a metà corsa.
    def pencil(y):
        return local(25.1, y, 5.89)

    m.tube(wood, [(*pencil(y), r) for y, r in (
        (-10, .45), (3.1, .45), (3.47, .4), (5.01, .1))], 6, smooth=False)
    m.tube(dark, [(*pencil(y), r) for y, r in ((4.85, .135), (5.4, .04))], 8)
    m.rod(steel, pencil(-11), pencil(-9.85), .48, 12)
    m.rod("MI_Avorio", pencil(-11.82), pencil(-10.92), .41, 12)
    for y in (-7.6, .54):
        board(brass, 25.1, y, 5.93, (1.64, .83, 1.21), .21)
        board(dark, 25.1, y, 6.54, (1.44, .27, .07), 0)
    # Due colli piegati portano il diffusore verso la carta.
    for x in (-12, 12):
        m.tube(dark, [(*local(x, y, z), .7) for y, z in
                      ((19, 5.25), (19, 8.53), (18.65, 9.62), (17.4, 10.74))], 10)
    board(dark, 0, 17.36, 11, (29, 4, 2.6), 1.5, .6)
    board("MI_Opale", 0, 16.9, 9.7, (26, 2, .4), .7)
    board(brass, 0, 15.36, 11, (24, .12, .32), .04)
    board(dark, -10.21, 17.31, 12.43, (4.11, 1.87, .46), .37)
    board(brass, -9.48, 17.31, 12.75, (2.07, 1.38, .36), .29)
    for x in (6.1, 7.3, 8.5, 9.7, 10.9):
        board(steel, x, 17.31, 12.29, (.44, 1.71, .12), .2)
    m.collision((0, 0, 55), (11, 11, 110))
    m.collision((0, -3, 116), (60, 31, 24))
    return m.finish(name, 5000)


if __name__ == "__main__":
    export_static(__file__, build)
