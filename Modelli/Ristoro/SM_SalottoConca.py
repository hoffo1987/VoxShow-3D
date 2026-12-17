"""Conca. Poltrona a pozzetto, scocca a ventaglio e piedini in noce."""
import sys
from math import cos, sin, tau, pi, exp, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comune import Model, export_static
from loose import mark
from salotto import NUT, WOOD, DARK, BRASS, TEAL, HONEY, BONE
from salotto import leg, wire, scatter, cushion, rotate, tack, piping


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
            (.067, .224, .908), (.028, .21, .813), (-.041, .226, .67),
            (-.054, .186, .54), (-.039, .16, .43), (.014, .12, .29),
            (0, 0, 0), (.07, 0, 0),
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
             + wave*(depth*17.44-6.19)+trim)
        z = 25.11+height*(.45+(slope-.45)*width)-depth*wave*4.11
        return r*c, -1.67+.893*r*s, z

    rows = []
    for i in range(217):
        rows.append([shape(i/216, pt) for pt in cuts])
    m.loft(TEAL, [r[::-1] for r in rows])
    for i in (1, 7, 16):
        wire(m, TEAL, [r[i] for r in rows], .41)
    tack(m, HONEY, [r[2] for r in rows], .123, .49)
    for i in range(1, 9):
        ridge = [shape(i/9, p, -.18) for p in cuts[2:10]]
        wire(m, TEAL, ridge, .36)
        center = shape(i/9, cuts[6], -1.11)
        start = shape(i/9, cuts[6], .69)
        m.tube(TEAL, [(*start, .74), (*center, 1.21),
                      (*shape(i/9, cuts[6], -1.57), .84)], 16)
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
    for k in range(len(rows)-1):
        for j in range(98):
            c = min(j, 48-j) if j<49 else min(j-49, 97-j)
            warp = c in (3, 6, 7, 14)
            weft = k in (3, 14, 17, 18, 19, 21)
            if warp or weft:
                m.surface[start+98*k+j] = (TEAL if warp and weft or c==3 or k==14 else HONEY, True)
    for k in (16, 20, 23):
        tack(m, HONEY if k==23 else BONE, rows[k][:49], .143, .72)
    for j in (1, 9, 39, 47):
        wire(m, BONE, [r[j] for r in rows], .139, 5)
    for j in (4, 13, 35, 44):
        wire(m, HONEY, [r[j] for r in rows], .146, 5)
    for j in (0, 48):
        wire(m, BONE, [r[j] for r in rows], .28)
    for j in range(0, 49, 2):
        x, y, z = rows[-1][j]
        end = z-5.26-.74*sin(j*.69)
        m.tube(BONE, [(x, y, z+.21, .29), (x, y+.11, z-.78, .43),
                      (x-.14, y, z-1.11, .26)], 9)
        for s in (-1, 0, 1):
            d = s*.34+.17*sin(j)
            m.tube(HONEY if j in (6, 14, 34, 42) else BONE,
                   [(x-.14, y, z-1.01, .19), (x-.16, y+d, z-2.46, .17),
                    (x+.19*cos(j), y+d+.15, z-3.54, .18),
                    (x+.33*cos(j+s), y+d-.23*cos(.9*j), end+.23*s, .16)], 6)
    return start_vertex


