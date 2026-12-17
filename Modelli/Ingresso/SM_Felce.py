"""Felce a spada su piedistallo di noce. Origine sul pavimento sotto il colletto."""

import sys
from math import cos, pi, sin, tau
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


UP = Vector((0, 0, 1))
BRASS = "MI_Ottone"


def turn(m, slot, profile, sides):
    # La scannellatura si spegne prima del bordo del vaso e ai piedi del calice.
    m.loft(slot, [[((r+d*cos(18*a))*cos(a), (r+d*cos(18*a))*sin(a), z)
                   for a in (i*tau/sides for i in range(sides))] for z, r, d in profile])


def planter(m, name):
    turn(m, "MI_Noce", [(0, 14, 0), (.6, 14.8, 0), (2.1, 14.8, 0), (3.4, 13, 0),
                        (5, 10.1, 0), (8, 8.6, 0), (29, 6.7, 0), (33, 7.5, 0),
                        (36.2, 10.9, 0), (37, 11.4, 0)], 40)
    turn(m, "MI_Ceramica", [(36.7, 11.25, 0), (38, 13.2, .15), (43, 16.7, .51),
                            (49, 18.6, .68), (58, 19.8, .8), (61, 20.25, .48),
                            (62, 20.7, 0), (63.8, 20.7, 0), (64.3, 20.18, 0),
                            (64.3, 19.48, 0), (63.9, 19.1, 0), (60, 18.9, 0)], 72)
    for z, r, h in ((1.32, 14.93, .8), (33.6, 8.67, .64), (36.5, 11.8, 1.24), (63.1, 20.8, .62)):
        m.collar(BRASS, (0, 0, z), UP, r, r-1.42, h, 40)
    turn(m, "MI_Torba", [(60.4, 19.2, 0), (62.3, 19.2, 0), (62.7, 11, 0)], 32)
    for i in range(13):
        a = i*2.4
        r = 9+8*(.5+.5*cos(i*4))
        m.box("MI_Corteccia", (r*cos(a), r*sin(a), 62.48), (2.3, 1.2, .86), .34,
              steps=1, rotation=(12, 4, i*79))

    for i, profile in enumerate(([(0, 14.8, 0), (36.7, 8.7, 0)],
                                 [(36.7, 11.5, 0), (43, 17.2, 0), (52, 20.1, 0), (64, 20.8, 0)])):
        hull = Model()
        turn(hull, "MI_Noce", profile, 18)
        hull.finish(f"UCX_{name}_{i:02}", 160).data.materials.clear()


def pinna(m, slot, at, direction, width, length, radius, bend):
    """La sezione a losanga forma la costa centrale e chiude le due pagine."""
    normal = direction.cross(width).normalized()
    rows = []
    for t, scale in ((0, .14), (.17, .81), (.4, 1), (.68, .84), (.9, .42), (1, .04)):
        p = at+direction*(length*t) + normal*(bend*t*(1.72-2.37*t))
        edge = width*(radius*scale)
        fold = normal*(.08+.22*scale)
        rows.append((p+edge, p+fold, p-edge, p-fold*.41))
    m.loft(slot, rows)


def frond(m, index):
    # Le fronde più vecchie scendono oltre l'orlo. Le giovani al centro restano quasi erette.
    tier = 0 if index < 6 else (1 if index < 11 else 2)
    a = tau*index/(6-tier) + tier*.46 + .09*sin(index*3.1)
    radial = Vector((cos(a), sin(a), 0))
    across = UP.cross(radial)
    reach = (32, 26, 13)[tier] + 1.8*cos(4.5*index)
    rise = (3, 29, 65)[tier] + 4.2*cos(3.2*index)
    sweep = (37, 36, 20)[tier] + 4*sin(4*index)
    curve = 2.8*sin(index*1.41)

    def center(t):
        return (radial*((6-2*tier)+reach*(1-cos(t*pi/2))) +
                UP*(61.8+rise*t+sweep*sin(pi*t)) + across*(curve*sin(4*t)))

    m.tube("MI_Stelo", [(*center(i/16), .46-.019*i) for i in range(17)], 6)
    slot = (("MI_Lamina", "MI_Foglia"), ("MI_Foglia", "MI_Lamina"),
            ("MI_Germoglio", "MI_Foglia"))[tier][index % 2]
    count = (10, 11, 9)[tier]
    for j in range(count):
        for side in (-1, 1):
            t = .16+.79*(j+.21*side)/(count-1)
            tangent = (center(t+.01)-center(t-.01)).normalized()
            u = tangent.cross(across).cross(tangent).normalized()*side
            swing = .55+.41*t+.15*sin(index+j)
            length = (5+7.7*sin(pi*t))*(1-.09*tier)
            pinna(m, slot, center(t), (u+tangent*swing).normalized(),
                  (tangent-u*swing).normalized(), length, 1.23+1.11*sin(t*pi), 1.8*side)
    tangent = (center(1)-center(.99)).normalized()
    pinna(m, slot, center(.968), tangent, across, 6.3, 1.43, .81)


def build(name):
    m = Model()
    planter(m, name)
    for i in range(14):
        frond(m, i)
    # Due pastorali in apertura, con l'apice ancora arricciato.
    for sign, height in ((1, 134), (-1, 119)):
        path = [(sign*x, sign*1.8, z, .47) for x, z in ((1, 62), (2, 83), (1, 99), (5, height-8))]
        for i in range(25):
            a = pi-i*tau/17
            r = 4.34-.14*i
            path.append((sign*(9+r*cos(a)), sign*1.8, height+r*sin(a), .49+.013*i))
        m.tube("MI_Germoglio", path, 7)
    return m.finish(name, 22000)


if __name__ == "__main__":
    export_static(__file__, build)
