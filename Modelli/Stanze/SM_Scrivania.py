"""Banco da 150 cm in legno, spalle rientrate, passacavi e luce indiretta sotto il piano."""

import sys
from math import cos, sin, tau, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def inlay(m, slot, x, y, width, depth, radius, stroke):
    # Un filetto incassato a filo, con la stessa curvatura del bordo del piano.
    rings = []
    for inset, z in ((0, 74.93), (0, 75.03), (stroke, 75.03), (stroke, 74.93)):
        ring = []
        for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for step in range(5):
                angle = tau*(i+step/4)/4
                ring.append((x+sx*(width/2-radius)+(radius-inset)*cos(angle),
                             y+sy*(depth/2-radius)+(radius-inset)*sin(angle), z))
        rings.append(ring)
    m.loft(slot, rings, False, closed=True)


def lead(m, slot, points, radius):
    """Interpola il cavo mantenendo fisse le spine."""
    path = []
    for i, (b, c) in enumerate(zip(points, points[1:])):
        a = points[max(0, i-1)]
        d = points[min(len(points)-1, i+2)]
        for k in range(5):
            t = k/5
            coords = []
            for p, q, r, s in zip(a, b, c, d):
                v = q+.5*t*((r-p)+t*((2*p-5*q+4*r-s)+t*(3*q-3*r+s-p)))
                coords.append(min(max(q, r)+.21, max(min(q, r)-.21, v)))
            if 40 <= coords[0] <= 74 and coords[1] < -22:
                coords[2] = max(coords[2], 75+radius)
            path.append((*coords, radius))
    path.append((*points[-1], radius))
    m.tube(slot, path, 12)


def interface(m, wood, dark, brass):
    """Interfaccia da banco con due strumenti a lancetta e una manopola graduata."""
    face = (90, 0, 0)
    steel, rubber = "MI_Alluminio", "MI_Tela"
    for x in (39, 61):
        for y in (-18, -5):
            m.rod(rubber, (x, y, 75), (x, y, 75.69), 1.15, 24)
    m.box(dark, (50, -11.5, 80), (27, 8.8, 18.8), 1.07, .29, 6, face)
    for x in (36.67, 63.33):
        m.box(wood, (x, -11.5, 80), (1.63, 19.5, 9.19), .52, .31, 5)
        for y in (-18, -5):
            m.rod(brass, (x, y, 84.54), (x, y, 84.65), .32, 16)
            m.rod(dark, (x, y, 84.63), (x, y, 84.68), .13, 6)
    m.box(steel, (50, -20.98, 80), (25.1, 8, .36), .7, .12, 4, face)
    m.box(rubber, (50, -6.9, 84.4), (21.5, 6.93, .26), .89, .11, 5)
    for i in range(19):
        m.box(dark, (41+.98*i, -6.9, 84.67), (.51, 6.44, .44), .25, .16, 3)
    # Cornice superiore con viti e firma a onda sonora.
    for x in (38.71, 61.29):
        for y in (-18.46, -4.18):
            m.rod(steel, (x, y, 84.35), (x, y, 84.53), .36, 16)
            m.rod(rubber, (x, y, 84.5), (x, y, 84.56), .21, 6)
    m.box(rubber, (50, -15.36, 84.41), (12.17, 5.26, .26), .76, .11, 5)
    for i, size in enumerate((.81, 1.94, 3.64, 1.78, 2.92, 3.42, 1.47, 2.25, 1.19)):
        m.box(brass, (50+(i-4)*1.12, -15.36, 84.57), (.62, size, .22), .29, .094, 3)
    for index, x in enumerate((41.65, 49.5)):
        m.box(dark, (x, -21.31, 81.11), (7.5, 4.99, .61), .49, .15, 6, face)
        m.box("MI_Opale", (x, -21.63, 81.11), (6.88, 4.23, .15), .36, steps=5, rotation=face)
        for i in range(-10, 11):
            a = i*.076
            length = .62 if i % 5 == 0 else .28
            def point(r):
                return (x+sin(a)*r, -21.74, 78.72+cos(a)*r)
            m.rod("MI_InOnda" if i > 6 else dark, point(4.05-length), point(4.05), .046, 6)
        a = (-.19, .32)[index]
        m.rod(rubber, (x, -21.84, 79.05), (x+3.32*sin(a), -21.84, 79.05+3.32*cos(a)), .056, 8)
        m.box(dark, (x, -21.83, 79.19), (1.96, .55, .28), .26, steps=4, rotation=face)
        for sx in (-1, 1):
            for sz in (-1, 1):
                m.rod(brass, (x+sx*3.47, -21.56, 81.11+sz*2.18),
                      (x+sx*3.47, -21.72, 81.11+sz*2.18), .15, 12)
    for i in range(7):
        x = 43.3+i*1.52
        m.box(dark, (x, -21.24, 77.29), (1.22, 1.21, .3), .16, .08, 3, face)
        m.box("MI_Opale" if i in (0, 2, 6) else rubber, (x, -21.43, 77.32), (.88, .78, .35),
              .13, .07, 3, (87 if i in (0, 2, 6) else 98, 0, 0))
    for i in range(-12, 13):
        a = i*.192
        def mark(r):
            return (57.78+r*sin(a), -21.19, 80+r*cos(a))
        m.rod(rubber, mark(3.43 if i % 3 else 3.19), mark(3.68), .05, 6)
    m.tube(dark, [(57.78, y, 80, r) for y, r in (
        (-21.1, 3), (-21.34, 3.06), (-21.46, 2.98), (-21.51, 2.79))], 64)
    m.tube(brass, [(57.78, y, 80, r) for y, r in (
        (-21.4, 2.58), (-21.68, 2.76), (-22.94, 2.76), (-23.09, 2.62))], 64)
    for i in range(52):
        a = i*tau/52
        x, z = 57.78+2.76*sin(a), 80+2.76*cos(a)
        m.rod(brass, (x, -21.73, z), (x, -22.9, z), .062, 6)
    m.rod(rubber, (56.1, -23.11, 81.77), (56.87, -23.11, 80.97), .094, 8)
    m.collar(steel, (57.78, -23.08, 80), (0, 1, 0), 2.59, 2.4, .14, 48)
    # Cavo di segnale tra interfaccia e passacavi. Il tratto finale si infila nel tappo.
    lead(m, rubber, ((42, -2.35, 78), (41, .5, 77.5), (37, 3, 76), (35.8, 7, 75.34),
                     (36, 16, 75.31), (36.5, 23, 75.36), (38, 27, 76.34), (40, 28, 76.77),
                     (41.7, 29, 76.16), (42, 29.1, 75.1)), .29)


