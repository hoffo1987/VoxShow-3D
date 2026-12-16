"""Tavolino in noce con piano ellittico, intarsi di ottone e puntali torniti."""

import sys
from math import cos, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


WOOD = "MI_Legno"
BRASS = "MI_Ottone"
DARK = "MI_Noce"


def oval(m, slot, profile, n=128, *, closed=False):
    m.loft(slot, [[(rx*cos(a), ry*sin(a), z) for a in (i*tau/n for i in range(n))]
                  for z, rx, ry in profile], closed=closed)


def leg(x, y, z, radius):
    return (x*(37-.138*z), y*(16-.083*z), z, radius)


def build(name):
    m = Model()
    # Il bordo gira sotto il piano, che rimane liscio e libero fino al filetto.
    oval(m, WOOD, [(38.4, 51, 24), (38.57, 51.72, 24.72), (39.82, 54.41, 27.41),
                   (40.14, 54.82, 27.82), (40.53, 55, 28), (41.3, 55, 28),
                   (41.68, 54.87, 27.87), (41.92, 54.55, 27.55), (42, 54.1, 27.1)])
    oval(m, BRASS, [(40.28, 54.84, 27.84), (40.55, 55.04, 28.04),
                    (40.76, 55.04, 28.04), (40.8, 54.84, 27.84)], closed=True)
    for slot, inset, width in ((DARK, .53, 1.28), (BRASS, 2.26, .17), (DARK, 2.81, .11)):
        m.loft(slot, [[((54-inset-d)*cos(a), (27-inset-d)*sin(a), h)
                       for a in (i*tau/144 for i in range(144))]
                      for d,h in ((0,41.91),(0,42.048),(width,42.048),(width,41.91))],
               False, closed=True)

    # Piccoli rombi incassati nella fascia scura, orientati lungo la tangente.
    for i in range(44):
        a = i*tau/44
        dx = .025 if i % 11 == 0 else .015
        corners = [((52.83-d)*cos(a+t), (25.83-d)*sin(a+t))
                   for d,t in ((-.45,0), (0,dx), (.45,0), (0,-dx))]
        m.loft(BRASS, [[(x,y,h) for x,y in corners] for h in (41.96,42.08)], False)

    oval(m, DARK, [(35.68, 44.65, 19.9), (35.87, 45.12, 20.37), (36.19, 45.4, 20.65),
                   (37.1, 45.4, 20.65), (37.37, 45.16, 20.41), (38.52, 45.16, 20.41)])
    oval(m, BRASS, [(37.26, 45.2, 20.45), (37.38, 45.33, 20.58),
                    (37.54, 45.33, 20.58), (37.64, 45.09, 20.34)], closed=True)

    # Intarsio a disco nel noce, in corrispondenza della tazza. Quando la si
    # solleva compaiono l'etichetta e il foro centrale in ottone.
    for slot,outer,inner,z in ((DARK,8.25,2.41,42.026), (BRASS,8.55,8.37,42.052),
                               (BRASS,7.55,7.42,42.064), (BRASS,7.1,6.98,42.064),
                               (BRASS,2.73,2.57,42.064), (BRASS,.54,.29,42.052)):
        m.collar(slot, (31.7,6.6,z-.046), (0,0,1), outer,inner,.092,72)

    # Un solo convesso sotto tutto il ripiano. Una rivista scivola senza trovare
    # i bordi fra scatole adiacenti e il vano tra i quattro piedi resta aperto.
    top = Model()
    oval(top, WOOD, [(35.68, 45.1, 20.4), (40.8, 55, 28), (42, 54.1, 27.1)], 28)
    top.finish(f"UCX_{name}_00", 200).data.materials.clear()
    index = 1
    for x in (-1, 1):
        for y in (-1, 1):
            def turn(slot, profile):
                m.tube(slot, [leg(x,y,z,r) for z,r in profile], 32)
            turn(DARK, [(.27, 1.68), (.47, 1.76), (.73, 1.72)])
            turn(BRASS, [(.45, 1.75), (.58, 1.95), (5.5, 2.09), (5.69, 2.01)])
            turn(WOOD, [(5.55, 2.04), (6, 2.08), (32, 3.15), (35.3, 3.44), (36.8, 3.39)])
            turn(DARK, [(4.2, 2.07), (4.34, 2.11), (4.51, 2.06)])
            turn(BRASS, [(32.18, 3.09), (32.32, 3.25), (32.53, 3.18)])
            turn(BRASS, [(33.18, 3.28), (33.47, 3.47), (36.5, 3.63)])
            # Innesto svasato, fissato alla fascia con due viti a taglio.
            turn(DARK, [(34.61,3.54), (34.88,3.85), (35.21,3.88),
                        (35.47,4.27), (35.68,4.28), (35.96,4.13)])
            for side in (-1,1):
                cx,cy,z,_ = leg(x,y,34.06,0)
                sx,sy = .65*side,.76*y
                m.tube(DARK, [(cx+sx*d,cy+sy*d,z,r) for d,r in
                              ((3.28,.37),(3.54,.41),(3.62,.31))],16)
                m.rod(BRASS, (cx+sx*3.62-.23*sy,cy+sy*3.62+.23*sx,z-.08),
                             (cx+sx*3.62+.23*sy,cy+sy*3.62-.23*sx,z+.08),.048,6)
            foot = Model()
            foot.loft(WOOD, [[(cx+r*cos(i*tau/10), cy+r*sin(i*tau/10), z) for i in range(10)]
                             for cx,cy,z,r in (leg(x,y,0,1.94), leg(x,y,35.68,3.54))])
            foot.finish(f"UCX_{name}_{index:02}", 48).data.materials.clear()
            index += 1
    return m.finish(name, 25000)


if __name__ == "__main__":
    export_static(__file__, build)
