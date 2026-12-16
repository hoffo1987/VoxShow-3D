"""Microfono a condensatore su braccio doppio, con sospensione elastica e filtro antipop."""

import sys
from math import atan2, cos, degrees, hypot, sin, sqrt, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def pop_filter(m, dark, gold, steel):
    # La rete lascia leggere la capsula in controluce, anche di tre quarti.
    # Le due famiglie di fili passano su piani distinti. I capi entrano nel cerchio.
    m.collar(dark, (-30, -10, 86), (0, 1, 0), 6.8, 6.17, 1, 80)
    m.collar(gold, (-30, -10, 86), (0, 1, 0), 6.86, 6.72, .18, 80)
    for sign in (-1, 1):
        m.collar(dark, (-30, -10+sign*.51, 86), (0, 1, 0), 6.69, 6.31, .12, 80)
        for i in range(-19, 20):
            offset = i*.325
            half = sqrt(6.36**2 - offset**2)
            a, b = (offset-half)/sqrt(2), (offset+half)/sqrt(2)
            y = -10 + .042*sign
            m.rod(dark, (-30+a, y, 86+sign*b), (-30+b, y, 86+sign*a), .041, 6)
    m.rod(steel, (-30, -10, 78.9), (-30, -10, 79.75), .66, 24)
    m.rod(gold, (-30, -10, 78.74), (-30, -10, 78.97), .68, 24)
    # L'insegna in basso porta la stessa onda del leggio.
    m.box(dark, (-30, -10.52, 79.82), (3.2, 1.24, .38), .51, .12, 5, (90, 0, 0))
    for i, size in enumerate((.21, .46, .74, .39, .87, .54, .23)):
        m.box(gold, (-30+(i-3)*.29, -10.72, 79.82), (.14, size, .08), .06, 0, 3, (90, 0, 0))


def grille(m, dark, gold, steel):
    # Fondo in schiuma e testata a cupola. Due famiglie di fili elicoidali
    # disegnano i rombi e si stringono sulla sommità sotto la calotta.
    profile = ((83.63, 2.45), (84, 2.57), (91.6, 2.57), (92.14, 2.5),
               (92.65, 2.29), (93.03, 1.9), (93.38, 1.14), (93.56, .64))
    m.tube(dark, [(-30, 0, z, r) for z, r in profile], 48)
    for sign in (-1, 1):
        for wire in range(36):
            path = []
            for step in range(37):
                angle = tau*(wire + sign*step*.5)/36
                bend = max(step-30, 0)*.195
                radius = 2.81 + .045*sign - 1.94*(1-cos(bend))
                z = 83.72 + min(step, 30)*.26 + 1.94*sin(bend)
                path.append((-30+radius*cos(angle), radius*sin(angle), z, .045))
            m.tube(steel, path, 6)
    m.tube(dark, [(-30, 0, z, r) for z, r in (
        (93.11, 1.94), (93.27, 1.94), (93.51, 1.63), (93.73, 1.12), (93.82, .56))], 40)
    m.rod(gold, (-30, 0, 93.75), (-30, 0, 93.87), .63, 36)
    # Archetto di protezione in due parti.
    for sign in (-1, 1):
        path = [(-30+sign*2.85, 0, 83.5, .19), (-30+sign*2.85, 0, 91.52, .19)]
        for i in range(1, 9):
            a = i*tau/32
            path.append((-30+sign*(.67+2.18*cos(a)), 0, 91.52+2.18*sin(a), .19))
        m.tube(dark, path, 12)
    m.collar(dark, (-30, 0, 83.64), (0, 0, 1), 2.98, 2.48, .57, 48)
    m.collar(gold, (-30, 0, 83.66), (0, 0, 1), 3.01, 2.95, .18, 48)


def capsule(m, dark, gold, steel):
    # La sospensione incrocia gli elastici intorno al fusto. La presa inferiore
    # è più stretta e termina nel serracavo nero.
    m.collar(dark, (-30, 0, 79), (0, 0, 1), 5.5, 5.02, 1.2, 64)
    m.collar(gold, (-30, 0, 79), (0, 0, 1), 5.54, 5.48, .12, 64)
    for i in range(8):
        a = (i+.5)*tau/8
        x, y = -30+5.23*cos(a), 5.23*sin(a)
        m.rod(steel, (x, y, 78.12), (x, y, 79.88), .22, 12)
        for sign in (-1, 1):
            hook = (x, y, 79+sign*.8)
            m.rod(gold, hook, (x, y, 79+sign*.96), .32, 12)
            for k in (-1, 1):
                b = a+k*tau/16
                m.rod(steel, hook, (-30+2.48*cos(b), 2.48*sin(b), 79+sign*3.1), .095, 8)
    m.tube(dark, [(-30, 0, z, r) for z, r in (
        (70, .83), (71.2, .92), (72.8, 1.03), (73, 2.06), (73.5, 2.4),
        (81.8, 2.4), (83, 2.62), (83.9, 2.62))], 48)
    for z, r in ((72.3, 1.14), (75.74, 2.58), (82, 2.63)):
        m.rod(gold, (-30, 0, z), (-30, 0, z+.36), r, 48)
    for k in range(5):
        m.rod(steel, (-30, 0, 70.34+k*.34), (-30, 0, 70.49+k*.34), 1.01, 24)
    m.rod(gold, (-30, -2.31, 78.8), (-30, -2.54, 78.8), .86, 32)
    m.rod(dark, (-30, -2.51, 78.8), (-30, -2.59, 78.8), .71, 32)
    for sign in (-1, 1):
        m.rod(gold, (-30, -2.6, 78.47), (-30+sign*.36, -2.6, 79.1), .08, 8)
    grille(m, dark, gold, steel)


