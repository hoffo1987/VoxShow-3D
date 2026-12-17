"""Carrello costumi con ruote frenate, abiti, stivaletti, custodie e portabiti."""
import sys
from math import cos, sin, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comune import export_static
from banco_ala import Joinery, WALNUT, WOOD, DARK, BLACK, GLOW, TEAL, PAPER, OCHRE, RED, STEEL

FELT, TWEED = "MI_Tela", "MI_Parete"


def hanger(m, x):
    # Gancio in un piano obliquo rispetto all'asta. La gola poggia sopra al tondino.
    path = [(x, 27, 175), (x, 27, 180)]
    for j in range(13):
        a = -.32*pi + j*.114*pi
        path.append((x+3*cos(a), 29+2.55*cos(a), 186+2.54*sin(a)))
    m.wire(STEEL, path, .62)
    m.turn(STEEL, x, 27, [(174, 2.1), (176.9, 2.1), (177.71, 1.05)], 12)
    m.wire(WOOD, [(x+dx, 27, z) for dx, z in
                  [(-21, 163), (-21.6, 164.5), (-20.7, 166.2), (-15, 168.4),
                   (-5, 173), (-3, 174), (3, 174), (5, 173), (15, 168.4),
                   (20.7, 166.2), (21.6, 164.5), (21, 163)]], 2.07, 10)
    m.rail(STEEL, (x-21, 27, 163), (x+21, 27, 163), .91)
    for s in (-1, 1):
        m.screw(x+s*18.6, 28.9, 167.1, s*39)


def coat(m, x):
    base, fabric, lapel = 59, TWEED, "MI_Argilla"
    # Spalle tonde, vita stretta e pieghe irregolari fino all'orlo.
    n = 40
    profile = [(base, 22.7, 9.18, 1.82), (base+1.25, 23.1, 9.54, 1.77),
               (base+12, 22.8, 9.49, 1.7), (107, 21, 8.91, 1.04), (121, 18.94, 8.4, .69),
               (130, 18, 8.6, .41), (149, 19.48, 9.55, .43), (161, 21, 9, .34),
               (166, 21, 7.5, .2), (169, 16, 5.9, .2), (174, 9, 4.77, .14)]
    rings = []
    for z, w, r, ripple in profile:
        ring = []
        for j in range(n):
            t = j*2*pi/n
            pleat = ripple*(.68*sin(11*t+.014*z)+.32*sin(7*t-.08*z))
            ring.append((x+w*cos(t), -27+(r+pleat)*sin(t), z+.53*ripple*sin(4*t)))
        rings.append(ring)
    m.loft(fabric, rings)
    m.turn(lapel, x, 27, [(168, 9), (173, 9), (175, 8.16), (175.9, 7.1)], 20)
    for s in (-1, 1):
        # I due revers si incrociano in basso. Si piegano in corrispondenza della tacca.
        path = [(140, -2, 1, 36.1), (153, 5, 5, 36.6), (160, 9, 5.39, 35.6),
                (162, 7, 3.17, 35.4), (164, 9, 4.79, 35.03), (170, 8.1, 2.9, 33.4),
                (174.3, 6, 1.89, 31.7)]
        m.loft(lapel, [[(x+s*u+w*cos(j*pi/7), -d+1.6*sin(j*pi/7)-s*.39, z)
                        for j in range(14)] for z, u, w, d in path])
        arm = [(96, 23, 31, 5.23), (97, 23, 31, 5.71), (117, 24.2, 29, 5.76),
               (120, 23.6, 28.7, 5.3), (123, 24, 28.5, 6.1), (139, 23.21, 27, 6.64),
               (156, 20.86, 27, 7.3), (164, 19.32, 27, 6.1),
               (166.9, 17.9, 27, 4.13), (168, 16, 27, 1.84)]
        m.tube(fabric, [(x+s*w, -d, z, r) for z, w, d, r in arm], 16)
        m.turn(lapel, x+s*23, 31, [(98, 5.65), (98.4, 6.05), (102, 6.11), (102.4, 5.8)], 16)
        m.dial(STEEL, x+s*23, 36.92, 100, .94, .46, 12)
        for j in range(9):
            a = (j-4)*.26
            u, d = x+s*23+6.04*sin(a), 31+6.04*cos(a)
            m.panel(OCHRE, u, d, 101.64, .69, .36, .18)
        m.panel(lapel, x+s*12, 34.37, 111, 12, 1.74, 3.18, 1.25, .48, tilt=s*29)
        m.wire(lapel, [(x+s*4, 36, base+1), (x+s*3.51, 36, 104),
                       (x+s*3.29, 35.3, 123), (x+s*3.34, 36.24, 144)], .47)
    for z in range(107, 141, 10):
        for dx in (-4.12, 4.12):
            m.dial(DARK, x+dx, 34.45, z, 1.41, 2.28, 16)
            m.dial(WALNUT, x+dx, 36.69, z, 1.16, .37, 16)
            m.dial(DARK, x+dx, 37, z, .43, .23, 10)


