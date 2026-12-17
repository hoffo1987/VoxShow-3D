"""Poltrona di sala. Cuscino sagomato, poggiatesta a rotolo e guscio ventilato."""

import sys
from math import cos, exp, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mathutils import Vector
from comune import Model, export_static


gold, wood, black = "MI_Ottone", "MI_Noce", "MI_Metallo"
velvet, piping = "MI_Petrolio", "MI_Ocra"


def cushion(m):
    # Il piano portante del secchiello resta a 49,68 cm sull'asse, in pendenza verso lo schienale.
    def perimeter(inset, height):
        path = []
        for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for j in range(7):
                a = (i+j/6)*pi/2
                path.append((sx*17 + (9.5-inset)*cos(a), sy*18.5 + (9.5-inset)*sin(a)))
            path.append((0, sy*(28-inset)) if i % 2 == 0 else (sx*(26.5-inset), 0))
        # Solo il bordo posteriore rientra sotto lo schienale, compreso il suo cordoncino.
        return [(x, y-8, height-.062*y+.0021*x*x*(1-inset/8))
                for x, v in path for y in [v-6.6 if v > 0 else v]]

    m.loft(velvet, [perimeter(d, z) for d, z in
                    [(5, 35), (1.3, 36.3), (.15, 39), (0, 42), (.45, 45),
                     (2, 47.5), (5, 49.1), (8, 49.68)]])
    # Triangolazione radiale dei due piani per non creare triangoli piatti sui lati rettilinei.
    caps = m.faces[-2:]
    del m.faces[-2:], m.surface[-2:]
    for z, rim in zip((35, 49.68), caps):
        center = len(m.vertices)
        m.vertices.append(Vector((0, -8, z)))
        for i, v in enumerate(rim):
            m.face((rim[i-1], v, center), velvet)
    edge = perimeter(.05, 43)
    m.tube(piping, [(*p, .225) for p in edge + edge[:1]], 6)
    # Punti di selliere sotto al bordino.
    for i in range(-10, 11):
        x = i*1.6
        m.rod(piping, (x-.45, -36, 43.5+.0021*(x-.45)**2),
              (x+.45, -36, 43.5+.0021*(x+.45)**2), .085, 4)


def back(x, z):
    return 21+.173*(z-60)-.0068*x*x


def backrest(m):
    # Campionare per angolo sul risvolto mantiene il profilo ellittico sino ai due fianchi.
    def stations(n, edge):
        half = [edge*i/n for i in range(1, n+1)]
        half += [edge+(1-edge)*sin(i*pi/12) for i in range(1, 7)]
        return [-u for u in reversed(half)] + [0.] + half

    def depth(u, edge):
        t = max(0., (abs(u)-edge)/(1-edge))
        return max(.045, (max(0., 1-t*t))**.5)

    def crown(u):
        return 110-3.8*u*u-2.05*u**10-1.95*(1-depth(u, .85))

    def skin(u, z, offset):
        x = u*(26.4+.036*(z-65))
        return x, back(x, z)-6.8+(offset+6.8)*depth(u, .85), z

    def contour(u, z):
        roll = 2.4*exp(-((abs(u)-.83)/.18)**2)
        seam = 1.18*exp(-((abs(u)-.62)/.055)**2)
        d = -13.2-roll-3.1*exp(-((z-60)/10)**2)+seam
        d -= 3.1*exp(-((z-97)/8.)**2)
        return d+1.83*exp(-((z-87)/1.7)**2)

    def front(u, z):
        return skin(u, z, contour(u, z))

    heights = (97, 94, 92, 90, 88, 87, 86, 84, 78, 74, 68, 61, 55, 48, 39)
    rings = []
    cuts = sorted(stations(17, .85)+[-.62, .62])
    for u in cuts:
        top = crown(u)
        d = contour(u, top-4)
        section = [skin(u, z, offset) for z, offset in
                   [(34, -9.6), (34, -4), (36, -1.4), (top-4, -1.4), (top-2.45, -1.72),
                    (top-1.12, -2.67), (top-.3, -4.18), (top, -6.8),
                    (top-.29, d+3.46), (top-1.13, d+1.65), (top-2.44, d+.43),
                    (top-4, d)]]
        section += [front(u, z) for z in heights]
        rings.append(section)
    m.loft(velvet, rings)
    # Il filetto torna ai lati seguendo il centro del raccordo fino alla cerniera.
    m.tube(piping, [(*section[7], .19) for section in rings], 6)
    for side in (-1, 1):
        m.tube(piping, [(*skin(side, z, -6.8), .18) for z in
                        (47, 62, 78, 88, 96, 100, crown(side))], 6)

    # La scocca ha un raggio indipendente dall'imbottitura e un labbro ripiegato all'interno.
    shell = []
    for u in stations(11, .89):
        z = crown(u)-1.7
        x = 28*u
        shell.append([(x, back(x, h)+d*depth(u, .89), h) for h, d in
                      [(32, -1.65), (32, 1.65), (33.4, 3.12), (35, 3.5),
                       (z-3.5, 3.5), (z-2.16, 3.23), (z-1.03, 2.47),
                       (z-.27, 1.34), (z, 0), (z-.27, -1.32), (z-1.03, -2.41),
                       (z-2.16, -3.14), (z-3.5, -3.4), (35, -3.4)]])
    m.loft(wood, shell)
    for side in (-1, 1):
        line = rings[cuts.index(side*.62)][-2:6:-1]
        m.tube(piping, [(*p, .16) for p in line], 6)
        # Impunture brevi appoggiate sul tessuto, interpolate sui segmenti reali della mesh.
        stitches = [front(side*.60, h) for h in reversed(heights[:-1])]
        stitches += [front(side*.60, crown(.60)-4)]
        for a, b in zip(stitches, stitches[1:]):
            n = max(1, round((b[2]-a[2])/1.85))
            for j in range(n):
                def stitch(t):
                    x, y, z = (p+(q-p)*(j+t)/n for p, q in zip(a, b))
                    return x, y-.022, z
                m.rod(piping, stitch(.17), stitch(.75), .078, 4)
        # Giunzione della fodera con il guscio e fissaggi incassati.
        m.tube(black, [(side*x,back(x,z)+3.44,z,.38) for x,z in
                       [(25,44),(25,90),(24,97),(22,100),(17,102),(12,103.1),(6,104),(0,104.1)]],6)
        for z in (50,90):
            y=back(22,z)
            m.rod(black,(side*22,y+3,z),(side*22,y+3.98,z),.87,10)
            m.rod(gold,(side*22,y+3.9,z),(side*22,y+4.05,z),.45,8)
    for i in range(-5,6):
        x=i*2.7
        m.tube(black,[(x,back(x,z)+3.28,z,.52) for z in (48+abs(i)*.45,56,60-abs(i)*.45)],6)

    # Sede invariata per i codici di fila e posto disegnati da Unreal.
    m.box(gold, (0, 27.1, 73), (16, 8.5, 1.8), 1.8, .55, 4, (80, 0, 0))
    m.box(black, (0, 28.1, 73), (14.5, 7.1, .6), 1.3, .22, 4, (80, 0, 0))