def linkage(m, dark, steel, gold, x1, z1, x2, z2):
    # Profilati a sezione arrotondata e molla avvolta sul tirante in acciaio.
    length = hypot(x2-x1, z2-z1)
    ux, uz = (x2-x1)/length, (z2-z1)/length
    rotation = (0, -degrees(atan2(uz, ux)), 0)
    center = ((x1+x2)/2, 0, (z1+z2)/2)
    for side in (-1, 1):
        m.box(dark, (center[0], side*1.35, center[2]), (length, 1.6, 2), .58, .36, 4, rotation)
        m.box(gold, (center[0], side*2.14, center[2]), (length-7, .07, .13), .03, 0, 3, rotation)

    def point(t, y=0, offset=1.99):
        return (x1+t*ux-offset*uz, y, z1+t*uz+offset*ux)

    m.rod(steel, point(1), point(length-1), .16, 10)
    for t in (4.4, length-4.4):
        m.rod(gold, point(t-.39), point(t+.39), .57, 20)
    spring = []
    for i in range(337):
        a = tau*i/12
        spring.append((*point(4.72+(length-9.44)*i/336, .41*sin(a), 1.99+.41*cos(a)), .105))
    m.tube(steel, spring, 6)


def cable(m, points, radius):
    # Interpolazione Catmull-Rom fra i punti di ancoraggio del cavo.
    knots = [points[0], *points, points[-1]]
    path = []
    for i in range(len(points)-1):
        for step in range(6):
            t = step/6
            coords = [.5*(2*b + (c-a)*t + (2*a - 5*b + 4*c - d)*t*t + (3*b-a-3*c+d)*t**3)
                      for a, b, c, d in zip(*knots[i:i+4])]
            path.append((*coords, radius))
    path.append((*points[-1], radius))
    m.tube("MI_Metallo", path, 12)


def build(name):
    m = Model()
    dark, gold, steel = "MI_Metallo", "MI_Ottone", "MI_Alluminio"
    # Morsetto da 42 mm sul piano da 40. Il piattello arriva alla faccia inferiore.
    m.box(dark, (30, 0, 1.5), (10, 7, 3), .87, .35, 5)
    m.box(dark, (30, 0, 8.5), (10, 7, 2.6), .87, .35, 5)
    m.box(dark, (26, 0, 5), (2, 7, 6), .48, .23, 4)
    m.rod(steel, (32, 0, .4), (32, 0, 3.2), 1.33, 28)
    m.rod(gold, (24.63, 0, 4.94), (25.1, 0, 4.94), 1.14, 28)
    m.rod(dark, (24.23, 0, 4.94), (24.65, 0, 4.94), .72, 6)
    m.tube(dark, [(30, 0, 9.5, 2.57), (30, 0, 13, 2.57),
                  (30, 0, 13.8, 1.52), (30, 0, 46, 1.52)], 40)
    m.rod(gold, (30, 0, 11.6), (30, 0, 12.35), 2.64, 40)
    for h in (14.3, 14.8, 15.3, 42):
        m.rod(steel, (30, 0, h), (30, 0, h+.16), 1.61, 32)
    for x, z in ((30, 46), (14, 85), (-25, 72)):
        m.tube(dark, [(x, y, z, r) for y, r in (
            (-2.32, 2.35), (-2.23, 2.55), (-1.99, 2.64),
            (1.99, 2.64), (2.23, 2.55), (2.32, 2.35))], 40)
        for side in (-1, 1):
            m.collar(gold, (x, 2.41*side, z), (0, 1, 0), 1.89, 1.57, .27, 40)
            m.rod(dark, (x, 2.26*side, z), (x, 2.59*side, z), 1.51, 36)
            m.collar(steel, (x, 2.68*side, z), (0, 1, 0), .86, .46, .28, 6)
    linkage(m, dark, steel, gold, 30, 46, 14, 85)
    linkage(m, dark, steel, gold, 14, 85, -25, 72)
    # Il cavo passa dietro i bracci e scende sotto la capsula con un'ansa libera.
    cable(m, [(30, 1, 11.7), (30, 1.95, 14), (30, 2, 39),
              (29.6, 3, 45), (18.6, 2.5, 72), (12, 3, 78),
              (5, 2.5, 81.93), (-17, 2.5, 74.6), (-23, 3, 71), (-25, 2, 68),
              (-28, 1, 67), (-30, .5, 68), (-30, 0, 71)], .32)
    m.rod(dark, (-25, 0, 72), (-25, 0, 79), 1, 24)
    capsule(m, dark, gold, steel)
    cable(m, [(-25, -2.6, 72), (-25.3, -5, 72), (-29, -9, 75), (-30, -10, 77.8),
              (-30, -10, 79.6)], .4)
    pop_filter(m, dark, gold, steel)
    for v in m.vertices:
        v.x += .9
        v.y += 2.5
    return m.finish(name, 90000)


if __name__ == "__main__":
    export_static(__file__, build)
