"""Due posti di lettura tra scaffale aperto e lampada a pantografo."""
import sys
from math import cos, sin, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comune import export_static
from banco_ala import Joinery, WALNUT, WOOD, DARK, BLACK, GLOW, TEAL, PAPER, OCHRE, RED, STEEL

VELVET, FELT = "MI_Parete", "MI_Tela"


def couch(m):
    # La scocca è appesa a due slitte metalliche. Le traverse lasciano libero il pavimento.
    for s in (-1, 1):
        x = 58*s
        m.wire(DARK, [(x, 17, 26), (x, 10, 7), (x, 10, 4), (x, 13, 2),
                      (x, 59, 2), (x, 62, 4), (x, 62, 7), (x, 55, 26)], 1.91, 14)
        for d in (16, 54):
            m.slab(BLACK, x, d, .72, 4.82, 9.91, 1.44, 1.69, .36)
        m.rail(DARK, (x, 12, 24), (x, 61, 24), 2)
        m.rail(DARK, (x, 21, 25), (x, 4, 92), 2.45)
    m.slab(WALNUT, 0, 37, 28, 145, 63, 5, 6, 1.63, 7)
    m.box(WALNUT, (0, -9.83, 66), (143, 4.71, 74), 2.22, 1.72, 6, (-11, 0, 0))
    for s in (-1, 1):
        x = s*35.5
        m.slab(FELT, x, 40, 38.41, 70.7, 61, 16, 8.67, 6.72, 9)
        m.rim(BLACK, x, 40, 39.96, 71.19, 61.5, 8.92, .66, .52, 9, True)
        m.slab(VELVET, x, 42, 45.62, 66, 54, 5.86, 7.3, 2.82, 8)
        m.box(FELT, (x, -18.24, 76), (70.6, 18.9, 61), 9.32, 8.22, 9, (-11, 0, 0))
        m.box(VELVET, (x, -26.32, 75.54), (64, 8.92, 48), 4.39, 3.93, 8, (-11, 0, 0))
        for j in range(31):
            m.rail(PAPER, (x-27+j*1.76, 29.62, 81.43), (x-26.18+j*1.76, 29.62, 81.43), .088, 6)
        for j in range(-2, 3):
            m.dial(FELT, x+j*11.74, 30.82, 71, 1.24, .93, 14)
            m.dial(VELVET, x+j*11.74, 31.7, 71, .91, .33, 14)
        m.slab(WALNUT, s*72.4, 36, 44.06, 4.7, 48.57, 34, 2.32, 1.31, 5)
        m.slab(FELT, s*72.4, 36, 61.95, 8.82, 51, 6.7, 4.35, 3.24, 7)
    # Un cuscino lasciato di traverso contro il bracciolo.
    m.box(FELT, (-44, -43, 62.4), (35, 14, 33), 6.83, 6.12, 11, (-17, 13, 8))


def shelves(m):
    x = -103
    for s in (-1, 1):
        a = x+s*23.5
        for d in (4, 37):
            m.slab(DARK, a, d, 102, 3.12, 3.15, 204, .56, .24)
            m.slab(BLACK, a, d, 1.61, 3.73, 3.74, 3.22, .58, .25)
        for z in (5, 38, 67, 114, 155, 201):
            m.slab(DARK, a, 20.5, z, 3.12, 33, 2.87, .42, .22)
            m.screw(a, 38.57, z, s*z)
    m.panel(WALNUT, x, 2, 102, 46, 4, 200, .82, .31)
    for z in (6, 39, 68, 115, 156, 202):
        m.slab(WOOD, x, 21.67, z, 44.12, 35.33, 3, 1.11, .38)
    # Volumi con sovraccoperta, dorsi tondi, etichette e blocco delle pagine.
    for row, (z, count, h) in enumerate(((7.5, 8, 29), (40.5, 6, 25), (116.5, 9, 37),
                                         (157.5, 7, 41), (203.5, 5, 26))):
        for j in range(count):
            u = x-19.2+j*4.74
            length = h-1-(j*5+row)%8
            d = 33-(j*3+row)%5
            mat = (TEAL, VELVET, DARK, PAPER, OCHRE, FELT, RED)[(j+2*row)%7]
            m.slab(PAPER, u, d-11, z+length/2, 3.9, 21, length-.77, .39)
            for s in (-1, 1):
                m.slab(mat, u+2.07*s, d-11, z+length/2, .28, 22.53, length, .12)
            m.slab(mat, u, d, z+length/2, 4.45, 4.93, length, 2.17, .37, 4)
            m.panel(PAPER if mat != PAPER else TEAL, u, d+2.35, z+.69*length, 2.79, .41, 7)
            m.dial(BLACK, u, d+2.35, z+4.41, 1.03, .17, 10)
            for k in range(3):
                m.panel(DARK if mat != PAPER else PAPER, u, d+2.57, z+.69*length+2-k*1.23,
                        1.91 if k < 2 else 1.19, .13, .32)
        m.slab(STEEL, x+count*4.74-21.28, 20, z+9.75, .86, 14, 19.5, .33, .13)
    for i in range(5):
        d, w = 9+4.29*i, 29.7+i%2
        top = 111-i*3.1
        m.panel(PAPER, x+1, d, (69.5+top)/2, w, 3.81, top-69.5, .86, .28)
        m.panel((TEAL, BLACK, OCHRE, RED, TEAL)[i], x+1, d+1.94, (69.5+top)/2, w+.62, .31, top-69.47)
        m.panel(PAPER, x+1, d+2.11, top-1.6, 21, .22, .74)
    m.panel(DARK, x, 31, 82.4, 43.96, .99, 25.8, 1.31, .29)
    for s in (-1, 1):
        m.panel(TEAL, x+18.47*s, 31.5, 82.4, 4.18, .41, 24, .44)
        for z in (73, 92):
            m.screw(x+18.47*s, 31.71, z)
    m.rail(STEEL, (x-22, 31, 95.25), (x+22, 31, 95.25), .84)


