"""Conca. Poltrona a pozzetto, scocca a ventaglio e piedini in noce."""
import sys
from math import cos, sin, tau, pi, exp, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comune import Model, export_static
from salotto import NUT, WOOD, DARK, BRASS, TEAL, HONEY, BONE
from salotto import leg, wire, scatter, cushion, rotate


def cradle(m):
    # Traverse che proseguono nei quattro piedi divaricati.
    for s in (-1, 1):
        m.box(NUT, (s*21, 0, 17.44), (6.48, 57, 8), 3.08, 1.91)
        m.box(DARK, (0, s*14, 17.74), (53, 5.84, 5.6), 2.71, 1.71)
        for t in (-1, 1):
            leg(m, s*29.84, t*29.16, -s*8.83, -t*7.54, 15.26, 3.71)
            m.tube(BRASS, [(s*23, t*21, 17.41, 1.72),
                           (s*24.46, t*21, 17.41, 1.56),
                           (s*24.66, t*21, 17.41, 1.21)], 16)

    # La fascia centrale si allarga verso gli angoli anteriori.
    for mat, shape in ((NUT, ((18.33, 33), (19.8, 39), (21.71, 41),
                             (24.41, 42), (25.81, 41.67))),
                       (WOOD, ((23.08, 41.67), (23.94, 41.97))),
                       (TEAL, ((24.81, 41.61), (26.11, 42.24),
                               (28.14, 42.16), (31.22, 38.41)))):
        rows = []
        for z, w in shape:
            row = []
            for j in range(72):
                c, a = cos(tau*j/72), sin(tau*j/72)
                f = (abs(a)**2.4+abs(c)**2.4)**(-1/2.4)
                row.append((w*f*c, -1.61+.982*w*f*a, z))
            rows.append(row)
        m.loft(mat, rows)


