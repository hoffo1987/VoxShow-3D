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
        (4.72, 6), (5.62, 4.3), (6.6, 3.86), (9.4, 3.86), (10.15, 3.32))], 96)
    m.rod(dark, (0, 0, 9.5), (0, 0, 84), 2.44, 36)
    m.rod(steel, (0, 0, 83), (0, 0, 113), 1.65, 36)
    m.collar(brass, (0, 0, 1.28), (0, 0, 1), 21.04, 20.82, .22, 96)
    # Repere graduato sul cursore telescopico e tacca lunga ogni cinque cm.
    for i in range(24):
        m.box(dark, (0, -1.65, i+86.6), (.76 if i%5 == 0 else .44, .12, .08))
    for h in (9.42, 79.84):
        m.rod(brass, (0, 0, h), (0, 0, h+.67), 3.71 if h < 10 else 3.11, 40)
    m.tube(dark, [(0, 0, 80.4, 3), (0, 0, 85.1, 3), (0, 0, 86.12, 2.43)], 40)
    m.rod(steel, (2.75, 0, 83.3), (4.8, 0, 83.3), .68, 20)
    m.tube(dark, [(4.5, 0, 83.3, 1.56), (4.91, 0, 83.3, 1.98),
                  (6.22, 0, 83.3, 1.98), (6.58, 0, 83.3, 1.65)], 40)
    m.rod(brass, (6.55, 0, 83.3), (6.63, 0, 83.3), 1.22, 32)
    for i in range(24):
        a = radians(i*15)
        y, z = 1.94*cos(a), 83.3+1.94*sin(a)
        m.rod(dark, (4.94, y, z), (6.17, y, z), .13, 8)
    m.rod(dark, (-14, 0, 113), (14, 0, 113), 3.5, 40)
    for side in (-1, 1):
        m.rod(brass, (side*14, 0, 113), (side*14.64, 0, 113), 3.1, 32)
        m.rod(dark, (side*14.62, 0, 113), (side*15.46, 0, 113), 2.13, 32)
        m.collar(steel, (side*15.71, 0, 113), (1, 0, 0), 1.18, .64, .62, 6)

    c, s = cos(radians(42)), sin(radians(42))

    def local(x, y, z):
        return (x, y*c-z*s, 113+y*s+z*c)

    def board(slot, x, y, z, size, radius, roll=0):
        steps = 8 if size[0] > 28 else (5 if size[0] > 5 else 3)
        m.box(slot, local(x, y, z), size, radius, roll, steps, (42, 0, 0))

    # Cornice sottile di legno, piano opaco, battuta anteriore e viti a testa tonda.
    board(wood, 0, 0, 4.11, (61, 43, 1.83), 3, .64)
    board(brass, 0, 0, 4.98, (59.32, 41.28, .31), 2.36, .12)
    board(dark, 0, 0, 5.13, (58.8, 40.76, .54), 2.19, .22)
    # La staffa sul retro raccorda la cerniera al piano.
    for x in (-9.6, 9.6):
        board(dark, x, 0, 2.82, (4.8, 24.7, 1.25), 1.3, .46)
        for y in (-10, 10):
            m.collar(brass, local(x,y,2.13), (0,-s,c), .92,.42,.26,24)
            m.rod(steel, local(x,y,2.31), local(x,y,1.94), .61, 6)
    board(dark, 0, -19.5, 7.24, (58, 2.5, 4.4), 1, .6)
    board(wood, 0, -19.5, 9.48, (57.4, 2.16, .64), 1.02, .27)
    board(brass, 0, -19.5, 9.81, (56.2, .14, .09), .06, .025)
    for x in (-26.5, 26.5):
        for y in (-15, 16):
            m.collar(brass, local(x,y,5.43), (0,-s,c), .94,.66,.17,28)
            m.tube(steel, [(*local(x, y, z), r) for z, r in (
                (5.32, .78), (5.57, .78), (5.71, .62), (5.77, .46))], 28)
            board(dark, x, y, 5.76, (.82, .14, .05), .055)
            board(dark, x, y, 5.76, (.14, .82, .04), .055)
    for x in (-11, 11):
        # La seconda pagina sporge appena dalla prima. Il foglio superiore
        # resta piano, così il copione a schermo ha sempre la stessa origine.
        for i in range(4):
            board("MI_Avorio", x*(1+.013*i), -3.2+.16*i, 5.60-.056*i, (21, 29.7, .06), .16, .018)
        # Filetti tipografici, numerazione nel margine e piccolo simbolo sonoro.
        # Le basi dei testi in Unreal restano a quota 5,73.
        board(brass, x, 4.45, 5.64, (17.8, .075, .04), .03)
        for side in (-1, 1):
            board(brass, x+side*5.82, -13.8, 5.64, (6.12, .066, .04), .025)
        for i, size in enumerate((.21, .46, .74, .39, .87, .54, .23)):
            board(dark, x+(i-3)*.29, 8.29, 5.64, (.14, size, .04), .06)
        # Due mollette corte, con perno, sopra il margine dei fogli.
        board(dark, x, 12.62, 5.79, (6.22, 1.69, .92), .54, .24)
        board(brass, x, 11.63, 5.73, (4.2, 2.56, .26), .52, .11)
        m.rod(steel, local(x-3.32, 12.4, 6.18), local(x+3.32, 12.4, 6.18), .39, 24)
        for side in (-1, 1):
            m.rod(brass, local(x+side*2.24, 12.4, 6.18),
                  local(x+side*2.62, 12.4, 6.18), .57, 24)
            for j in range(4):
                m.collar(steel, local(x+side*(1.60+.16*j), 12.4, 6.18),
                         (1, 0, 0), .54, .38, .12, 20)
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
    m.rod(steel, pencil(-11), pencil(-9.85), .48, 24)
    for y in (-10.88, -10.66, -10.13):
        m.rod(brass, pencil(y), pencil(y+.11), .51, 24)
    m.rod("MI_Avorio", pencil(-11.82), pencil(-10.92), .41, 20)
    for y in (-7.6, .54):
        board(brass, 25.1, y, 5.93, (1.64, .83, 1.21), .21)
        board(dark, 25.1, y, 6.54, (1.44, .27, .07), 0)
    # Due colli piegati portano il diffusore verso la carta.
    for x in (-12, 12):
        m.tube(dark, [(*local(x, y, z), .7) for y, z in
                      ((19, 5.25), (19, 8.53), (18.91, 9.19), (18.65, 9.62),
                       (18.21, 10.16), (17.4, 10.74))], 20)
        m.rod(brass, local(x, 19, 5.34), local(x, 19, 5.95), 1.02, 28)
    board(dark, 0, 17.36, 11, (29, 4, 2.6), 1.5, .6)
    board("MI_Opale", 0, 16.9, 9.7, (26, 2, .4), .7)
    board(brass, 0, 15.36, 11, (24, .12, .32), .04)
    board(wood, 0, 17.31, 12.28, (28, 2.86, .21), 1.3, .07)
    board(dark, -.5, 17.31, 12.41, (9.86, 1.69, .17), .69, .07)
    for i in range(15):
        board(steel, (i-7)*.61-.5, 17.31, 12.55, (.19, 1.11, .26), .083, .066)
    board(dark, -10.21, 17.31, 12.43, (4.11, 1.87, .46), .37)
    board(brass, -9.48, 17.31, 12.75, (2.07, 1.38, .36), .29)
    for x in (6.1, 7.3, 8.5, 9.7, 10.9):
        board(steel, x, 17.31, 12.41, (.44, 1.71, .12), .2, .048)
    m.collision((0, 0, 55), (11, 11, 110))
    m.collision((0, -3, 116), (60, 31, 24))
    return m.finish(name, 38000)


if __name__ == "__main__":
    export_static(__file__, build)
