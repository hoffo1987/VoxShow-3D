"""Piano inclinabile del leggio, con diffusore, guida, matita e copie di riserva."""

import sys
from math import cos, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static
from leggio import C, HINGE, S, board_part, finish, local, rect


def build(name):
    m = Model()
    dark, steel, brass, wood = "MI_Metallo", "MI_Alluminio", "MI_Ottone", "MI_Legno"
    board = board_part(m)
    # Cornice sottile di legno, piano opaco, battuta anteriore e viti a testa tonda.
    board(wood, 0, 0, 4.11, (61, 43, 1.83), 3, .64)
    board(brass, 0, 0, 4.98, (59.32, 41.28, .31), 2.36, .12)
    board(dark, 0, 0, 5.13, (58.8, 40.76, .54), 2.19, .22)
    # La staffa sul retro raccorda la cerniera al piano.
    for x in (-9.6, 9.6):
        # La boccola ruota su un asse da 37,6 mm. Il corpo dell'asse rimane sullo stelo.
        m.collar(dark, local(x, 0, 0), (1, 0, 0), 3.13, 1.93, 4.8, 40)
        board(dark, x, 0, 2.82, (4.8, 24.7, 1.25), 1.3, .46)
        for y in (-10, 10):
            m.collar(brass, local(x,y,2.13), (0,-S,C), .92,.42,.26,24)
            m.rod(steel, local(x,y,2.31), local(x,y,1.94), .61, 6)
    board(dark, 0, -19.5, 7.24, (58, 2.5, 4.4), 1, .6)
    board(wood, 0, -19.5, 9.48, (57.4, 2.16, .64), 1.02, .27)
    for sign in (-1, 1):
        board(brass, sign*15.25, -19.5, 9.81, (24.9, .14, .09), .06, .025)
    board(dark, 0, -19.5, 9.79, (5.16, 1.56, .19), .72, .07)
    for i, size in enumerate((.27, .61, .91, .55, 1.09, .67, .31)):
        board(brass, (i-3)*.42, -19.5, 9.89, (.21, size, .07), .09)
    for x in (-26.5, 26.5):
        for y in (-15, 16):
            m.collar(brass, local(x,y,5.43), (0,-S,C), .94,.66,.17,28)
            m.tube(steel, [(*local(x, y, z), r) for z, r in (
                (5.32, .78), (5.57, .78), (5.71, .62), (5.77, .46))], 28)
            board(dark, x, y, 5.76, (.82, .14, .05), .055)
            board(dark, x, y, 5.76, (.14, .82, .04), .055)
    for x in (-11, 11):
        # Cartellina e tre copie sfalsate. La faccia superiore di scorta è a 55,4 mm.
        board(wood, x, -2.94, 5.415, (21.92, 30.55, .074), .42, .024)
        sign = 1 if x > 0 else -1
        for offset, y, z, angle in ((.26, -3.08, 5.481, -.48), (.15, -3.18, 5.511, .29),
                                    (.0, -3.2, 5.54, 0)):
            a = radians(sign*angle)
            corners = [(-10.5, -14.85), (10.5, -14.85), (10.5, 14.85), (-10.5, 14.85)]
            m.loft("MI_Avorio", [[local(x+sign*offset+u*cos(a)-v*sin(a), y+u*sin(a)+v*cos(a), h)
                                  for u, v in corners] for h in (z-.03, z)], False)
        # Filetti e simbolo si leggono mentre la prima coppia è sollevata.
        board(brass, x, 4.45, 5.543, (17.8, .094, .021), .036)
        for side in (-1, 1):
            board(brass, x+side*5.82, -13.8, 5.543, (6.12, .066, .021), .025)
        for i, size in enumerate((.29, .63, 1.01, .54, 1.19, .74, .31)):
            board(dark, x+(i-3)*.41, 8.29, 5.543, (.21, size, .021), .09)
        # Due spalle fisse, asse continuo e boccola mobile su SM_Fogli.
        m.rod(steel, local(x-3.41, *HINGE), local(x+3.41, *HINGE), .232, 24)
        for side in (-1, 1):
            u = x+side*2.87
            board(dark, u, 12.61, 5.81, (.74, 1.68, .92), .32, .19)
            m.rod(dark, local(u-.37, *HINGE), local(u+.37, *HINGE), .55, 24)
            m.rod(brass, local(x+side*3.18, *HINGE), local(x+side*3.53, *HINGE), .36, 16)
            m.rod(steel, local(x+side*3.48, *HINGE), local(x+side*3.62, *HINGE), .22, 6)
        board(dark, x, 13.86, 5.57, (6.22, 1.38, .49), .46, .22)
        for u in (-2.32, 2.32):
            m.rod(brass, local(x+u, 13.96, 5.72), local(x+u, 13.96, 5.91), .31, 12)
            board(dark, x+u, 13.96, 5.916, (.39, .061, .044), .025)
    # I fermi laterali trattengono il dorso senza sovrapporsi ai fogli mobili.
    for side, y in ((-1, 6), (1, -3)):
        board(brass, side*22.38, y, 5.514, (1.43, 3.78, .12), .31)
        board(dark, side*22.48, y, 5.597, (.46, 2.46, .06), .18)
        board(brass, side*22.96, y, 5.54, (.23, 3.23, .36), .1, .073)

    # Segnariga mobile su una guida a sinistra del copione.
    m.rod(steel, local(-25.65, -12.9, 5.88), local(-25.65, 12.9, 5.88), .18, 16)
    for y in (-12.7, 12.7):
        board(wood, -25.65, y, 5.76, (2.54, 1.48, .82), .61, .22)
        m.rod(brass, local(-25.65, y, 6.09), local(-25.65, y, 6.32), .36, 16)
    for i in range(19):
        board(brass, -27.13, i*1.22-11.18, 5.41, (.98 if i%3 == 0 else .44, .092, .04), 0)
    board(dark, -25.65, -6.3, 5.93, (2.56, 2.63, 1.16), .75, .41)
    m.loft(brass, [[local(x, -6.3+y, z) for x, y in ((-25.49,-.53), (-22.7,-.53),
                   (-21.78,0), (-22.7,.53), (-25.49,.53))] for z in (5.92, 6.16)], False)
    m.rod(brass, local(-25.65, -6.3, 6.43), local(-25.65, -6.3, 6.59), .88, 24)
    m.rod(dark, local(-25.65, -6.3, 6.55), local(-25.65, -6.3, 6.69), .41, 6)
    # Matita esagonale con ghiera, gomma e punta sul margine destro.
    # Due fermi d'ottone la sostengono a metà corsa.
    def pencil(y):
        return local(25.1, y, 5.89)

    # Canale sagomato che impedisce alla mina di urtare il piano.
    for x in (24.38, 25.82):
        board(wood, x, -3.29, 5.53, (.4, 18.4, .39), .17, .082)
    # Fusto laccato con due anelli vicino alla ghiera. Il legno resta in vista alla punta.
    m.tube(dark, [(*pencil(y), .45) for y in (-10, 3.13)], 6, smooth=False)
    for y in (-9.38, -9.02):
        m.tube(brass, [(*pencil(t), .46) for t in (y, y+.14)], 6, smooth=False)
    m.tube(wood, [(*pencil(y), r) for y, r in (
        (3.1, .45), (3.47, .4), (5.01, .1))], 6, smooth=False)
    m.tube(dark, [(*pencil(y), r) for y, r in ((4.85, .135), (5.4, .04))], 8)
    m.rod(steel, pencil(-11), pencil(-9.85), .48, 24)
    for y in (-10.88, -10.66, -10.13):
        m.rod(brass, pencil(y), pencil(y+.11), .51, 24)
    m.rod("MI_Avorio", pencil(-11.82), pencil(-10.92), .41, 20)
    for y in (-7.6, .54):
        for x in (24.38, 25.82):
            board(brass, x, y, 5.62, (.62, .67, .47), .18, .076)
        m.tube(brass, [(*local(25.1+.63*cos(radians(a)), y, 5.88+.63*sin(radians(a))), .16)
                       for a in range(-48, 229, 12)], 8)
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
    for i in range(11):
        board(steel, (i-5)*.81-.5, 17.31, 12.55, (.19, 1.11, .26), .083)
    board(dark, -10.21, 17.31, 12.43, (4.11, 1.87, .46), .37)
    board(brass, -9.48, 17.31, 12.75, (2.07, 1.38, .36), .29)
    board("MI_Opale", -11.54, 17.31, 12.66, (.27, .92, .16), .12)
    # Potenziometro con scala radiale e indice incastonato.
    for i in range(11):
        a = radians(i*28-50)
        m.rod(dark, local(9+1.29*cos(a), 17.31+1.29*sin(a), 12.38),
              local(9+1.56*cos(a), 17.31+1.56*sin(a), 12.38), .063, 6)
    m.tube(dark, [(*local(9, 17.31, h), r) for h, r in (
        (12.27, 1.14), (12.48, 1.14), (12.59, .93), (13.11, .93), (13.21, .84))], 32)
    m.rod(brass, local(9, 17.31, 13.17), local(9, 17.31, 13.27), .79, 32)
    m.rod(dark, local(9.1, 17.45, 13.28), local(9.44, 17.94, 13.28), .079, 8)

    # I convessi seguono l'angolo del piano anche sugli sbalzi della luce.
    hulls = [rect((0, 0, 4.31), (60.86, 42.89, 2.27)),
             rect((0, -19.5, 7.59), (58, 2.5, 4.46)),
             rect((0, 17.36, 11.04), (29, 4, 3.08))]
    for side in (-1, 1):
        hulls.append(rect((side*9.6, 0, 2.82), (4.8, 24.7, 1.25)))
        hulls.append(rect((side*12, 18.87, 7.67), (1.48, 1.94, 4.75)))
    return finish(m, name, hulls, 33000)


if __name__ == "__main__":
    export_static(__file__, build)