def headphones(m, dark, brass):
    # Gancio fissato al montante. Archetto con imbottitura e molle esterne.
    rubber, teal = "MI_Tela", "MI_Petrolio"
    m.box(dark, (74, -9, 62.7), (15.8, 3, 1.7), 1.2, .38, 5)
    m.rod(brass, (81.35, -9, 62.2), (81.35, -9, 64.5), .68, 24)
    for x, radius, depth, slot in ((78, 10.1, 1.2, teal), (76.8, 11.27, .23, brass),
                                   (79.2, 11.27, .23, brass)):
        start = len(m.vertices)
        m.tube(slot, [(x, -9+radius*cos(i*pi/40), 54.59+radius*sin(i*pi/40), depth)
                      for i in range(41)], 16)
        if slot == teal:
            for v in m.vertices[start:]:
                v.x = x+(v.x-x)*1.43
    for side in (-1, 1):
        y = -9+10.1*side
        m.box(dark, (78, y, 54.5), (3.4, 2.83, 3.8), .71, .37, 5)
        m.rod(brass, (78, y, 52.75), (78, y, 48.51), .57, 16)
        m.tube(dark, [(78, -9+d*side, 48, r) for d, r in
                      ((6.1, 4.36), (7.9, 4.62), (9.63, 4.51), (10.46, 4.09), (10.89, 3.8))], 48)
        m.collar(brass, (78, -9+side*9.39, 48), (0, 1, 0), 4.65, 4.31, .49, 48)
        m.rod(teal, (78, -9+side*10.83, 48), (78, -9+side*10.99, 48), 3.51, 40)
        m.collar(brass, (78, -9+side*10.93, 48), (0, 1, 0), 3.46, 3.25, .27, 40)
        for i, h in enumerate((1.09, 2.36, 3.48, 1.83, 2.89, 1.72, 1.11)):
            m.box(brass, (78+.64*(i-3), -9+side*11.04, 48), (.29, h, .19),
                  .13, .068, 3, (90, 0, 0))
        m.loft(rubber, [[(78+r*cos(i*tau/48), -9+d*side, 48+r*sin(i*tau/48)*1.14)
                         for i in range(48)] for r, d in
                        ((4.11, 6.9), (4.59, 6.11), (4.57, 4.81), (4.02, 4.16),
                         (2.99, 4.09), (2.37, 4.71), (2.36, 6.71))][::side], closed=True)
    # Cavo con lasco, dal jack frontale alla coppa anteriore.
    m.collar(dark, (40.24, -21.37, 77.27), (0, 1, 0), .88, .53, .59, 6)
    m.rod(brass, (40.24, -21, 77.27), (40.24, -23.5, 77.27), .62, 18)
    m.tube(dark, [(40.24, y, 77.27, r) for y, r in (
        (-22.24, .69), (-23.56, .69), (-23.98, .46), (-24.29, .36))], 18)
    for i in range(3):
        m.collar(brass, (40.24, -22.54-.37*i, 77.27), (0, 1, 0), .73, .67, .16, 16)
    lead(m, rubber, ((40.24, -24.21, 77.27), (40.5, -26, 76.8), (42, -28, 75.6),
                     (45, -29, 75.25), (55, -29.8, 75.27), (68, -28, 75.32),
                     (73, -27, 75.59), (75, -26.6, 75.23), (76, -26, 74),
                     (76.8, -25, 68), (77, -25, 46), (77, -24.4, 39),
                     (77, -23, 36), (77, -21, 35.5), (77, -19, 36.3),
                     (77.8, -17.5, 38.6), (78, -17.5, 44)), .23)


