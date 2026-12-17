"""Pausa. Tavolo a ciottolo, una nuova stesura e la colazione per due."""
import sys
from math import cos, sin, tau, pi, exp, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comune import Model, export_static
from salotto import NUT, WOOD, DARK, BRASS, HONEY, BONE, GLAZE, BLACK
from salotto import leg, turn, wire, piping, rotate

CREAM, RED, STEEL, CRUST, GREEN = 'MI_Ceramica', 'MI_InOnda', 'MI_Alluminio', 'MI_Miele', 'MI_Foglia'
TOP = 40


def frame(m):
    def pebble(slot, profile):
        rows = []
        for z, k in profile:
            line = []
            for j in range(104):
                a = tau*j/104
                line.append((k*75*(cos(a)+.11*sin(2*a)), k*44*(sin(a)+.17*cos(2*a)+.04), z))
            rows.append(line)
        m.loft(slot, rows)
    # Piano di rovere col bordo in massello di noce. Lo spessore si
    # assottiglia verso l'esterno. Il ripiano basso segue la stessa dima.
    pebble(NUT, [(35.2, .898), (35.83, .933), (37.29, .989),
                 (37.94, 1), (38.72, .999), (39.14, .994)])
    pebble(WOOD, [(39.11, .994), (39.49, .99), (39.91, .978), (TOP, .971)])
    pebble(BRASS, [(38.05, 1.001), (38.47, 1.001)])
    pebble(NUT, [(12.41, .639), (13.51, .702), (14.63, .723), (15.24, .717)])
    pebble(WOOD, [(15.19, .719), (15.54, .71)])
    for x, y in ((-53, 14), (53, 14), (0, -38)):
        leg(m, x, y, -x*.23, -y*.24, 35.77, 4.81)
        m.tube(BRASS, [(x*.914, y*.91, 13.11, 3.91), (x*.899, y*.89, 15.71, 4.11)], 20)
        m.tube(NUT, [(x*.8, y*.75, 31.71, 4.31), (x*.78, y*.74, 34, 7.31),
                     (x*.78, y*.74, 35.51, 7.63)], 24)
    # Raccoglitori sulla mensola.
    for j, (mat, yaw, x, y) in enumerate(((GLAZE, -7, -13, -2), (RED, 4, -11, 1))):
        start = len(m.vertices)
        m.box(BONE, (.61, 0, 1.66), (21.71, 30, 2.98), .32)
        for z in (.12, 3.21):
            m.box(mat, (0, 0, z), (23, 31, .24), .47, .08)
        m.box(mat, (-11.24, 0, 1.65), (.69, 31, 3.31), .32, .21)
        rotate(m, start, x, y, 15.54+3.33*j, yaw)


