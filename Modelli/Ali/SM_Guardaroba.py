"""Guardaroba del turno di sera. Soprabiti, sciarpa, cappelliere e ombrello da passeggio."""
import sys
from math import cos, sin, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comune import export_static
from banco_ala import Joinery, WALNUT, WOOD, GOLD, DARK, BLACK, GLOW, TEAL, PAPER, OCHRE, RED

FELT, TWEED = "MI_Tela", "MI_Parete"


def hanger(m, x):
    # Gancio in un piano obliquo rispetto all'asta. La gola poggia sopra al tondino.
    path = [(x, 27, 175), (x, 27, 180)]
    for j in range(13):
        a = -.32*pi + j*.114*pi
        path.append((x+3*cos(a), 29+2.55*cos(a), 186+2.54*sin(a)))
    m.wire(GOLD, path, .62)
    m.turn(GOLD, x, 27, [(174, 2.1), (176.9, 2.1), (177.71, 1.05)], 12)
    m.wire(WOOD, [(x+dx, 27, z) for dx, z in
                  [(-21, 163), (-21.6, 164.5), (-20.7, 166.2), (-15, 168.4),
                   (-5, 173), (-3, 174), (3, 174), (5, 173), (15, 168.4),
                   (20.7, 166.2), (21.6, 164.5), (21, 163)]], 2.07, 10)
    m.rail(GOLD, (x-21, 27, 163), (x+21, 27, 163), .91)
    for s in (-1, 1):
        m.screw(x+s*18.6, 28.9, 167.1, s*39)


def coat(m, x, base, fabric, lapel, double):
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
        m.dial(GOLD, x+s*23, 36.92, 100, .94, .46, 12)
        for j in range(9):
            a = (j-4)*.26
            u, d = x+s*23+6.04*sin(a), 31+6.04*cos(a)
            m.panel(OCHRE, u, d, 101.64, .69, .36, .18)
        m.panel(lapel, x+s*12, 34.37, 111, 12, 1.74, 3.18, 1.25, .48, tilt=s*29)
        m.wire(lapel, [(x+s*4, 36, base+1), (x+s*3.51, 36, 104),
                       (x+s*3.29, 35.3, 123), (x+s*3.34, 36.24, 144)], .47)
    for z in range(107, 141, 10):
        for dx in ((-4.12, 4.12) if double else (1.3,)):
            m.dial(DARK, x+dx, 34.45, z, 1.41, 2.28, 16)
            m.dial(GOLD, x+dx, 36.69, z, 1.16, .37, 16)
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
        m.collar(GOLD, (x, -d, h), (0, 0, 1), 14.59, 13.77, 1.82, 32)
    for j in range(18):
        a = j*pi/9
        m.rail(DARK, (x+14*cos(a), d+14*sin(a), 22),
               (x+14*cos(a), d+14*sin(a), 59), .61)
    m.rail(GOLD, (x, d, 19.8), (x, d, 104), 1.13)
    for j in range(9):
        a = j*2*pi/9
        m.tube(RED, [(x+r*cos(a), -d+r*sin(a), z, r*.49)
                     for z, r in [(32, 1.2), (54, 3.2), (73, 4.02), (90, 6.7), (91+j%3, 6.2)]], 8)
    m.rail(WALNUT, (x, d, 70), (x, d, 73), 6.43, 18)
    m.wire(WOOD, [(x, d, 99)]+[(x-5+5*cos(j*pi/12), d, 106+5*sin(j*pi/12))
                              for j in range(15)]+[(x-9.26, d, 100.9)], 1.8, 12)
    m.turn(GOLD, x, d, [(99, 2.11), (101, 2.11)], 16)


