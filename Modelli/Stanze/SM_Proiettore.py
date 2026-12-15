"""Proiettore su colonna rastremata. Il perno della bobina è a destra, a quota 137 cm."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    dark, teal, gold = "MI_Metallo", "MI_Petrolio", "MI_Ottone"
    front, side = (90, 0, 0), (90, 0, 90)
    m.box(dark, (0, 0, 4), (55, 67, 8), 9, 3, 4)
    start = len(m.vertices)
    m.box(teal, (0, 0, 49), (43, 46, 85), 6, 2, 4)
    for v in m.vertices[start:]:
        v.x *= 1 - .22*(v.z-6.5)/85
    m.box(dark, (0, 0, 92), (51, 65, 8), 5, 2)
    m.box("MI_Legno", (0, 0, 94.2), (51.3, 65.3, 1.65), 5, .65)
    m.box(gold, (0, 0, 8.4), (44, 47, 1.3), 6, .48)
    # Portello con guarnizione, prese d'aria e maniglia a ponte.
    m.box(dark, (0, -23, 49), (28, 67, 1.8), 3, .7, 3, front)
    m.box(teal, (0, -23.8, 49), (26.4, 65.3, 1), 2.4, .45, 3, front)
    for i in range(-3, 4):
        m.box(dark, (0, -24.34, 36+i*3.35), (19-.53*i**2, 1.42, .6),
              .68, steps=2, rotation=front)
    for x in (-7.5, 7.5):
        m.rod(dark, (x, -24, 72), (x, -27, 72), 1.25)
    m.rod(gold, (-8.4, -26.65, 72), (8.4, -26.65, 72), 1.1)
    m.rod(dark, (0, -24, 62), (0, -25, 62), 2, 16)
    m.rod(gold, (0, -25, 62), (0, -25.4, 62), 1.45, 12)

    # Ralla girevole e coperchio di legno.
    m.tube(dark, [(0, 0, 95, 18), (0, 0, 97, 18), (0, 0, 99, 14), (0, 0, 102, 14)], 24)
    m.rod(gold, (0, 0, 99), (0, 0, 100), 14.5, 24)
    m.box(teal, (0, 0, 122), (44, 60, 43), 7, 4, 5)
    m.box(dark, (0, 0, 143.5), (39, 55, 3), 5, 1)
    m.box("MI_Legno", (0, 0, 145.4), (36, 52, 1.8), 4, .65)
    for z in (112, 116, 120, 124):
        for x in (-22, 22):
            m.box(dark, (x, 6, z), (22, 2.1, .49), 1, steps=2, rotation=side)

    # Obiettivo a soffietto, anelli di messa a fuoco e vetro convesso.
    m.tube(dark, [(0, -29, 123, 16), (0, -32, 123, 16), (0, -34, 123, 13.5),
                  (0, -35, 123, 11), (0, -47, 123, 10.1)], 28)
    for y, r, mat in ((-32, 16.25, gold), (-36, 11.7, dark), (-38, 11.5, dark),
                      (-40, 11.4, dark), (-42, 11.3, gold), (-44, 11.1, dark)):
        m.rod(mat, (0, y+.6, 123), (0, y-.6, 123), r, 28)
    m.collar(gold, (0, -47, 123), (0, 1, 0), 11.15, 9.35, 3.8, 28)
    m.tube("MI_Schermo", [(0, -47, 123, 9.5), (0, -48.7, 123, 8.4),
                          (0, -49.65, 123, 5.3), (0, -50, 123, 2)], 28)
    # Le due facce della bobina montata corrono a x = 24,5 e 30,5.
    m.rod(dark, (20, 0, 137), (24, 0, 137), 6, 24)
    m.rod(gold, (24, 0, 137), (32.5, 0, 137), 1.5, 20)
    for i, x in enumerate((-12, 0, 12)):
        m.rod(dark, (x, 29, 121), (x, 33, 121), 4, 16)
        m.rod(gold, (x, 33, 121), (x, 34, 121), 3, 14)
        m.box(dark, (x, 34, 121), (.55, 4.65, .25), .24,
              steps=1, rotation=(90, 28*(i-1), 0))
    m.collision((0, 0, 49), (50, 64, 98))
    m.collision((0, 0, 122), (44, 60, 48))
    m.collision((0, -40, 123), (22, 20, 22))
    return m.finish(name, 5000)


if __name__ == "__main__":
    export_static(__file__, build)