def service(m, x, y, yaw, mat, level):
    start = len(m.vertices)
    turn(m, CREAM, 0, 0, [(0, 3.61), (.19, 3.84), (.37, 5.26),
                          (.98, 7.91), (1.24, 8.04), (1.33, 7.84),
                          (.93, 5.71), (.74, 4.68), (.63, 3.31)], 48)
    turn(m, mat, 0, 0, [(1.26, 7.89), (1.34, 7.86), (1.32, 7.61), (1.21, 7.54)], 48, True)
    turn(m, mat, 0, 0, [(.63, 2.54), (.87, 2.64), (1.24, 2.49), (1.73, 2.59),
                        (2.36, 3.29), (3.04, 3.66), (5.86, 4.04), (6.3, 4.06),
                        (6.49, 3.93), (6.47, 3.77), (5.94, 3.66), (1.71, 2.11)], 48)
    turn(m, CREAM, 0, 0, [(1.66, 2.24), (5.93, 3.81), (6.41, 3.98),
                          (6.54, 3.92), (6.54, 3.74), (6.43, 3.61), (5.41, 3.44),
                          (2.17, 2.03), (1.93, 1.54)], 40)
    turn(m, NUT, 0, 0, [(2.11, 2.04), (level-.11, 2.05+.43*(level-2.17)),
                         (level, 1.91+.43*(level-2.17))], 40)
    q = 1.99+.43*(level-2.17)
    turn(m, CRUST, 0, 0, [(level-.21, q+.14), (level+.04, q),
                           (level+.027, q-.31), (level-.12, q-.41)], 40, True)
    for k in range(11):
        a = k*.21
        r = q-.51-.21*cos(a*8)
        turn(m, HONEY, r*cos(a), r*sin(a), [(level-.05, .13),
                                             (level+.026, .09+.036*sin(k))], 8)
    m.tube(mat, [(3.71, 0, 5.83, .61), (4.81, 0, 5.93, .57), (5.44, 0, 5.86, .51),
                 (5.94, 0, 5.41, .48), (6.14, 0, 4.83, .48), (6, 0, 4.17, .46),
                 (5.64, 0, 3.67, .44), (4.91, 0, 3.31, .49), (3.34, 0, 2.79, .64)], 12)
    # Il cucchiaino si appoggia sul bordo del piattino.
    m.loft(STEEL, [[(-3.11+1.79*f*cos(tau*j/24), -5.33+1.21*f*sin(tau*j/24), z)
                    for j in range(24)]
                   for z, f in ((1.04, .26), (1.19, .67), (1.51, 1), (1.64, .97),
                                (1.31, .61), (1.14, .17))])
    m.tube(STEEL, [(-1.81, -5.33, 1.46, .22), (2.16, -5.33, 1.49, .19),
                   (5.46, -5.33, 1.61, .27), (7.41, -5.33, 1.66, .32),
                   (7.93, -5.33, 1.64, .27)], 10)
    rotate(m, start, x, y, TOP, yaw)


def pastry(m):
    turn(m, GLAZE, 0, 0, [(0, 6), (.39, 6.24), (1.36, 12.21), (1.71, 12.44),
                           (1.86, 12.17), (1.74, 11.63), (.91, 8.41), (.87, 7.21)], 56)
    turn(m, CREAM, 0, 0, [(1.73, 12.31), (1.88, 12.21), (1.88, 11.83), (1.72, 11.77)], 56, True)
    # Sfoglie del cornetto avvolte intorno a un arco. Ogni giro ricade
    # sull'impasto sottostante in modo diverso sul dorso e sul fondo.
    def dough(t, a, r):
        h = (1-abs(t)**1.53)
        q = r*(2.76*h+.41)*(1+.054*cos(a*3+2*t)+.047*cos(a*7-t))
        return 8.41*sin(t*1.41)-q*cos(a)*sin(t*1.41), 3.14-7.91*cos(t*1.41)+q*cos(a)*cos(t*1.41), 1.38+1.91*h+q*sin(a)*.844

    rows = []
    for i in range(-48, 49):
        t = i/48
        rows.append([dough(t, tau*j/24, .91) for j in range(24)])
    m.loft(HONEY, rows)
    for k in range(-4, 5):
        sections = []
        for pos, r in ((-.53, .78), (-.5, .99), (-.41, 1.02), (-.39, .971),
                       (-.34, 1.06), (-.16, 1.11), (.17, 1.09),
                       (.31, 1.06), (.37, .98), (.41, 1.013), (.48, .96), (.53, .81)):
            row = []
            for j in range(26):
                a = tau*j/26
                t = (k+pos+.19*sin(a+.74*k))/(4.92)
                row.append(dough(t, a, r*(1-.12*max(-sin(a), 0))))
            sections.append(row)
        m.loft(CRUST if k%3 else HONEY, sections)
    # Fragole sul lato del piatto, calici ripiegati e acheni.
    for x, y, yaw in ((-2.13, 3.74, 27), (2.17, 3.16, -46)):
        start = len(m.vertices)
        turn(m, RED, 0, 0, [(0, .56), (.47, 1.07), (1.46, 1.65), (2.49, 1.91),
                             (3.24, 1.78), (3.69, 1.24), (3.77, .77)], 22)
        for i in range(6):
            a = tau*i/6
            m.tube(GREEN, [(0, 0, 3.89, .41), (.89*cos(a), .89*sin(a), 3.89, .41),
                           (1.61*cos(a), 1.61*sin(a), 3.57, .091)], 7)
        for i in range(9):
            for h, r in ((.97, 1.34), (1.94, 1.76), (2.97, 1.81)):
                a = tau*i/9+h*.33
                m.rod(HONEY, (r*cos(a), r*sin(a), h), ((r+.03)*cos(a), (r+.03)*sin(a), h+.13), .078, 6)
        rotate(m, start, x, y, .87, yaw)


