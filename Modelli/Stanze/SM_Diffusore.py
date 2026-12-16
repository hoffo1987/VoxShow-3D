"""Monitor di campo vicino a due vie. Il piano d'appoggio coincide con Z zero."""

import sys
from math import cos, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


WOOD, RIM, CONE, BRASS = "MI_Legno", "MI_Metallo", "MI_Tela", "MI_Ottone"
FRONT = (90, 0, 0)


def radial(m, slot, z, profile):
    """Sezione in raggio e profondità. La membrana è incavata tra bordo e cupola."""
    m.loft(slot, [[(r*cos(tau*i/64), -d, z+r*sin(tau*i/64)) for i in range(64)]
                  for r, d in profile], closed=True)


def driver(m, z, radius):
    def profile(slot, *points):
        radial(m, slot, z, [(r*radius, d) for r, d in points])

    profile(RIM, (1, 7.52), (1, 8.53), (.994, 8.66), (.98, 8.7),
            (.835, 8.7), (.815, 8.61), (.815, 7.52))
    profile(BRASS, (.974, 8.68), (.968, 8.76), (.946, 8.76), (.941, 8.68))
    profile(CONE, (.84, 8.66), (.832, 8.78), (.8, 8.78), (.795, 8.45))
    for i in range(6):
        a = (i+.5)*tau/6
        x, h = .89*radius*cos(a), z+.89*radius*sin(a)
        m.rod("MI_Alluminio", (x, -8.67, h), (x, -8.79, h), .037*radius, 16)
        m.rod(RIM, (x, -8.78, h), (x, -8.83, h), .022*radius, 6)


def port(m):
    """Labbro svasato a stadio, con parete interna e diaframmi arretrati."""
    rings = []
    for r, depth in ((.89, 7.68), (.89, 8.22), (.79, 8.42), (.66, 8.45),
                     (.51, 8.34), (.47, 8.05), (.47, 7.68)):
        ring = []
        for side in (1, -1):
            for i in range(-8, 9):
                angle = tau*i/32
                ring.append((side*(4.47+r*cos(angle)), -depth, 3.48+side*r*sin(angle)))
        rings.append(ring)
    m.loft(RIM, rings, closed=True)
    for i in range(-3, 4):
        m.box(RIM, (i*1.34, -8, 3.48), (.107, .63, 1.29))


def build(name):
    m = Model()
    # Cassa di legno, guarnizione e quattro piedini antivibrazione.
    m.box(WOOD, (0, .61, 16.05), (18, 29.9, 16.58), 1.32, .42, 8, FRONT)
    m.box(BRASS, (0, -7.66, 16.05), (17.58, 29.43, .22), 1.04, .09, 7, FRONT)
    m.box(CONE, (0, -7.72, 16.05), (17.21, 29.04, .3), .96, .14, 7, FRONT)
    for side in (-1, 1):
        # Viti di fissaggio e piccoli listelli che prolungano la gola del tweeter.
        for z in (2.51, 29.59):
            m.rod(RIM, (side*7.42, -7.81, z), (side*7.42, -8.04, z), .39, 20)
            m.rod(BRASS, (side*7.42, -8, z), (side*7.42, -8.08, z), .26, 6)
        for i in range(7):
            width = 2.4-.31*abs(i-3)
            m.box(RIM, (side*6.28, -7.91, 22.42+i*.77), (width, .36, .44), .16, .08, 3, FRONT)
        for end in (-1, 1):
            x, y = 6.15*side, 5.24*end
            m.tube(RIM, [(x, y, h, r) for h, r in ((0, 1.39), (.15, 1.59), (.88, 1.68), (1.2, 1.63))], 32)
            m.collar(BRASS, (x, y, .9), (0, 0, 1), 1.71, 1.46, .22, 32)

    # Grande sospensione in gomma, cono di carta con pieghe concentriche e cupola.
    driver(m, 12.22, 7.51)
    radial(m, RIM, 12.22, ((6.19, 8.08), (6.19, 8.56), (6.02, 8.84), (5.8, 8.98),
                           (5.56, 8.98), (5.21, 8.73), (5.1, 8.38), (5.1, 8.08)))
    folds = []
    for i in range(4):
        r, d = 4.93-.74*i, 8.39-.095*i
        folds.extend(((r, d), (r-.09, d+.05), (r-.19, d-.02)))
    radial(m, "MI_Petrolio", 12.22, [(5.2, 7.92), (5.2, 8.46), *folds, (2.27, 8.04), (2.27, 7.92)])
    radial(m, BRASS, 12.22, ((2.73, 7.97), (2.68, 8.17), (2.46, 8.17), (2.44, 7.97)))
    m.tube(CONE, [(0, -d, 12.22, r) for d, r in
                  ((7.94, 2.45), (8.15, 2.43), (8.37, 2.22), (8.63, 1.84),
                   (8.84, 1.35), (8.94, .8), (8.988, .34))], 64)

    # Guida d'onda del tweeter con griglia di protezione a maglia sottile.
    driver(m, 24.75, 4.05)
    radial(m, RIM, 24.75, ((3.34, 7.72), (3.34, 8.59), (2.97, 8.58),
                           (2.46, 8.48), (1.95, 8.29), (1.65, 8.11), (1.65, 7.72)))
    m.tube(BRASS, [(0, -d, 24.75, r) for d, r in
                   ((7.83, 1.74), (8.18, 1.71), (8.49, 1.4), (8.69, .86), (8.74, .29))], 48)
    for i in range(-10, 11):
        x = i*.188
        w = (2.08**2-x*x)**.5
        for cross in (False, True):
            path = []
            for step in range(-5, 6):
                p = w*step/5
                u, v = (p, x) if cross else (x, p)
                path.append((u, -8.91+.14*(u*u+v*v)-.04*cross, 24.75+v, .027))
            m.tube(RIM, path, 5)

    # Condotto bass-reflex, spia e piastra posteriore.
    port(m)
    m.collar(BRASS, (6.71, -8.02, 3.89), (0, 1, 0), .54, .31, .49, 24)
    m.rod("MI_LED", (6.71, -7.83, 3.89), (6.71, -8.31, 3.89), .32, 20)
    m.box(RIM, (0, 8.91, 10.1), (10.4, 12.5, .18), .59, steps=5, rotation=FRONT)
    m.collision((0, 0, 15.5), (18, 18, 31))
    return m.finish(name, 65000)


if __name__ == "__main__":
    export_static(__file__, build)