def shell(m):
    # Facce interne più piene al centro dei nove spicchi. Lungo il fianco
    # la generatrice si abbassa per accogliere il gomito.
    cuts = [(1, 0, .98), (.75, 0, 1.01), (.48, .07, 1.03), (.16, .21, 1),
            (.045, .19, .79), (0, .11, .38), (0, 0, 0), (.07, 0, 0),
            (.89, 0, 0), (.99, 0, .03), (1.09, 0, .21), (1.13, 0, .54),
            (1.13, 0, .73), (1.11, 0, .89)]
    def shape(t, q, trim=0):
        a = -.63+(pi+1.26)*t
        c, s = -cos(a), -sin(a)
        crown = (cos((t-.5)*pi))**2.25
        height = 37.84 + 32.31*crown - 2.31*sin(4*pi*t)**2
        outer, wave, slope = q
        depth = exp(-((t*9+.5)%1-.5)**2/.0064)
        width = sqrt(max(.01, 1-max(0, 1-min(t, 1-t)*23.1)**2))
        r = (38.19 + width*(outer-.5)*16 + 6.61*slope*crown
             + wave*(depth*15.51-5.31)+trim)
        z = 25.11+height*(.45+(slope-.45)*width)-depth*wave*4.11
        return r*c, -1.67+.893*r*s, z

    rows = []
    for i in range(217):
        rows.append([shape(i/216, pt) for pt in cuts])
    m.loft(TEAL, [r[::-1] for r in rows])
    for i in (1, 4, 12):
        wire(m, TEAL, [r[i] for r in rows], .41)
    # Piping e cucitura ribattuta lungo la costa esterna.
    wire(m, TEAL, [shape(i/144, (1.13, 0, .36)) for i in range(145)], .31)
    for i in range(1, 9):
        line = [shape(i/9, (o, 0, h), .19)
                for o, h in ((1.09, .21), (1.13, .54), (1.13, .73), (1.11, .89), (1, .98))]
        wire(m, TEAL, line, .27)
        for j in range(12):
            t0, t1 = .38+j*.048, .4+j*.048
            wire(m, TEAL, [shape(i/9+.0019, (1.13-.044*max(0, (a-.75)/.19), 0, a), .15)
                           for a in (t0, t1)], .123, 5)

    # Fascia esterna in noce multistrato, avvitata anche sotto i braccioli.
    sections = []
    for i in range(129):
        t = .019+.962*i/128
        h = .14+.23*(1-sin(pi*t)**2)
        pieces = ((1.036, 0), (.88, -.036), (.81, -.038), (.82, -.12), (1, -.12),
                  (1.019, -.091), (1.12, .04), (1.156, h*.71), (1.15, h), (1.12, h+.021))
        sections.append([shape(t, (a, 0, b)) for a, b in pieces])
    m.loft(NUT, [r[::-1] for r in sections])
    wire(m, WOOD, [row[7] for row in sections], .29)
    for t in (.064, .224, .5, .776, .936):
        p = shape(t, (1.156, 0, .121))
        u = shape(t, (1.079, 0, .121))
        q = shape(t, (1.19, 0, .121))
        m.tube(BRASS, [(*u, 1.47), (*p, 1.56), (*q, 1.14)], 18)
        wire(m, DARK, [(q[0], q[1], q[2]-.71), (q[0], q[1], q[2]+.71)], .14)


    # Plaid di lana ripiegato sul bracciolo. I fili annodati partono
    # dall'orlo, le righe sono cambi di trama sulla stessa superficie.
    fold = [(-.22, .45, -1, 0), (-.18, .64, -1, 0), (-.105, .78, -1, 0),
            (-.033, .895, -.94, .36), (.061, .962, -.87, .56),
            (.204, 1.019, -.71, .71), (.35, 1.047, -.51, .85),
            (.522, 1.057, -.22, .99), (.7, 1.049, .28, .96), (.94, 1.027, .46, .88),
            (1.087, .996, .71, .71), (1.155, .954, .91, .44), (1.201, .88, 1, .16),
            (1.212, .79, 1, .06), (1.206, .68, 1, 0), (1.213, .52, 1, -.08),
            (1.249, .41, 1, -.1), (1.29, .31, 1, -.11), (1.321, .23, 1, -.11),
            (1.32, .19, 1, -.12), (1.315, .158, 1, -.06), (1.31, .12, 1, .06),
            (1.307, .096, 1, .09), (1.29, .044, 1, .12)]
    rows = []
    for k, (u, h, nx, nz) in enumerate(fold):
        line = []
        for j in range(49):
            a = j/48
            t = .058+.144*a+.006*sin(.35*k+4*a)
            wave = .59*sin(27*a+.17*k)+.43*sin(17*a+.66*cos(.21*k))+.16*cos(45*a)
            x, y, z = shape(t, (u, 0, h), nx*(.92+wave))
            theta = -.63+(pi+1.26)*t
            z += nz*(.92+wave)+.06*k*(sin(4.1*a)-.41)
            line.append(((x, y, z),
                         (x+.86*nx*cos(theta), y+.86*nx*sin(theta), z-.86*nz)))
        rows.append([p for p, q in line]+[q for p, q in reversed(line)])
    start = len(m.faces)
    start_vertex = len(m.vertices)
    m.loft(BONE, [r[::-1] for r in rows])
    # Chiusura puntuale dell'orlo, la piega non è complanare.
    del m.faces[-2:]
    del m.surface[-2:]
    for k in (0, len(rows)-1):
        a = start_vertex+98*k
        for j in range(48):
            quad = (a+j, a+j+1, a+96-j, a+97-j)
            m.face(quad if k else quad[::-1], BONE)
    for k in (3, 18, 19, 21):
        for j in range(98):
            m.surface[start+98*k+j] = (HONEY, True)
    for j in (0, 48):
        wire(m, BONE, [r[j] for r in rows], .28)
    for j in range(0, 49, 2):
        x, y, z = rows[-1][j]
        end = z-4.77-.54*sin(j)
        m.tube(BONE, [(x, y, z+.21, .29), (x, y+.11, z-.78, .43),
                      (x-.14, y, z-1.11, .26)], 9)
        for s in (-1, 1):
            m.tube(BONE, [(x-.14, y, z-1.01, .19), (x-.16, y+.24*s, z-2.46, .23),
                          (x+.36*cos(j), y+.46*s, end, .24)], 7)


def build(name):
    m = Model()
    cradle(m)
    shell(m)
    def seat(u, v, h):
        return u*(1.025+.047*v/32), 8.31+v, 37.14+h+.063*v+.0027*u*u

    cushion(m, TEAL, seat, 34.21, 33.44, 9.46, n=96, power=2.77,
            buttons=((-14, -4), (14, -4)), pull=2.11)
    scatter(m, HONEY, HONEY, 3.11, -18.51, 62.24, 45, 37, 8, 6, 2.12)
    rotate(m, 0, angle=-107)
    return m.finish(name, 65000)


if __name__ == "__main__":
    export_static(__file__, build)