def reading(m):
    # Quaderno di lavorazione aperto. Le pagine sono accoppiate in segnature,
    # con curvatura attorno al dorso e segnalibro di tessuto rosso.
    start = len(m.vertices)
    m.box(GLAZE, (0, 0, .24), (35.61, 24.62, .48), .54, .17)
    m.box(RED, (-11.91, -12.61, .47), (1.84, 9.91, .21), .46, .06, rotation=(0, 0, -6))
    def page(t, f):
        return .39+f*(1.71+1.01*sin(t*pi)+.31*t+.16*sin(2*pi*t))
    for sign in (-1, 1):
        for k in range(7):
            rows = []
            for i in range(23):
                t = i/22
                line = []
                z = page(t, k/7)
                for edge, h in ((-1, z), (1, z), (1, page(t, (k+.91)/7)), (-1, page(t, (k+.91)/7))):
                    x = sign*(.057+(17.26-.046*k+.041*sin(2*k))*t+.16*k/7)
                    line.append((x, 11.91*edge, h))
                rows.append(line[::sign])
            m.loft(BONE, rows)
        # Elastico e due linguette adesive fra le pagine.
        m.box(HONEY if sign < 0 else RED, (sign*17.24, 4*sign, 1.94),
              (3, 3.74, .11), .18, rotation=(0, 0, 3*sign))

    # Occhiali da lettura piegati, appoggiati entrambi sulle pagine.
    folded = len(m.vertices)
    for s in (-1, 1):
        c = 3.64*s
        line = []
        for j in range(40):
            a = tau*j/40
            x, y = cos(a), sin(a)
            f = (abs(x)**2.41+abs(y)**2.41)**(-1/2.41)
            line.append((c+2.96*x*f, 4+2.37*y*f, 3.91+.14*y))
        piping(m, NUT, line, .214, 8)
        m.box(BRASS, (6.71*s, 4, 3.91), (.77, .87, .59), .33, .18)
        wire(m, DARK, [(6.84*s, 4, 3.84), (6.39*s, 3.99, 3.51),
                       (3.77*s, 3.41, 3.41), (-3.81*s, 2.67, 3.56),
                       (-5.53*s, 2.77, 3.46)], .113, 8)
        wire(m, NUT, [(-3.74*s, 2.67, 3.56), (-5.53*s, 2.77, 3.46),
                      (-6.14*s, 3.23, 3.39)], .19, 8)
    wire(m, BRASS, [(-.91, 4, 3.91), (-.46, 3.77, 4.12), (0, 3.71, 4.21),
                    (.46, 3.77, 4.12), (.91, 4, 3.91)], .14)
    # Stilografica con pennino e fermaglio.
    x = -8.67
    m.tube(BLACK, [(x, y, 3.94, r) for y, r in ((-8.74, .17), (-8.49, .43),
                                                (-7.79, .61), (3.71, .61), (4.17, .46),
                                                (5.27, .49), (5.47, .39))], 18)
    for y in (-7.31, -3.64, -3.13, 5.16):
        m.rod(BRASS, (x, y, 3.94), (x, y+.21, 3.94), .64 if y<0 else .51, 18)
    wire(m, BRASS, [(x, -7.5, 4.46), (x, -7.17, 4.69), (x, -4.27, 4.69),
                     (x, -4.01, 4.51)], .134)
    m.tube(BRASS, [(x, 5.36, 3.94, .36), (x, 6.01, 3.94, .32),
                   (x, 6.94, 3.94, .041)], 6)
    rotate(m, folded, z=-.21)
    rotate(m, start, -4, -11.71, TOP, -11)


