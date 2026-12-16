"""Coppia di pagine A4 solidali ai fermagli incernierati. La stampa le segue durante il giro."""

import sys
from math import cos, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static
from leggio import HINGE, board_part, finish, local, rect


def script_sheet(m, local, center):
    """Il ricciolo si alza all'esterno, lontano dalla battuta e dall'area di stampa."""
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
    dark, steel, brass = "MI_Metallo", "MI_Alluminio", "MI_Ottone"
    board = board_part(m)
    for x in (-11, 11):
        script_sheet(m, local, x)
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
        # La pinza e la carta girano insieme. Il bordo del foglio arriva a v=11,65.
        # La lamella lo prende per 13 mm e risale verso la boccola dal lato mobile.
        board(brass, x, 11.31, 5.716, (4.2, 1.94, .19), .35, .074)
        board(dark, x, 10.77, 5.835, (3.42, .37, .1), .16, .04)
        m.collar(dark, local(x, *HINGE), (1, 0, 0), .45, .263, 4.77, 32)
        for side in (-1, 1):
            m.collar(brass, local(x+side*2.19, *HINGE), (1, 0, 0), .49, .274, .28, 28)
            # Molla di ritegno avvolta sul lato della linguetta. Il terminale
            # rientra nella pinza senza attraversare il dorso della carta.
            coil = [(*local(x+side*1.12, 10.76, 5.86), .057),
                    (*local(x+side*1.20, 11.61, 6.12), .057)]
            for j in range(49):
                a = radians(171-j*29)
                coil.append((*local(x+side*(1.22+.73*j/48), 12.4+.49*cos(a),
                                    6.18+.49*sin(a)), .057))
            coil.append((*local(x+side*2.04, 12.15, 5.82), .057))
            m.tube(steel, coil, 7)
        # Tratto di presa sulla pinza sopra il filo tipografico.
        for i in range(-2, 3):
            board(steel, x+i*.34, 11.30, 5.826, (.14, .45, .091), .066, .032)
    hulls = [rect((x, -3.2, 5.60), (21, 29.7, .12)) for x in (-11, 11)]
    return finish(m, name, hulls, 11500)


if __name__ == "__main__":
    export_static(__file__, build)