def scarf(m, x):
    # Il tessuto cambia colore senza interrompere le ondulazioni lungo l'ordito.
    m.rail(TWEED, (x-8.5, 27, 162.8), (x+8.5, 27, 162.8), 2.81, 16)
    for offset, base, depth in ((-3.1, 62, 24.8), (2, 76, 29.3)):
        def edge(j, z):
            a = (165-z)*.011
            return (x+offset*a+j-8, -depth+.81*sin(j*1.41+a)+.43*sin(5*a), z+.26*cos(j))
        def section(z):
            points = [edge(j, z) for j in range(17)]
            return [(u, d-.56, h) for u, d, h in points]+[(u, d+.56, h) for u, d, h in reversed(points)]
        heights = (0, 3, 4.4, 6, 10, 12.3, 14, 21, 35, 57, 78, 100, 163-base)
        rings = [section(base+j) for j in sorted(set(k for k in heights if k <= 163-base))]
        start = len(m.faces)
        m.loft(TWEED, rings)
        for k in (1, 3, 5):
            for j in range(34):
                m.surface[start+k*34+j] = (OCHRE if k == 3 else PAPER, True)
        for j in range(17):
            a, d, z = edge(j, base)
            m.tube(TWEED, [(a+.36*sin(j), d, z-6.3-(j%3)*.52, .31),
                           (a, d, z-2, .47), (a, d, z+.19, .36)], 6)


def umbrella(m):
    # Portaombrelli traforato, vaschetta, puntale e impugnatura ricurva.
    x, d = 100, 31
    m.turn(DARK, x, d, [(17, 13.8), (19, 14.19), (23, 14), (23, 12.9), (19.8, 12.7)])
    for h in (21, 51, 59):
        m.collar(STEEL, (x, -d, h), (0, 0, 1), 14.59, 13.77, 1.82, 32)
    for j in range(18):
        a = j*pi/9
        m.rail(DARK, (x+14*cos(a), d+14*sin(a), 22),
               (x+14*cos(a), d+14*sin(a), 59), .61)
    m.rail(STEEL, (x, d, 19.8), (x, d, 104), 1.13)
    for j in range(9):
        a = j*2*pi/9
        m.tube(TEAL, [(x+r*cos(a), -d+r*sin(a), z, r*.49)
                     for z, r in [(32, 1.2), (54, 3.2), (73, 4.02), (90, 6.7), (91+j%3, 6.2)]], 8)
    m.rail(WALNUT, (x, d, 70), (x, d, 73), 6.43, 18)
    m.wire(WOOD, [(x, d, 99)]+[(x-5+5*cos(j*pi/12), d, 106+5*sin(j*pi/12))
                              for j in range(15)]+[(x-9.26, d, 100.9)], 1.8, 12)
    m.turn(STEEL, x, d, [(99, 2.11), (101, 2.11)], 16)



