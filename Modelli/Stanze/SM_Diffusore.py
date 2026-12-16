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


def cabinet(m):
    """I filetti d'ottone sono parte della cassa. Il legno si interrompe
    sotto di loro anche sui quattro raccordi arrotondati."""
    rings = []
    for y,r in ((8.9,.9),(8.766,1.2),(8.48,1.32),
                (7.81,1.32),(7.52,1.32),(7.31,1.32),(7.17,1.32),
                (-6.01,1.32),(-6.19,1.32),(-6.43,1.32),(-6.79,1.32),
                (-7.26,1.32),(-7.546,1.2),(-7.68,.9)):
        ring = []
        for i,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for j in range(9):
                a = tau*(i+j/8)/4
                ring.append((sx*7.68+r*cos(a), y, 16.05+sz*13.63+r*sin(a)))
        rings.append(ring)
    start = len(m.faces)
    m.loft(WOOD,rings)
    for band,slot in ((3,BRASS),(5,CONE),(7,CONE),(9,BRASS)):
        for i in range(len(ring)):
            m.surface[start+band*len(ring)+i] = (slot, True)


def build(name):
    m = Model()
    # Cassa di legno, guarnizione e quattro piedini antivibrazione.
    cabinet(m)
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
    # Regolazione fine a sinistra dello sfiato. L'indice resta sotto il
    # profilo della sospensione in gomma del cono più grande.
    m.collar("MI_Alluminio", (-6.71, -7.96, 3.89), (0,1,0), .71, .58, .26, 32)
    m.rod(RIM, (-6.71,-7.83,3.89), (-6.71,-8.51,3.89), .58, 28)
    m.rod(BRASS, (-6.71,-8.53,4.01), (-6.71,-8.53,4.4), .059, 7)
    for i in range(-4, 5):
        x, h = sin(i*.51), cos(i*.51)
        m.rod("MI_Alluminio", (-6.71+.81*x,-7.89,3.89+.81*h),
              (-6.71+1.02*x,-7.89,3.89+1.02*h), .041, 6)
    # Connettori posteriori a filo, dissipatore e sigilli delle viti.
    m.box(RIM, (0, 8.85, 10.1), (10.4, 12.5, .18), .59, steps=5, rotation=FRONT)
    for x,r in ((-2.12,1.66),(2.12,1.04)):
        m.collar("MI_Alluminio", (x,8.955,8), (0,1,0), r, r-.21, .09, 32)
        m.rod(CONE, (x,8.89,8), (x,8.967,8), r-.18, 32)
    for i in range(3):
        t = i*tau/3
        m.collar(BRASS, (-2.12+.78*sin(t),8.979,8+.78*cos(t)), (0,1,0), .27,.152,.04,12)
    m.collar(BRASS, (2.12,8.978,8), (0,1,0), .65,.35,.04,6)
    for i in range(-5,6):
        m.box(CONE, (i*.665,8.962,13.07), (.381,3.48,.074), .18, steps=3, rotation=FRONT)
    for x in (-4.42,4.42):
        for z in (4.71,15.49):
            m.rod("MI_Alluminio", (x,8.92,z), (x,8.987,z), .29,16)
            m.rod(CONE, (x,8.976,z), (x,9,z), .15,6)
    m.collision((0, 0, 15.5), (18, 18, 31))
    return m.finish(name, 65000)


if __name__ == "__main__":
    export_static(__file__, build)