def satchel(m):
    # Borsa porta copioni in tela grezza. La cartellina resta fra i manici.
    start = len(m.vertices)
    rows = []
    for z, w, d in ((0, 14.11, 5.94), (.66, 16.34, 6.21), (1.41, 17.11, 6.71),
                    (3.33, 17.41, 6.98), (8, 17.69, 6.64), (13, 17.47, 6.32),
                    (18, 17.14, 5.81), (21.41, 16.93, 5.74), (22.61, 16.71, 5.31),
                    (22.53, 16.29, 4.93), (19.94, 16.19, 4.31)):
        row = []
        for i in range(64):
            c, s = cos(tau*i/64), sin(tau*i/64)
            q = (abs(c)**6+abs(s)**6)**(-1/6)
            x, y = q*w*c, q*d*s
            y += sin(z*.28+.64*x)*.28*sin(z*.128)
            row.append((x, y-.1*z, z-.97*s*s*sin(z*.061)))
        rows.append(row)
    shell_start = len(m.faces)
    m.loft(BONE, rows)
    piping(m, TEAL, rows[3], .29)
    piping(m, TEAL, rows[8], .33)
    for j in range(3*64):
        m.surface[shell_start+j] = (TEAL, True)
    for s in (-1, 1):
        m.box(TEAL, (s*16.63, -1.31, 11.46), (2.43, 9.91, 18.31),
              1.12, .97, 5, (5, 0, 0))
        m.box(NUT, (s*17.96, -2.16, 14.81), (1.01, 3.81, 11.24), .49, .36, 4,
              (5, 0, 0))
        m.rod(BRASS, (s*17.91, -1.94, 11.51), (s*18.67, -1.94, 11.51), .71, 16)
        m.collar(BRASS, (s*17.78, -2.34, 21.06), (1, 0, 0), 2.27, 1.81, .61, 22)
        m.box(TEAL, (s*8.01, 5.54, 8.86), (14.33, 3.14, 12.63), 1.46, .98, 5,
              (4, 0, 0))
        m.box(NUT, (s*8.01, 7.11, 13.11), (14.49, 1.63, 5.31), .76, .64, 5,
              (4, 0, 0))
        m.box(HONEY, (s*8.01, 7.83, 10.77), (2.62, .83, 7.21), .37, .31)
        m.box(BRASS, (s*8.01, 8.18, 9.11), (3.84, .99, 2.34), .39, .29)
        m.rod(DARK, (s*8.01, 8.6, 9.11), (s*8.01, 8.94, 9.11), .56, 14)
        tack(m, BONE, [(s*8.01-6.58+.74*j, 8.03, 11.61) for j in range(19)], .08)
        for t in (-1, 1):
            m.box(NUT, (s*9.81, t*5.01-2.44, 19.04), (3.03, 1.37, 6.74),
                  .57, .51, 3, (5, 0, 0))
            m.rod(BRASS, (s*9.81, t*5.11-2.16, 17.31), (s*9.81, t*5.86-2.16, 17.31), .61, 12)
    for s in (-1, 1):
        handle = [(9.81*cos(t), s*(5.14-2.57*sin(t))-2.63, 22.11+9.13*sin(t))
                  for t in (j*pi/32 for j in range(33))]
        wire(m, NUT, handle, .79, 10)
        wire(m, HONEY, [(x, y+s*.76, z) for x, y, z in handle], .116)
    for j, slot in enumerate((HONEY, BONE, BONE, BONE, TEAL)):
        m.box(slot, (1.71, -1.42-.37*j, 22.74+.23*sin(j)), (22.91, .39, 5.11),
              .16, .094, 3, (6, -7, 0))
    rotate(m, start, x=1.61, y=12.71, z=45.81, angle=-16)


def build(name):
    m = Model()
    cradle(m)
    plaid = shell(m)
    end_plaid = len(m.vertices)
    def seat(u, v, h):
        return u*(1.025+.047*v/32), 8.31+v, 37.14+h+.063*v+.0027*u*u

    cushion(m, TEAL, seat, 34.21, 33.44, 9.46, n=96, power=2.77,
            buttons=((-14, -4), (14, -4)), pull=2.47, thread=TEAL)
    pillow = len(m.vertices)
    scatter(m, HONEY, BONE, 3.11, -18.51, 62.24, 45, 37, 8, 6, 2.12,
            buttons=((-9, 0), (9, 0)), tuft=TEAL, pull=3.1, thread=BONE)
    bag = len(m.vertices)
    satchel(m)
    rotate(m, 0, angle=-107)
    mark(m, plaid, 'il plaid', 'Fabric', .781, 'hull', end=end_plaid, pull=(0, 0, 47))
    mark(m, pillow, 'il cuscino giallo', 'Fabric', .525, 'ellipsoid', end=bag)
    mark(m, bag, 'la borsa dei copioni', 'Fabric', .914, 'hull')
    return m.finish(name, 78000)


if __name__ == "__main__":
    export_static(__file__, build)