def build(name):
    m = Model()
    wood, dark, brass = "MI_Legno", "MI_Metallo", "MI_Ottone"
    # La costa continua da 4 cm lascia il fianco sinistro libero per il morsetto.
    m.box(wood, (0, 0, 73), (150, 74, 4), 3.25, .92, 5)
    inlay(m, brass, 0, 0, 146, 70, 2.8, .23)
    # Sottile costa scura a sbalzo e grembiule rastremato con presa per il cassetto.
    m.box(dark, (0, 0, 71.9), (150.06, 74.06, .42), 3.27, steps=5)
    m.box(wood, (-41.5, -12, 65.6), (39, 43, 9.84), 1.25, .55)
    m.box(dark, (-41.5, -33.58, 65.6), (38.72, 9.44, .68), 1.2, rotation=(90, 0, 0))
    m.box(wood, (-41.5, -34, 65.6), (38, 8.82, .76), .96, rotation=(90, 0, 0))
    for x in (-48, -35):
        m.rod(brass, (x, -34.2, 66.3), (x, -36.74, 66.3), .55, 24)
        m.rod(dark, (x, -34.25, 66.3), (x, -34.6, 66.3), .92, 24)
    m.tube(brass, [(x, -36.39, 66.3, r) for x, r in
                   ((-49, .54), (-48.85, .68), (-34.15, .68), (-34, .54))], 32)
    for i in range(36):
        x = -46.75+.3*i
        m.collar(dark, (x, -36.39, 66.3), (1, 0, 0), .699, .64, .074, 20)
    m.box(dark, (0, 0, 70.7), (134, 65, .68), 2.26, .21, 3)
    # Canalina a labbro aperto verso l'alto, coperta verso la seduta.
    m.box(dark, (0, 29.5, 62.4), (123, 8, 1.15), 1.4)
    m.box(dark, (0, 32.92, 65.2), (123, 1.16, 5.7), .51)
    m.box("MI_LED", (0, 33.53, 65.6), (114, 1.64, .31), .73, rotation=(90, 0, 0))
    m.box(wood, (0, 25.6, 58.2), (123, 2.4, 25.12), 1.04, .43)
    m.box(dark, (0, 25.6, 46.25), (123, 2.58, .48), .91)
    for side in (-1, 1):
        x = side*64
        # Piedini sotto le spalle, montanti con un sottile filetto in ottone.
        m.box(dark, (x, 0, 2.43), (6.2, 64, 3.34), 1.85, .62)
        m.box(dark, (x, 0, 37.4), (2.9, 56, 67), 1.2, .5)
        for i in range(16):
            m.box(wood, (x, (i-7.5)*3.2, 37.4), (4.72, 2.86, 66.5), .86, .34, 4)
        for y in (-29, 29):
            m.box(dark, (x, y, .49), (5.52, 5.7, .98), 2)
            m.box(dark, (x, y, 37.1), (6, 6, 66.9), 1.54, .63)
            m.box(brass, (x, y, 5.35), (6.16, 6.16, .86), 1.55, .19)
            m.box(dark, (x, y, 68.7), (6.35, 6.35, 3.62), 1.61, .35)
            for h in (9.5, 68.8):
                m.rod(brass, (x+2.9*side, y, h), (x+3.26*side, y, h), .62, 10)
        # Tappo a fessura sul passacavi.
        gx = .68*x
        m.collar(dark, (gx, 28, 75.15), (0, 0, 1), 4.2, 3.45, .55, 20)
        m.collar(brass, (gx, 28, 75.23), (0, 0, 1), 4.31, 4.09, .23, 16)
        m.rod(dark, (gx, 28, 75), (gx, 28, 75.16), 3.5, 24)
        m.box(brass, (gx, 28, 75.18), (4.6, .76, .13), .34)
        m.collision((x, 0, 35.5), (6, 64, 71))
    m.collision((0, 0, 73), (150, 74, 4))
    interface(m, wood, dark, brass)
    headphones(m, dark, brass)
    return m.finish(name, 65000)


if __name__ == "__main__":
    export_static(__file__, build)