def build(name):
    m = Joinery()
    m.panel(WALNUT, 0, 2.5, 118, 258, 5, 224, 8, .91, 6)
    m.panel(FELT, 0, 5.64, 117, 242, 1.53, 206, 3.41)
    m.slab(DARK, 0, 24, 3, 241, 46, 6, 7, .78)
    m.slab(WALNUT, 0, 27, 11.5, 263, 54, 11, 9, 1.7, 8)
    m.rim(GOLD, 0, 27, 12, 263.38, 53.91, 8.98, 1.12, .87, 8, True)
    m.slab(WOOD, 0, 26, 198, 246, 46, 4, 6, .95, 6)
    m.slab(GLOW, 0, 43, 195.57, 224, 4, .96, 1.7, .35)
    m.canopy(0, 231, 268, 56, 10)
    for s in (-1, 1):
        x = s*125
        m.slab(WALNUT, x, 26.55, 122.48, 10, 53.1, 211.2, 4.95, .81, 8)
        m.slab(WOOD, x, 46.91, 122.5, 13.31, 13.38, 210.9, 6.6, .82, 6)
        for j in range(-4, 5):
            a = j*pi/8
            u, d = x+6.46*sin(a), 46.91+6.46*cos(a)
            m.rail(WALNUT, (u, d, 21), (u, d, 224), .91, 8)
        for h in (20, 195, 199, 225):
            m.turn(GOLD, x, 46.91, [(h-1.11, 7.74), (h+1.11, 7.74)], 24)
        m.rail(DARK, (s*120, 29, 186), (s*116, 29, 186), 4.32, 20)
    m.rail(GOLD, (-118, 29, 186), (118, 29, 186), 1.92, 24)
    for x in (-57, 0, 55):
        m.collar(DARK, (x, -29, 186), (1, 0, 0), 3.03, 1.88, 3.71, 16)
        m.rail(GOLD, (x, 29, 188), (x, 29, 196), .93)
    for s in (-1, 1):
        m.slab(WALNUT, 58*s, 27, 214, 3, 43, 28, 1.45, .55)
        m.rail(GOLD, (58*s, 48.46, 201), (58*s, 48.46, 227), .69)
    for x in (-89, -28, 28, 81):
        hanger(m, x)
    coat(m, -89, 56, TWEED, "MI_Argilla", True)
    coat(m, -28, 76, FELT, TEAL, False)
    scarf(m, 28)
    umbrella(m)
    # Maglie piegate, cappelliere numerate e un feltro con nastro.
    for i, mat in enumerate((FELT, TWEED, FELT)):
        m.slab(mat, -89+1.2*i, 28, 21+8*i, 42, 34, 8.04, 6, 3.84, 5)
        m.rim(OCHRE, -89+1.2*i, 28, 20.5+8*i, 42.24, 34.23, 6.11, .6, .54, 5, True)
    for x, mat in ((-84, OCHRE), (83, TWEED)):
        m.turn(mat, x, 27, [(200, 17.4), (201, 18.13), (219, 18.13), (220, 17.8)], 32)
        m.turn(WOOD, x, 27, [(217, 18.8), (221, 18.8), (221.7, 17.76)], 32)
        m.collar(GOLD, (x, -27, 216.5), (0, 0, 1), 18.37, 17.95, .69, 32)
        m.panel(WALNUT, x, 45, 208, 12, 1.67, 6, 2.9, .32)
        m.panel(PAPER, x, 45.92, 208, 9, .34, 3.37, 1.51)
    m.turn(WALNUT, 24, 28, [(17, 13), (17.75, 18.3), (18.7, 18.53), (19.2, 12),
                             (26, 11.5), (31, 10.83), (32.8, 9.47), (33, 6.57)], 28)
    m.collar(OCHRE, (24, -28, 22), (0, 0, 1), 12, 11.38, 4.3)
    m.panel(TEAL, 0, 47.83, 212, 112, 4, 27, 12, .71, 8)
    m.rim(GOLD, 0, 49.65, 212, 109, 24, 10.5, .87, .6, 8)
    return m.finish(name, 50000)


if __name__ == "__main__":
    export_static(__file__, build)