def armrest(m, side):
    x = 30.9*side
    # Fianco sagomato, con nervatura e cerniera del sedile ribaltabile.
    m.loft(wood, [[(x+dx, y, z) for dx, y in
                   [(-r+.9, a), (r-.9, a), (r, a+1.5), (r, b-2), (r-1, b),
                    (1-r, b), (-r, b-2), (-r, a+1.5)]]
                  for z, a, b, r in [(14, -9, 15, 3.2), (17, -11, 17, 3.8),
                                     (28, -11, 19, 4.1), (38, -14, 21, 4.2),
                                     (46, -17, 23, 4.15), (54, -21, 25, 4), (60, -23, 26, 4.3)]])
    m.tube(gold, [(side*34.95, y, z, .37) for y, z in
                  [(-19, 57), (-13, 47), (-9, 39), (-5, 32), (1, 28), (8, 29), (16, 37), (20, 52)]], 5)
    m.tube(black, [(side*u, 3, 38, r) for u, r in [(24, 8), (35.2, 8), (35.8, 7.1)]], 16)
    m.collar(gold, (side*35.82, 3, 38), (1, 0, 0), 6.9, 5.85, .3, 16)
    m.rod(gold, (side*35.76, 3, 38), (side*36.2, 3, 38), 2.1, 8)
    for dy in (-4, 4):
        m.rod(gold, (side*35.76, 3+dy, 38), (side*36, 3+dy, 38), .51, 6)

    # Interruzione del piano d'appoggio dietro al vero pozzetto portabicchiere.
    m.box(black, (x, 4.8, 60), (10.4, 44, 5.2), 4.5, 1.6, 2)
    m.box(gold, (x, 4.7, 62.3), (10.6, 44, 1), 4.5, .4, 2)
    # Il cuscinetto è convesso anche sopra. Il cordoncino segue tutto il risvolto.
    def pad(radius, height):
        return [(x+radius*cos(a), y+radius*sin(a), 65+height)
                for y, start in ((20.05, 0), (-10.05, pi))
                for a in (start+j*pi/10 for j in range(11))]

    m.loft(velvet, [pad(r, h) for r, h in
                    [(2.9, -2.9), (4.5, -2.43), (5.15, -1.7), (5.45, 0),
                     (5.22, 1.35), (4.56, 2.18), (3.25, 2.67), (1.6, 2.9)]])
    m.loft(piping, [pad(5.43+.16*cos(j*pi/3), .16*sin(j*pi/3))
                    for j in range(6)], closed=True)
    m.collar(black, (x, -22.3, 60.8), (0, 0, 1), 5.35, 4, 5, 20)
    m.loft(gold, [[(x+r*cos(j*pi/12), -22.3+r*sin(j*pi/12), z) for j in range(24)]
                  for r, z in [(5.28, 62.68), (5.42, 62.84), (5.42, 63.74),
                               (5.31, 64.01), (5.06, 64.12), (4.39, 64.12),
                               (4.17, 64.03), (4.06, 63.78), (4.06, 62.68)]], closed=True)
    m.rod(black, (x, -22.3, 58.2), (x, -22.3, 60.2), 4.36, 20)
    m.collision((x, 0, 54), (10, 54, 22))


def build(name):
    m = Model()
    m.box(black, (0, 3, 1.8), (52, 48, 3.6), 6, 1, 2)
    for x in (-19, 19):
        m.tube(black, [(x, 6, 3, 9), (x, 6, 8, 7), (x, 7, 25, 5), (x, 2, 34, 8)])
        m.rod(gold, (x, 6, 6), (x, 6, 8), 8)
    m.box(wood, (0, -9.9, 34), (51, 46.2, 7), 8, 3, 3)
    cushion(m)
    backrest(m)
    for side in (-1, 1):
        armrest(m, side)
    m.collision((0, -6, 24), (69, 59, 48))
    m.collision((0, 20, 78), (55, 25, 61))
    return m.finish(name, 13500)


if __name__ == "__main__":
    export_static(__file__, build)