def lamp(m):
    # Due aste per lato, molla di trazione avvolta attorno alla guida inferiore.
    m.panel(BLACK, 102, 3.38, 134, 13.41, 6.76, 25.73, 1.83, .67)
    for z in (124, 144):
        m.screw(102, 6.79, z)
    m.dial(STEEL, 102, 6.35, 134, 3.97, 23)
    joints = [(102, 134), (121, 177), (78, 162)]
    for x, z in joints:
        m.dial(DARK, x, 27, z, 4.09, 8.3, 20)
        m.hinge(x, 35.2, z, 3.82)
    for (x, z), (u, h) in zip(joints, joints[1:]):
        for d in (28, 34):
            m.rail(DARK, (x, d, z), (u, d, h), 1.28)
        m.rail(STEEL, (x, 31, z), (u, 31, h), 1.17)
    m.wire(BLACK, [(102, 6.4, 129), (102, 18, 123), (104, 26, 125),
                   (108, 31, 137), (126, 31, 175), (126, 31, 179),
                   (123, 31, 182), (118, 31, 181), (79, 31, 166), (77, 31, 162)], .58)
    m.wire(STEEL, [(102+19*t+1.98*cos(a), 34+1.98*sin(a), 134+43*t-.88*cos(a))
                   for j in range(145) for t, a in [(.15+.45*j/144, j*pi*.25)]], .32, 6)
    m.turn(TEAL, 78, 31, [(143, 13.41), (144, 13.72), (147, 13), (152, 8.33),
                           (154, 4), (158, 3.4), (160, 2.9)], 36)
    m.turn(GLOW, 78, 31, [(142.41, 10.22), (143.11, 12.63)], 32)
    m.turn(BLACK, 78, 31, [(158, 3.86), (161, 3.86)], 20)


def pencils(m, x):
    m.turn(TEAL, x, 14, [(70, 5), (70.56, 5.57), (82, 6.31),
                         (82.33, 6), (82, 5.62), (71.4, 4.93)], 26)
    for z, r in [(71.2, 5.86), (80.8, 6.45)]:
        m.collar(STEEL, (x, -14, z), (0, 0, 1), r, r-.46, .81)
    for j in range(8):
        a, h = .25*pi*j, 88+(j*5%7)
        u, v = cos(a), sin(a)
        def point(r, z):
            return (x+u*r, 14+v*r, z)
        m.rail((OCHRE, RED, PAPER)[j%3], point(2.81, 71.4), point(5, h), .59, 6)
        m.tube(WOOD, [(x+5*u, -14-5*v, h-.14, .6),
                      (x+5.25*u, -14-5.25*v, h+1.9, .18)], 6)
        m.rail(BLACK, point(5.25, h+1.83), point(5.31, h+2.38), .17, 6)


def table(m):
    x = 103
    m.turn(DARK, x, 37, [(0, 17.83), (.78, 18.71), (2, 18.57), (3.11, 10.64),
                          (6, 4.1), (64, 3.34), (66.88, 14.93)], 32)
    m.slab(WOOD, x, 37, 68.38, 49.66, 62.87, 3.24, 3.22, .62, 6)
    pencils(m, x)
    # Copione aperto, fascicoli incurvati verso la cucitura nel mezzo.
    for s in (-1, 1):
        m.slab(TEAL, x+s*10, 44, 70.26, 20, 29.8, .53, .57)
        rings = []
        for u, t in [(0, 1.4), (1.3, 2.2), (5, 2.92), (9, 3.13), (17, 2.41), (19.8, 2.39)]:
            rings.append([(x+s*u, -44+v*s, 70.51+h)
                          for v, h in [(-14, 0), (14, 0), (14, t), (-14, t)]])
        m.loft(PAPER, rings)
        for k in range(13):
            line = [(x+u*s, 34+k*1.63, 70.53+t) for u, t in
                    [(5, 2.92), (9, 3.13), (13.5, 2.725) if k%4 else (10.4, 3.004)]]
            m.wire(BLACK, line, .09, 6)
    m.rail(OCHRE, (x+15, 33, 73.32), (x+17, 51.3, 73.42), .54, 6)


def build(name):
    m = Joinery()
    couch(m)
    shelves(m)
    lamp(m)
    table(m)
    m.panel(BLACK, 0, 4.8, 184, 128, 9.6, 23.88, 1.27, .33)
    m.panel(TEAL, 0, 10.32, 184, 127.5, 1.79, 23.17, .91, .28)
    for s in (-1, 1):
        m.screw(60*s, 11.23, 184)
    m.slab(GLOW, 0, 7, 171.77, 119, 3, .81, .94, .19)
    return m.finish(name, 65000)


if __name__ == "__main__":
    export_static(__file__, build)