def jacket(m, x):
    # Giubbotto da esterno imbottito, con canali trapuntati e cappuccio ripiegato.
    for j in range(6):
        z = 98+j*11.52
        w = (44, 44.6, 43.18, 44, 46.14, 44.3)[j]
        m.slab(FELT, x, 27, z+6.32, w, 23, 13.45, 10.77, 3.2, 6)
    m.slab(TEAL, x, 27, 96.71, 41, 22.33, 6.61, 8.53, 2.67, 6)
    m.slab(FELT, x, 27, 167.31, 36, 20.48, 9.91, 9.69, 4.62, 6)
    for s in (-1, 1):
        m.tube(FELT, [(x+s*w, -d, z, r) for w, d, z, r in
                      [(22, 34, 98, 4.2), (23, 33, 102, 5.84), (25, 30, 114, 6.42),
                       (24, 28, 122, 7.23), (25, 28, 124, 6.85), (24, 27, 128, 7.78),
                       (23, 27, 138, 7.61), (21, 27, 151, 8.42), (19, 27, 160, 7.32),
                       (17, 27, 164, 6.44), (15, 27, 167, 3.31)]], 18)
        m.turn(TEAL, x+s*22, 34, [(95.21, 5.12), (96.1, 5.62), (100.85, 5.73)], 16)
        m.panel(TEAL, x+11*s, 38.34, 114.31, 13.78, 4.07, 19.2, 2.17, 1.64, 5)
        m.panel(FELT, x+11*s, 40.41, 121.26, 14.19, 1.87, 6.1, 1.32, .61)
        m.dial(STEEL, x+11*s, 41.24, 120.7, .85, .44, 12)
        m.tube(FELT, [(x+s*u, -d, z, r) for u, d, z, r in
                      [(3, 37, 151, 2.41), (8, 37, 161, 4.78), (11.4, 33, 168, 5.71),
                       (10.4, 26, 172, 7.12), (6.2, 21, 172, 6.43), (0, 20, 171, 6.51)]], 16)
        m.wire(PAPER, [(x+s*8, 41.36, 161), (x+s*7, 42, 155), (x+s*8, 41, 142+s*2)], .33)
        m.rail(DARK, (x+s*8, 41, 142+s*2), (x+s*8, 41, 139+s*2), .58, 8)
    m.panel(BLACK, x, 38.22, 125, 2.47, 1.31, 60.6, .77, .31)
    for i in range(54):
        m.panel(STEEL, x+(-1)**i*.27, 38.94, 96+i*1.07, 1.27, .33, .61)
    m.panel(STEEL, x, 39.14, 151, 1.47, .77, 5.3, .64, .18)
    m.tag(x+12.84, 38.34, 144, 9.76, 4.32)


def wheels(m, x):
    for d in (9, 48):
        m.dial(BLACK, x, d-2.41, 5.1, 5.1, 4.82, 28)
        for s in (-1, 1):
            m.dial(STEEL, x, d+s*2.39-.25, 5.1, 3.39, .51, 24)
            m.panel(DARK, x+.81, d+s*2.89, 8.31, 5.14, .78, 9.96, 2.42, .33, 5, 14)
        m.dial(STEEL, x, d-3.68, 5.1, 1.4, 7.36, 8)
        m.screw(x, d+3.68, 5.1)
        m.turn(STEEL, x+1.59, d, [(11, 3.39), (12.36, 3.44), (12.99, 2.48), (13.5, 2.48)], 16)
        m.slab(DARK, x+1.59, d, 13.52, 11.84, 9.7, 1.28, 1.11, .26)
        m.slab(RED, x-4.1, d, 10.84, 7.38, 6, 1.32, .91, .21)
        for j in range(3):
            m.rail(BLACK, (x-6.64+j*1.44, d-2.19, 11.44),
                   (x-6.64+j*1.44, d+2.19, 11.44), .28, 6)


def boot(m, x, d):
    # Forma svasata alla caviglia con apertura vera e tomaia bombata.
    m.slab(BLACK, x, d, 18.51, 13, 30.6, 3.02, 6.36, .86, 7)
    m.slab(WALNUT, x, d, 21.86, 12.74, 30.17, 6.44, 6.28, 2.81, 6)
    m.turn(WALNUT, x, d-6, [(22.16, 6.36), (25, 6.71), (32, 6.31),
                             (36, 6.58), (37, 6.3), (37, 5.59), (24.6, 5.21)])
    m.collar(BLACK, (x, -d+6, 36), (0, 0, 1), 6.74, 6.33, 1.11, 20)
    m.panel(WALNUT, x, d+.44, 29, 8.28, 3.14, 11.71, 2.81, 1.31)
    for j in range(4):
        for s in (-1, 1):
            m.dial(STEEL, x+s*3, d+.9, 25.71+j*2.1, .61, 1.23, 10)
            m.rail(BLACK, (x+s*3, d+2, 25.71+j*2.1), (x-s*3, d+2.1, 27.8+j*2.1), .27, 6)


