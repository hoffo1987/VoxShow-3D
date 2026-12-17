"""Ficus elastica in una giara d'argilla con una fascia di losanghe smaltate."""

import sys
from math import cos, sin, tau
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


UP = Vector((0, 0, 1))
CLAY, GOLD = "MI_Argilla", "MI_Ottone"
BARK = "MI_Corteccia"


def wheel(m, slot, profile, sides=64):
    m.loft(slot, [[(r*cos(t), r*sin(t), z) for t in (tau*i/sides for i in range(sides))]
                  for z, r in profile])


def pot(m, name):
    wheel(m, "MI_Noce", [(0, 18.5), (.7, 19.7), (3.4, 19.7), (4.4, 17.8), (5.8, 17.42)])
    wheel(m, CLAY, [(5, 16.5), (5.56, 18.2), (7.5, 19.72), (13, 22.42),
                    (20, 24), (25, 24.7), (34, 24.7), (39, 23.86),
                    (43, 21.68), (45.3, 18.62), (46.65, 18.44), (47.16, 19.75),
                    (48.5, 19.75), (49, 19.28), (49, 17.8), (48.41, 17.2), (44, 17.2)])
    for z, r, h in ((2, 19.88, 1.07), (25.5, 24.87, .4), (33.4, 24.87, .4), (48, 19.87, .51)):
        m.collar(GOLD, (0, 0, z), UP, r, r-.58, h, 64)
    # Ogni tessera segue l'arco della giara. Le punte formano una seconda
    # corona di losanghe nel colore naturale della terracotta.
    for i in range(24):
        a = i*tau/24
        for sign in (-1, 1):
            rows = []
            for h, extent in ((0, .117), (1.6, .067), (3.02, .014)):
                rows.append([(r*cos(a+t), r*sin(a+t), 29.45+sign*(3.52-h))
                             for t, r in ((-extent, 24.4), (-extent, 24.94), (0, 24.98),
                                          (extent, 24.94), (extent, 24.4))])
            m.loft("MI_Ceramica" if (i % 3 or sign < 0) else "MI_Smalto",
                   rows if sign < 0 else rows[::-1], False)

    wheel(m, "MI_Terra", [(44.5, 17.5), (46.8, 17.25), (47.44, 8.3)], 32)
    for i in range(22):
        a, radius = 2.4*i, 9.75+5.88*abs(sin(i*3.642))
        m.box(BARK if i % 3 else "MI_Torba", (radius*cos(a), radius*sin(a), 47.15),
              (2.9, 1.46, 1.12), .56, steps=1, rotation=(7, -13, i*41))
    volume = Model()
    wheel(volume, CLAY, [(0, 19.5), (19, 24), (25, 24.8), (34, 24.8), (41, 23), (49, 19.6)], 18)
    volume.finish(f"UCX_{name}_00", 236).data.materials.clear()


def leaf(m, node, angle, elevation, size, seed, shade):
    """Lamina ellittica spessa, piegata sulla costa e chiusa anche sulla punta ricadente."""
    radial = Vector((cos(angle), sin(angle), 0))
    side = UP.cross(radial)
    root = node + radial*3.5 + UP*2.7
    m.tube("MI_Stelo", [(*node, .38), (*(node+radial*1.35+UP*1.61), .31), (*root, .28)], 7)

    def center(t):
        curve = size*t*(elevation + .63 - .85*t)
        return root + radial*(t*size) + side*(1.34*sin(seed)*t*t) + UP*curve

    # L'inclinazione cambia da una pagina all'altra. Il bordo sale e scende
    # mentre la nervatura resta nel mezzo della lamina.
    rings = []
    for t, radius in ((0, .036), (.035, .29), (.1, .52), (.18, .72), (.3, .9),
                      (.44, .99), (.56, 1), (.68, .94), (.8, .77), (.9, .52),
                      (.96, .24), (.985, .081), (1, .009)):
        axis = (center(t+.01)-center(t-.01)).normalized()
        normal = axis.cross(side).normalized()
        lateral = normal.cross(axis)
        tilt = .49*sin(seed+t*.85) + .21*cos(4.5*t+seed)
        width = lateral*cos(tilt) + normal*sin(tilt)
        up = axis.cross(width)
        p = center(t)
        span = size*.296*radius
        row = []
        for x, depth in ((1, 0), (.58, .12), (.034, .16), (0, .29), (-.034, .16),
                         (-.58, .12), (-1, 0), (-.58, -.13), (0, -.26), (.58, -.13)):
            h = depth + span*x*x*(.18+.075*sin(13*t+seed+2*x))
            row.append(p+width*(x*span)+up*h)
        rings.append(row)
    start = len(m.surface)
    m.loft(shade, rings)
    for i in range(len(rings)-2):
        for j in (2, 3):
            m.surface[start+i*10+j] = ("MI_Costa", True)


def branch(m, path, count, angle):
    m.tube(BARK, path, 12)
    points = [Vector(p[:3]) for p in path]
    for i in range(count):
        u = .18 + .79*i/(count-1)
        index = u*(len(points)-1)
        k = int(index)
        node = points[k].lerp(points[k+1], index-k)
        a = angle+i*2.39996
        # I getti in alto sono più corti e alzano il lembo verso la luce.
        height = .08+.64*u**3+.24*sin(i*1.61+angle)
        size = 25.8 + 2.25*cos(3*i+angle) - 6*u**4
        shade = ("MI_Germoglio" if i == count-1 else
                 ("MI_Lamina" if i % 3 != 1 else "MI_Foglia"))
        leaf(m, node, a, height, size, a+u, shade)

    # La stipola rossa protegge il germoglio che sta per aprirsi.
    direction = Vector((cos(angle), sin(angle), 2.7)).normalized()
    m.tube("MI_Sepalo", [(*(points[-1]+direction*t), r) for t, r in
                         ((-.7, .58), (1.5, 1.31), (5.8, 1.12), (9.5, .61), (12.7, .09))], 9)


def build(name):
    m = Model()
    pot(m, name)
    # Un tronco torto, tre biforcazioni e il ramo basso che ricade davanti al collo.
    m.tube(BARK, [(0, 0, 44, 4.12), (-1, .8, 51, 3.13), (-4, 1.6, 62, 2.8),
                  (-3, 1, 74, 2.55), (2, 0, 86, 2.28), (3, .5, 99, 2.02)], 18)
    branch(m, [(2, 0, 86, 2.16), (3, .5, 99, 1.91), (1, 2, 118, 1.61),
               (-2, 1, 136, 1.22), (1, 2, 155, .87), (0, 1, 167, .51)], 12, 1.6)
    branch(m, [(-3, 1, 74, 1.81), (-11, 6, 88, 1.46), (-16, 8, 107, 1.16),
               (-18, 8, 121, .87), (-17, 7, 139, .53)], 9, 2.86)
    branch(m, [(-.6, .53, 80, 1.68), (9, -1, 90, 1.23), (18, 1, 101, .99),
               (20, 4, 118, .81), (18, 6, 129, .53)], 8, .35)
    branch(m, [(-4, 1.6, 62, 1.46), (-5, -9, 71, 1.2), (-4, -15, 85, .87),
               (-2, -17, 104, .52)], 7, -1.14)
    return m.finish(name, 22000)


if __name__ == "__main__":
    export_static(__file__, build)
