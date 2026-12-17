"""Ala. Poltrona da lettura in multistrato curvato e pouf mobile."""
import sys
from math import cos, sin, tau, pi, exp, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comune import Model, export_static
from loose import mark
from salotto import NUT, WOOD, DARK, BRASS, TEAL, HONEY
from salotto import leg, turn, wire, scatter, cushion, rotate, tack, BLACK


def spine(m):
    # Sagoma quotata sul fianco. La vena esterna segue la seduta e
    # risale dietro il poggiatesta attraverso due raccordi successivi.
    path = [(44, 32, 29), (41, 30, 35), (37, 29.27, 38), (31, 28.71, 39),
            (17, 26.98, 39.5), (4, 25.11, 40), (-11, 23.41, 40),
            (-22, 23.01, 40), (-27, 23.94, 40), (-30.31, 26, 40),
            (-32.49, 29, 40), (-34.46, 34, 39.6), (-37.67, 45, 37.5),
            (-40, 54, 37), (-41.91, 61, 38), (-44.51, 70, 40),
            (-47.25, 82, 42), (-49.44, 90, 43), (-50, 95, 43.45),
            (-50.11, 100, 42.88), (-49.72, 105, 40.41), (-48.61, 109, 36.71),
            (-47.49, 111.61, 31.52), (-46.63, 113, 24.81)]
    rows = []
    for i, (y, z, width) in enumerate(path):
        py, pz, _ = path[max(i-1, 0)]
        qy, qz, _ = path[min(i+1, len(path)-1)]
        ny, nz = qz-pz, py-qy
        length = sqrt(ny*ny+nz*nz)
        def curve(u, r):
            f = r+u*u*(7.6+4.41*exp(-((z-92)/15)**2))
            return width*u, y+ny*f/length, z+nz*f/length
        row = [curve(j/20, -1.6) for j in range(-19, 20)]
        spec = ((.981, -1.51), (.996, -1.19), (1, -.81),
                (1, .84), (.996, 1.24), (.981, 1.51))
        row += [curve(u, v) for u, v in spec]
        row += [curve(j/20, 1.6) for j in range(19, -20, -1)]
        row += [curve(-u, v) for u, v in reversed(spec)]
        rows.append(row)
    start = len(m.vertices)
    m.loft(NUT, rows)
    # Richiusura per coppie di punti corrispondenti alle estremità.
    del m.faces[-2:]
    del m.surface[-2:]
    for k in (0, len(rows)-1):
        a = start+90*k
        for j in range(44):
            # Coppia simmetrica rispetto alla mezzeria dei bordi arrotondati.
            quad = tuple(a+(l-3)%90 for l in (j, j+1, 88-j, 89-j))
            m.face(quad if k else quad[::-1], NUT)
    for j in (41, 86):
        wire(m, WOOD, [row[j] for row in rows], .41)
    # Nervature sul dorso e ponticelli di fissaggio del poggiatesta.
    for s in (-1, 1):
        for j in (20+s*8, 20+s*11):
            wire(m, NUT, [r[j] for r in rows[5:21]], 1.01, 10)
        m.box(DARK, (s*19, -43.41, 90.11), (4.71, 3.61, 29.61),
              1.41, .96, 4, (7, 0, 0))
        for z in (83, 91, 100):
            y = -46.41 if z<90 else -47.66
            m.tube(BRASS, [(s*19, y+5, z, 1.47), (s*19, y-1, z, 1.63),
                           (s*19, y-1.37, z, 1.23)], 16)
            m.rod(DARK, (s*19-.74, y-1.37, z), (s*19+.74, y-1.37, z), .14, 8)
        for y, z in ((-32, 42), (-35, 54), (-40.81, 72)):
            m.tube(BRASS, [(s*31, y+4.61, z, 1.59), (s*31, y-2, z, 1.91),
                           (s*31, y-2.36, z, 1.51)], 18)
            m.rod(DARK, (s*31-.91, y-2.36, z), (s*31+.91, y-2.36, z), .15, 8)