def sugar(m, x, y):
    start = len(m.vertices)
    turn(m, CREAM, 0, 0, [(0, 3.73), (.71, 4.17), (1.91, 5.14), (3.96, 5.66),
                          (5.49, 5.33), (6.81, 4.24), (7.19, 4.14)], 42)
    turn(m, GLAZE, 0, 0, [(7.13, 4.41), (7.43, 4.49), (7.77, 4.31), (8.21, 3.71),
                          (8.67, 2.43), (8.77, .81)], 42)
    turn(m, BRASS, 0, 0, [(8.71, .79), (9.17, .71), (9.79, 1.14),
                          (10.13, 1.09), (10.3, .81)], 24)
    for s in (-1, 1):
        m.tube(GLAZE, [(4.34*s, 0, 6.41, .67), (5.81*s, 0, 6.87, .54),
                       (6.76*s, 0, 7.24, .61), (7.24*s, 0, 6.76, .46),
                       (7.26*s, 0, 5.71, .46), (6.51*s, 0, 4.46, .44),
                       (5.33*s, 0, 3.77, .67)], 10)
    rotate(m, start, x, y, TOP, -26)


def spray(m):
    # Piccolo vaso scanalato sul bordo della composizione.
    x, y = 52.33, 5
    turn(m, GLAZE, x, y, [(40, 4.31), (40.41, 4.66), (41.81, 5.19),
                          (45.66, 5.31), (48.31, 4.74), (50.61, 3.41),
                          (52.11, 2.26), (56.71, 2.14), (57.11, 2.41),
                          (57.41, 2.26), (57.41, 1.91), (51, 1.79)], 44)
    for i in range(24):
        a = tau*i/24
        wire(m, GLAZE, [(x+r*cos(a), y+r*sin(a), z)
                        for z, r in ((40.74, 4.81), (41.81, 5.19), (45.66, 5.31),
                                     (48.31, 4.74), (50.61, 3.41), (52.11, 2.26))], .191)
    for k, (dx, dy, h, shade) in enumerate(((8, 1, 71, BONE), (-6, -1, 74, HONEY),
                                             (-2, 6, 67, BONE))):
        x1, y1 = x+dx, y+dy
        wire(m, GREEN, [(x, y, 52), (x+.13*dx, y+.13*dy, 57.51),
                        (x+.47*dx, y+.47*dy, 62.31), (x1, y1, h)], .221)
        for i in range(4):
            a = i*2.41+k*1.41
            c, s = cos(a), sin(a)
            x0, y0 = x+.47*dx, y+.47*dy
            m.loft(GREEN, [[(x0+c*u-s*r*cos(tau*j/10), y0+s*u+c*r*cos(tau*j/10),
                             62.31+v+.19*r*sin(tau*j/10)) for j in range(10)]
                           for u, v, r in ((0, 0, .13), (2, 1.71, 1.23),
                                           (4.11, 2.67, 1.41), (7, 2.63, .11))])
        for i in range(17):
            a = tau*i/17
            c, s = cos(a), sin(a)
            m.loft(shade, [[(x1+c*u-s*r*cos(tau*j/10), y1+s*u+c*r*cos(tau*j/10),
                             h+v+.61*(i%2)*u/4+.37*r*sin(tau*j/10)) for j in range(10)]
                           for u, v, r in ((.17, 0, .18), (1.51, .16, .43),
                                           (2.91, .21, .71), (3.81, -.12, .51),
                                           (4.16, -.41, .18))])
        turn(m, CRUST, x1, y1, [(h-.31, .56), (h+.23, 1.23),
                                (h+.77, 1.01), (h+1.01, .61)], 18)


def build(name):
    m = Model()
    frame(m)
    service(m, 30, -15.21, 14, GLAZE, 5.79)
    service(m, -24, 14.41, 152, RED, 4.49)
    start = len(m.vertices)
    pastry(m)
    rotate(m, start, -44, -3.51, TOP, 49)
    reading(m)
    sugar(m, 27, 10.77)
    spray(m)
    return m.finish(name, 65000)


if __name__ == "__main__":
    export_static(__file__, build)