def case(m, x, mat):
    m.slab(mat, x, 27, 210, 48, 36.2, 20, 2.18, .87)
    m.slab(DARK, x, 27, 220.25, 49.2, 37, 3.58, 1.26, .37)
    m.panel(DARK, x, 45.31, 208, 12, 1.17, 6, .91, .24)
    m.panel(PAPER, x, 45.94, 208, 10, .33, 4.47)
    for s in (-1, 1):
        m.panel(BLACK, x+s*16.36, 45.17, 210, 3.14, 1, 20)
        m.panel(STEEL, x+s*16.36, 45.84, 216.23, 4.71, 1.39, 6.07, .58, .24)
        m.panel(DARK, x+s*16.36, 46.51, 215.7, 2.99, .61, 4.16, .43)
        m.slab(BLACK, x+s*16.36, 27, 222.24, 3.14, 36.7, .51)
        for v in (-1, 1):
            m.slab(STEEL, x+s*23.42, 27+16.97*v, 220.12, 3.37, 3.82, 4.44, .77, .33)


def build(name):
    m = Joinery()
    m.slab(WOOD, 0, 28.5, 15.5, 263, 57, 3, 1.94, .46)
    m.slab(WOOD, 0, 26, 198, 257, 52, 4, 1.22, .39)
    m.slab(DARK, 0, 46, 195.47, 233, 5.82, 1.11, 1.17, .24)
    m.slab(GLOW, 0, 46, 194.73, 230, 3.11, .61, .82, .18)
    for x in (-117, 0, 117):
        wheels(m, x)
    for s in (-1, 1):
        x = s*125
        m.turn(DARK, x, 29, [(17, 5.54), (19, 5.54), (21, 3.27), (109, 3.27)], 20)
        m.turn(STEEL, x, 29, [(108, 2.68), (196, 2.68)], 20)
        m.turn(BLACK, x, 29, [(104, 3.76), (112, 3.76)], 20)
        m.hinge(x, 32.6, 108, 2.21)
        m.rail(DARK, (x, 6, 17), (x, 29, 55), 1.53)
        m.rail(DARK, (x, 52, 17), (x, 29, 55), 1.53)
        m.rail(DARK, (x, 7, 194.3), (x, 46, 194.3), 1.92)
        m.rail(DARK, (x, 29, 177), (x, 45, 195), 1.47)
        m.rail(DARK, (s*129, 29, 186), (s*118, 29, 186), 3.38, 20)
        for h in range(120, 166, 6):
            m.dial(BLACK, x, 31.52, h, .67, .22, 10)
    m.rail(STEEL, (-120, 29, 186), (120, 29, 186), 1.92, 24)
    for x in (-56, 1, 54):
        m.collar(DARK, (x, -29, 186), (1, 0, 0), 3.03, 1.88, 3.71, 16)
        m.rail(DARK, (x, 29, 188), (x, 29, 196), .93)
    for x in (-89, -27, 28, 81):
        hanger(m, x)
    coat(m, -89)
    jacket(m, -27)
    scarf(m, 28)
    umbrella(m)
    for i, mat in enumerate((FELT, TWEED, FELT)):
        m.slab(mat, -89+1.2*i, 28, 21+8*i, 42, 34, 8.04, 6, 3.84, 5)
    boot(m, -37, 28)
    boot(m, -20.71, 31.56)
    case(m, -84, TEAL)
    case(m, 83, WALNUT)
    m.turn(WALNUT, 24, 28, [(17, 13), (17.75, 18.3), (18.7, 18.53), (19.2, 12),
                             (26, 11.5), (31, 10.83), (32.8, 9.47), (33, 6.57)], 28)
    m.collar(OCHRE, (24, -28, 22), (0, 0, 1), 12, 11.38, 4.3)
    m.panel(DARK, 0, 47.83, 212, 112, 4, 24, 1.39, .44)
    for s in (-1, 1):
        m.screw(s*51, 49.83, 212)
    return m.finish(name, 65000)


if __name__ == "__main__":
    export_static(__file__, build)