def chassis(m):
    # Stella a quattro piedi e traverse con altezze diverse.
    turn(m, DARK, 0, 0, [(8, 6), (9, 8), (14, 8), (15, 7.3), (16, 5.66), (22, 5.66)])
    turn(m, BRASS, 0, 0, [(14, 7.9), (15, 7.9), (15.66, 6.93)])
    turn(m, DARK, 0, 0, [(18, 8), (20, 14), (22, 15), (25, 15)])
    for s in (-1, 1):
        m.box(DARK, (0, s*15, 23+1.94*s), (58, 5.77, 5.2), 2.67, 1.21)
        for t in (-1, 1):
            x, y = 31.61*s, 28.61*t
            turn(m, DARK, x, y, [(0, 3.06), (.93, 3.43), (2, 3.42)], 20)
            turn(m, BRASS, x, y, [(1.73, 3.51), (2.1, 3.68), (3.22, 3.68), (3.6, 3.41)], 20)
            rows = []
            for d, z, w, h in ((1.068, 4.61, 2.22, 1.13), (1, 5.24, 3.26, 2.39),
                                (.86, 6.14, 3.56, 2.61), (.39, 10.77, 3.95, 3),
                                (.19, 11.29, 4.53, 3.17), (.03, 11.31, 4.61, 3.17)):
                row = []
                for i in range(20):
                    c, b = cos(tau*i/20), sin(tau*i/20)
                    f = (abs(c)**4+abs(b)**4)**(-.25)
                    row.append((x*d+t*.671*w*f*c, y*d-s*.741*w*f*c, z+h*f*b))
                rows.append(row)
            m.loft(NUT, rows)
    for s in (-1, 1):
        # Braccioli fissati alla scocca da due staffe, imbottiti sopra.
        for y, q in ((-18, -25), (22, 15)):
            line = [(s*31, q, 30, 2.21), (s*39, y, 34, 1.71),
                    (s*41, y+1, 40, 1.71), (s*42, y+3, 57, 1.81)]
            m.tube(DARK, line, 16)
            m.rod(BRASS, (s*42, y+3, 54), (s*42, y+3, 57), 2.36, 16)
        m.box(NUT, (s*42, 3, 57.51), (11.71, 56.11, 3.77), 5.71, 1.41, 5)
        def pad(u, v, h):
            return s*42+u, 3+v, 61.14+h+.0023*v*v
        cushion(m, HONEY, pad, 5.77, 27.11, 3.34, n=64, power=3.21, thread=HONEY)
        for y in (-15, 25):
            for h in (47.36, 48.57):
                m.rod(BRASS, (s*41.51, y-.46, h), (s*41.56, y-.41, h+.47), 1.81)
        for t in (-1, 1):
            m.tube(BRASS, [(s*42, 3+t*27.33, 57.51, 1.11),
                           (s*42, 3+t*28.44, 57.51, 1.17),
                           (s*42, 3+t*28.67, 57.51, .84)], 20)

    # Leva per regolare l'inclinazione.
    wire(m, DARK, [(5, 0, 19.41), (19, 0, 18.41),
                   (24, 4, 18.41), (34, 7, 18.41)], .87, 12)
    m.tube(NUT, [(31, 6, 18.41, 1.24), (35, 7.41, 18.41, 1.71),
                 (42, 9.91, 18.41, 1.91), (43, 10.21, 18.41, 1.47)], 16)
    m.rod(BRASS, (34, 7, 18.41), (34.44, 7.19, 18.41), 1.73, 16)


def lounge(m):
    def seat(u, v, h):
        return u, 8.44+v, 36.77+h+.137*v+.00366*u*u
    cushion(m, HONEY, seat, 37.23, 36.41, 10.78, n=88, power=4.3,
            buttons=tuple((u, v) for u in (-17, 0, 17) for v in (-11, 11)),
            pull=2.91, thread=HONEY)

    def back(u, v, h):
        return u*(1-.00151*v), -30.81+v*.26+h+.00531*u*u, 60.91-v+.22*h
    cushion(m, HONEY, back, 36.44, 23, 10.21, power=4.11, n=96,
            buttons=tuple((x, z) for x in (-19, 0, 19) for z in (-10, 4, 15)), pull=3.27, thread=HONEY)

    def head(u, v, h):
        return u*(1.01+.00319*v), -39.11+v*.049+h+.0061*u*u, 96.39-v+.057*h
    cushion(m, HONEY, head, 41.24, 16.97, 9.16, power=3.71, n=84,
            buttons=((-19, 0), (0, 0), (19, 0)), tuft=TEAL,
            pull=2.96, trim=TEAL, thread=TEAL)
    lumbar = len(m.vertices)
    scatter(m, TEAL, TEAL, -5, -4.11, 55.33, 54, 25.11, -7, -4, 1.4,
            buttons=((-14, 0), (0, 0), (14, 0)), tuft=HONEY, pull=3.01,
            dye=lambda i, j: HONEY if j==10 else None, thread=HONEY)
    return lumbar


