"""Leggio telescopico da studio per due fogli A4, inclinato di 42° con luce di lettura."""

import sys
from math import cos, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def script_sheet(m, local, center):
    """Un angolo del foglio si solleva. La zona stampata resta a 56,3 mm."""
    side = 1 if center > 0 else -1
    columns = sorted(side*x for x in (-10.5, 3.8, 5.3, 6.7, 8.1, 9.2, 10.1, 10.5))
    # L'angolo del foglio si arriccia in diagonale sotto il numero di pagina.
    rows = (-18.05, -17.87, -17.56, -17.14, -16.58, -15.8, -15.1, -14.6, 11.65)
    rings = []
    for y in rows:
        edge = []
        for x in columns:
            fold = max(0, 1-(10.5-side*x)/5.2-(18.05+y)/3.45)
            lift = fold*fold*(1.56 if center > 0 else .79)
            edge.append((center+x-side*.24*lift, y+.41*lift, 5.63+lift))
        rings.append([local(*p) for p in edge] + [local(x, y, z-.054) for x, y, z in reversed(edge)])
    # I bordi tagliati hanno normali distinte dalle due facce della carta.
    start = len(m.faces)
    m.loft("MI_Avorio", rings)
    for i in range(len(rings)-1):
        for k in (1, 2):
            m.surface[start+(2*i+k)*len(columns)-1] = ("MI_Avorio", False)
    # Anche gli spessori terminali sono a quad, senza ventagli di triangoli allineati.
    for i in range(len(m.faces)-2, len(m.faces)):
        cap = m.faces[i]
        # Entrambe le testate hanno gli stessi indici speculari sul verso inferiore.
        m.faces[i] = (cap[0], cap[1], cap[-2], cap[-1])
        for j in range(1, len(columns)-1):
            m.face((cap[j], cap[j+1], cap[-2-j], cap[-1-j]), "MI_Avorio")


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
    # Scala sul cursore telescopico e tacca lunga ogni cinque cm.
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
    for sign in (-1, 1):
        board(brass, sign*15.25, -19.5, 9.81, (24.9, .14, .09), .06, .025)
    board(dark, 0, -19.5, 9.79, (5.16, 1.56, .19), .72, .07)
    for i, size in enumerate((.27, .61, .91, .55, 1.09, .67, .31)):
        board(brass, (i-3)*.42, -19.5, 9.89, (.21, size, .07), .09)
    for x in (-26.5, 26.5):
        for y in (-15, 16):
            m.collar(brass, local(x,y,5.43), (0,-s,c), .94,.66,.17,28)
            m.tube(steel, [(*local(x, y, z), r) for z, r in (
                (5.32, .78), (5.57, .78), (5.71, .62), (5.77, .46))], 28)
            board(dark, x, y, 5.76, (.82, .14, .05), .055)
            board(dark, x, y, 5.76, (.14, .82, .04), .055)
    for x in (-11, 11):
        # La cartellina sporge dal fascicolo. Le due copie sotto si aprono a ventaglio.
        board(wood, x, -2.94, 5.432, (21.92, 30.55, .096), .42, .036)
        # Il dorso della cartellina porta due angolari fermafogli.
        for sign in (-1, 1):
            corner = [(9.12,11.87), (10.62,10.37), (10.62,11.51), (10.26,11.87)]
            if sign < 0:
                corner.reverse()
            m.loft(brass, [[local(x+sign*u, v, h) for u, v in corner]
                           for h in (5.455, 5.75)], False)
        script_sheet(m, local, x)
        for offset, y, z, angle in ((.09, -3.08, 5.548, 1.17), (.28, -2.91, 5.493, -.55)):
            sign = 1 if x > 0 else -1
            a = radians(sign*angle)
            corners = [(-10.5, -14.85), (10.5, -14.85), (10.5, 14.85), (-10.5, 14.85)]
            m.loft("MI_Avorio", [[local(x+sign*offset+u*cos(a)-v*sin(a), y+u*sin(a)+v*cos(a), h)
                                  for u, v in corners] for h in (z-.027, z+.027)], False)
        # Filetti tipografici, numerazione nel margine e piccolo simbolo sonoro.
        # Le basi dei testi in Unreal restano a quota 5,73.
        board(brass, x, 4.45, 5.64, (17.8, .094, .04), .036)
        for side in (-1, 1):
            board(brass, x+side*5.82, -13.8, 5.64, (6.12, .066, .04), .025)
        for i, size in enumerate((.29, .63, 1.01, .54, 1.19, .74, .31)):
            board(dark, x+(i-3)*.41, 8.29, 5.66, (.21, size, .09), .09)
        # Segni di respiro a matita e richiami alla battuta sul margine.
        for y in ((-6.25,) if x < 0 else (.23, -6.21)):
            m.tube(dark, [(*local(x+u, y+v, 5.645), .054)
                          for u, v in ((-9.25, .71), (-9.76, .64), (-9.8, -.63), (-9.26, -.66))], 6)
            for dx in (9.21, 9.54):
                m.rod(dark, local(x+dx, y-.36, 5.645), local(x+dx+.22, y+.33, 5.645), .046, 6)
        # Due mollette corte, con perno, sopra il margine dei fogli.
        board(dark, x, 12.62, 5.79, (6.22, 1.69, .92), .54, .24)
        board(brass, x, 11.63, 5.73, (4.2, 2.56, .26), .52, .11)
        board(dark, x, 10.77, 5.86, (3.42, .37, .1), .16, .04)
        m.rod(steel, local(x-3.32, 12.4, 6.18), local(x+3.32, 12.4, 6.18), .39, 24)
        for side in (-1, 1):
            m.rod(brass, local(x+side*2.24, 12.4, 6.18),
                  local(x+side*2.62, 12.4, 6.18), .57, 24)
            # Molla di torsione in un solo filo. Un capo preme sulla
            # molletta del foglio, l'altro scarica sulla base posteriore.
            coil = [(*local(x+side*1.39, 11.02, 5.86), .072),
                    (*local(x+side*1.46, 11.52, 5.98), .072)]
            for j in range(50):
                angle = radians(160-j*27)
                coil.append((*local(x+side*(1.5+.68*j/49), 12.4+.49*cos(angle),
                                    6.18+.49*sin(angle)), .072))
            coil.extend([(*local(x+side*2.19, 12.18, 5.66), .072),
                         (*local(x+side*2.22, 11.82, 5.62), .072)])
            m.tube(steel, coil, 6)
        # Linguetta di presa e dentellatura per sollevare la pinza.
        board(dark, x, 13.72, 6.17, (3.3, 2.67, .46), .44)
        for y in (13.55, 14.08, 14.61):
            board(steel, x, y, 6.43, (2.43, .14, .11), 0)
    for side, y in ((-1, 6), (1, -3)):
        board(brass, side*21.84, y, 5.664, (2.47, 3.78, .12), .31)
        board(dark, side*22.48, y, 5.729, (.46, 2.46, .06), .18)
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
                   (-20.35,0), (-22.7,.53), (-25.49,.53))] for z in (5.92, 6.16)], False)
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
    m.collision((0, 0, 55), (11, 11, 110))
    m.collision((0, -3, 116), (60, 31, 24))
    return m.finish(name, 38000)


if __name__ == "__main__":
    export_static(__file__, build)