def footstool(m):
    start = len(m.vertices)
    for i in range(4):
        t = i*pi/2+.63
        leg(m, 25*cos(t), 25*sin(t), -4*cos(t), -4*sin(t), 11.91, 3.44)
    turn(m, NUT, 0, 0, [(10.6, 23), (11.94, 29), (13.47, 31.11),
                         (16.94, 31.11), (18.71, 30.71)], 64)
    turn(m, WOOD, 0, 0, [(13.61, 31.24), (14.41, 31.24)], 64)
    turn(m, TEAL, 0, 0, [(18, 30.31), (18.71, 31.74), (20.36, 32.41), (24, 32.41),
                          (26.11, 32), (27, 31.71)], 64)
    def place(u, v, h):
        # Sei spicchi imbottiti affondano gradualmente verso le impunture.
        k = min(abs(v), abs(v*.5-.866*u), abs(v*.5+.866*u))
        groove = exp(-k*k/1.94)
        return u, v, 30+h-.61*groove*max(0, h/9.67)
    cushion(m, HONEY, place, 32.63, 32.63, 9.67, n=88, power=2,
            buttons=tuple((15*cos(i*pi/3), 15*sin(i*pi/3)) for i in range(6)),
            tuft=TEAL, pull=2.73, trim=TEAL, thread=HONEY)
    for i in range(48):
        t = i*pi/24
        c, s = cos(t), sin(t)
        wire(m, TEAL, [(r*c, r*s, h) for r, h in (
            (31.77, 18.91), (32.41, 20.36), (32.41, 24), (32, 26.11))], .31)
    for h in (21.16, 23.61):
        tack(m, HONEY, [(32.39*cos(i*pi/76), 32.39*sin(i*pi/76), h) for i in range(153)],
             .14, .53)
    rotate(m, start, x=-51, y=75)


def control(m):
    # Telecomando per la TV di fronte alla poltrona.
    start = len(m.vertices)
    m.box(BLACK, (0, 0, .73), (5.16, 16.77, 1.46), 1.26, .57, 6)
    m.box(DARK, (0, 0, 1.48), (4.88, 16.33, .71), 1.14, .28, 5)
    m.box(BLACK, (0, 8.29, .87), (2.43, .29, .73), .11, .093)
    m.collar(TEAL, (0, 2.81, 1.91), (0, 0, 1), 1.84, 1.13, .39, 32)
    turn(m, BLACK, 0, 2.81, [(1.74, .94), (2.17, .94), (2.24, .81)], 20)
    turn(m, HONEY, -1.11, 6.39, [(1.74, .68), (2.21, .71), (2.26, .57)], 16)
    m.box(BLACK, (1.14, 6.41, 1.93), (1.29, .84, .51), .39, .17)
    for i in range(3):
        for j in range(4):
            m.box(TEAL if j==3 else BLACK, (1.31*(i-1), -.47-1.44*j, 1.96),
                  (1.07, .89, .48), .39, .19)
    for s in (-1, 1):
        m.box(BLACK, (1.04*s, -6.81, 1.93), (1.73, .89, .46), .37, .16)
    rotate(m, start, x=42, y=8.67, z=64.37, angle=3)


def build(name):
    m = Model()
    spine(m)
    chassis(m)
    lumbar = lounge(m)
    remote = len(m.vertices)
    control(m)
    rotate(m, 0, angle=107)
    mark(m, lumbar, 'il cuscino lombare', 'Fabric', .461, 'ellipsoid', end=remote)
    mark(m, remote, 'il telecomando', 'Plastic', .134, 'hull')
    footstool(m)
    return m.finish(name, 78000)


if __name__ == "__main__":
    export_static(__file__, build)
