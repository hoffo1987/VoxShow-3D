"""Costumi di scena. Trench, giubbino di squadra, smoking e abito da sera plissettato."""
import sys
from math import cos, sin, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comune import export_static
from banco_ala import Joinery, WALNUT, WOOD, DARK, BLACK, GLOW, TEAL, PAPER, OCHRE, RED, STEEL, MESH

FELT, TWEED = "MI_Tela", "MI_Parete"


def hanger(m, x, half):
    hook = [(x, 27, 174), (x, 27, 180.41)]
    for j in range(17):
        a = -.31*pi+j*.085*pi
        hook.append((x+3.46*cos(a), 29+2.55*cos(a), 186+2.54*sin(a)))
    m.wire(STEEL, hook, .64, 10)
    m.turn(DARK, x, 27, [(174, 2.67), (175.42, 2.67), (177.91, 1.17)], 14)
    m.wire(WALNUT, [(x+half*u, 27, z) for u, z in
                    [(-1, 165), (-.94, 167.44), (-.74, 168.69), (-.24, 173.37),
                     (-.12, 174.14), (.12, 174.14), (.24, 173.37), (.74, 168.69),
                     (.94, 167.44), (1, 165)]], 1.91, 12)


def cut(m, mat, x, profile, n=48, frequency=9):
    # La sezione varia con l'ampiezza delle pieghe e la quota sull'orlo.
    rings = []
    for z, w, depth, ripple in profile:
        row = []
        for j in range(n):
            t = j*2*pi/n
            p = ripple*(.64*cos(frequency*t+.013*z)+.27*sin((frequency-3)*t-.043*z)
                        +.16*cos((frequency+4)*t+.06*z))
            row.append((x+(w+p)*cos(t), -27+(depth+p)*sin(t), z+.37*ripple*sin(5*t)))
        rings.append(row)
    m.loft(mat, rings)
    return rings


def dinner_suit(m, x):
    # Pantaloni piegati, giacca con spacco e camicia plissettata.
    for s in (-1, 1):
        m.slab(MESH, x+s*8.15, 24, 92, 15.87, 11.41, 58, 4.12, .81, 5)
        m.rail(BLACK, (x+s*8.15, 29.61, 64), (x+s*8.15, 29.61, 101), .35)
        m.rail(BLACK, (x+s*15.54, 27, 64), (x+s*15.54, 27, 101), .56)
    cut(m, MESH, x, [(93, 19.57, 8.53, .41), (95, 20.37, 8.92, .54), (109, 20, 9.02, .44),
                      (126, 16.97, 8.42, .18), (155, 20.31, 9.74, .28),
                      (165, 21.27, 8.1, .42), (169.73, 16.26, 6.7, .31),
                      (172.22, 9.41, 5.34, .18), (174, 7.83, 4.89, .12)])
    m.loft(PAPER, [[(x+w*cos(j*pi/10), -d+1.63*sin(j*pi/10), z) for j in range(20)]
                   for z, w, d in [(131, 1.39, 36.44), (148, 6.81, 36.99),
                                   (160, 9.1, 36.56), (170, 8.48, 34.11), (174, 6.17, 32.63)]])
    for s in (-1, 1):
        # Revers a lancia piegato verso la cucitura della spalla.
        path = [(126, .86, 1.19, 36.07), (136, 4.66, 3.19, 36.99),
                (154, 11, 5.71, 35.99), (162, 13, 5.17, 34.42),
                (163.23, 10, 2.48, 35.01), (167, 9.32, 4.21, 33.86),
                (173, 6.84, 1.82, 31.7)]
        m.loft(BLACK, [[(x+s*u+w*cos(j*pi/9), -d+1.69*sin(j*pi/9), z)
                        for j in range(18)] for z, u, w, d in path])
        m.wire(FELT, [(x+s*(u-w*.66), d+1.22, z) for z, u, w, d in path], .24)
        m.panel(PAPER, x+4.22*s, 35.64, 168, 5.88, 2.69, 10.77, .97, .44, tilt=22*s)
        m.panel(RED, x+3.44*s, 38.58, 165.22, 5.88, 3.07, 4.98, 1.39, .87, tilt=-9*s)
        m.rail(STEEL, (x+2.22*s, 38.22, 151), (x+2.22*s, 38.07, 160), .16, 6)
        for k in (0, 1):
            m.rail(PAPER, (x+(1.33+k*1.12)*s, 38.34, 144+k*3),
                   (x+(1.33+k*1.12)*s, 38.17, 161), .23)
        arm = [(98, 23, 31, 4.93), (100, 23, 31, 5.17), (119, 23.88, 29, 5.64),
               (123, 23.15, 28.7, 5.28), (125, 23, 28.5, 6.16), (139, 22.54, 27, 6.23),
               (156, 20.84, 27, 7.13), (164, 19.21, 27, 6.08),
               (166.91, 17.73, 27, 4.41), (168, 16, 27, 2.69)]
        m.tube(MESH, [(x+s*u, -d, z, r) for z, u, d, r in arm], 20)
        m.turn(PAPER, x+s*23, 31, [(95.84, 4.41), (98.21, 4.73)], 16)
        for z in (100, 102, 104):
            m.dial(BLACK, x+s*24.71, 35.31, z, .81, .61, 12)
        m.panel(BLACK, x+s*11, 34.46, 112.33, 12.35, 2.12, 3.42, .84, .39, tilt=8*s)
    for k in range(3):
        m.dial(BLACK, x, 38.08, 146+5.73*k, .77, .91, 14)
    for z in (119, 127):
        m.dial(STEEL, x, 35.32, z, 1.36, 1.43, 16)
        m.dial(BLACK, x, 36.71, z, .98, .43, 16)
    m.panel(TWEED, x, 39.46, 165.22, 3.61, 3.47, 4.39, 1.55, .91, 5)
    m.panel(PAPER, x+13, 34.56, 144.49, 5.87, 1.17, 4.78, .68, .47, tilt=-25)
    m.panel(BLACK, x+13, 35.03, 143.06, 8.98, 1.51, 2.14, .72, .46, tilt=-8)


def gown(m, x):
    # Le pieghe profonde si aprono dalla cintura fino al fondo. I nastri cuciti
    # lungo l'orlo e la passamaneria seguono le stesse sezioni della gonna.
    skirt = cut(m, TWEED, x, [(49, 28.66, 19, 3.78), (50.61, 28.77, 19.12, 3.78),
                             (57, 27.47, 18.6, 3.58), (69, 25.71, 17.27, 3.21),
                             (83, 24, 14.81, 2.61), (98, 21.83, 13.42, 2.1),
                             (111, 19.29, 12.21, 1.74), (122, 15.44, 9.52, .94),
                             (131, 12.49, 8.42, .39)], n=96, frequency=14)
    for i, mat in ((1, MESH), (2, OCHRE)):
        m.piping(mat, [(u, -v, z) for u, v, z in skirt[i]], .36)
    for j in range(3, 96, 7):
        m.wire(TWEED, [(row[j][0], -row[j][1], row[j][2]) for row in skirt], .46)
    cut(m, TWEED, x, [(127, 13, 8.61, .26), (131, 12.38, 8.52, .26),
                               (139, 13.37, 9.61, .26), (149, 17.42, 10.74, .36),
                               (154, 18.31, 10.84, .36), (158, 17.42, 10.03, .4)], 48)
    belt = cut(m, MESH, x, [(125.29, 14.81, 10.24, .38), (129, 13.61, 9.4, .31),
                            (132, 13.12, 9.26, .21), (134.41, 13.8, 9.91, .21)])
    for i in (0, -1):
        m.piping(OCHRE, [(u, -d, z) for u, d, z in belt[i]], .26)
    m.rim(STEEL, x+5, 36.03, 129.69, 8.68, 6.59, 1.39, .82, 1.29, 5)
    m.dial(RED, x+5, 36.18, 129.69, 2.12, 1.56)
    for s in (-1, 1):
        m.tube(TWEED, [(x+s*u, -d, z, w) for u, d, z, w in
                       [(7, 36, 154, 4.41), (11, 35, 158, 4.11), (13, 32, 164, 3.68),
                        (13, 30, 169, 3.44), (13, 27, 171, 3.26), (13, 24, 169, 3.33),
                        (13, 22, 165, 3.31), (11, 20, 157, 3.47)]], 18)
        for k in range(3):
            m.wire(TWEED, [(x+s*(2+3*k), 36-.23*k, 133),
                           (x+s*(5+4*k), 37.41-.94*k, 144),
                           (x+s*(9+3.4*k), 36.62-1.11*k, 157)], .76)
        # Perle di scena infilate su un filo che scende fino al décolleté.
        arc = []
        for j in range(13):
            t = (j+.5)/12.5
            u, d, z = x+s*12*t, 39.11-7.82*t*t, 154.41+14.76*t*t
            arc.append((u, d, z))
            m.turn(PAPER, u, d, [(z-.56, .26), (z-.31, .56), (z, .64),
                                  (z+.31, .56), (z+.56, .26)], 9)
        m.wire(STEEL, [(x, 39.11, 154.41)]+arc, .17, 6)
    m.bezel(STEEL, x, 153.18, [(37.11, 1.21), (39.14, 1.56), (39.69, 1.37)])
    m.dial(RED, x, 39.62, 153.18, .99, .61)


def trench(m, x):
    # Impermeabile con cannello posteriore, mantellina e cintura annodata.
    cut(m, FELT, x, [(57, 23.22, 10.53, 1.41), (60, 23.14, 10.88, 1.57),
                     (80, 22.32, 10.36, 1.39), (101, 19.86, 9.8, .97),
                     (117, 18, 8.61, .49), (135, 18.74, 9.6, .43),
                     (157, 21, 10.19, .41), (164, 21, 8.74, .29),
                     (168, 16, 7.44, .39), (173, 9, 6.74, .31)])
    for s in (-1, 1):
        m.tube(FELT, [(x+s*u, -d, z, r) for u, d, z, r in
                      [(22, 34, 98, 4.96), (23, 33, 102, 5.54), (23, 31, 114, 5.71),
                       (23, 29, 124, 6.11), (22, 28, 127, 5.72), (22, 27, 131, 6.66),
                       (22, 27, 145, 7.16), (21, 27, 158, 7.51), (19, 27, 163, 6.84),
                       (16, 27, 167, 4.84), (14, 27, 168, 2.31)]], 18)
        m.turn(TEAL, x+23*s, 32.66, [(102, 5.9), (105.69, 6.24)], 16)
        m.dial(WALNUT, x+23*s, 38.31, 103.88, 1.21, 1.04, 14)
        m.panel(TEAL, x+12.11*s, 34.94, 108.24, 12.74, 1.41, 3.16, 1.14, .41, tilt=39*s)
        m.panel(FELT, x+s*11, 35.64, 152.21, 16.74, 2.19, 14.21, 1.62, .83, 5, s*16)
        m.panel(TEAL, x+7*s, 36.71, 163.11, 10.87, 4.17, 22.34, 1.29, .72, tilt=s*27)
        for z in (128, 138, 148, 158):
            m.dial(MESH, x+s*5.61, 35.19, z, 1.51, 2.21, 16)
            m.dial(WALNUT, x+s*5.61, 37.34, z, 1.27, .61, 16)
            for k in (-1, 1):
                m.dial(BLACK, x+s*5.61+k*.44, 37.81, z, .23, .26, 8)
    cut(m, TEAL, x, [(117, 18.94, 9.61, .34), (119.36, 19.21, 9.84, .39), (123, 19.19, 9.92, .33)])
    m.rim(STEEL, x-2.61, 36.57, 120, 10.11, 7.76, 1.24, .83, 1.04)
    m.loft(TEAL, [[(x+u+3.14*cos(j*pi/8), -d+.67*sin(j*pi/8), z)
                   for j in range(16)] for z, u, d in [(84, 10, 38), (94, 7, 39),
                   (108, 6, 38), (115, 3, 39), (119, 1, 37)]])
    m.wire(TEAL, [(x+1, 36, 59), (x+2, 37, 83), (x+3, 36, 117)], .61)


def varsity(m, x):
    # Blouson della troupe, con carré e maniche in tela diversa dal corpo.
    cut(m, TWEED, x, [(101, 19.41, 9.67, .56), (106, 20.72, 10, .41),
                       (112.91, 21.89, 11.06, .71), (117, 21.16, 10.72, .96),
                       (128, 19.42, 10.14, .86), (150, 21.44, 11.87, .28),
                       (163, 22.14, 10.2, .47), (168, 18.31, 9.23, .24),
                       (172, 8.93, 6.62, .14)])
    cut(m, MESH, x, [(99.33, 19.91, 10.22, .21), (107, 21.97, 11.12, .23)])
    cut(m, PAPER, x, [(102, 21.41, 11.01, .11), (103.19, 21.76, 11.21, .11)])
    m.turn(MESH, x, 27, [(168.72, 9.84), (173.73, 9.21), (176.41, 8.44)], 22)
    for s in (-1, 1):
        m.tube(MESH, [(x+s*u, -d, z, r) for u, d, z, r in
                      [(21, 35, 100, 4.27), (22, 34, 105, 5.46), (22, 34, 108, 5.37),
                       (23, 32, 114, 6.34), (23, 31, 123, 7.24), (22, 29, 127, 6.34),
                       (22, 28, 129, 7.04), (22, 27, 140, 7.82), (21, 27, 156, 8.14),
                       (19, 27, 163, 7.32), (17, 27, 167, 6.44), (14, 27, 169, 3.31)]], 18)
        for z in (101.77, 104.11):
            m.turn(PAPER, x+s*21.62, 34.61, [(z, 5.54), (z+1, 5.71)], 16)
        m.wire(PAPER, [(x+s*6.66, 33, 172.16), (x+s*14.31, 35, 165.77),
                        (x+s*18.31, 34, 157), (x+s*16.36, 34.6, 141)], .61)
        m.panel(MESH, x+s*12, 36, 119.36, 3.33, 3.03, 18.26, 1.19, .66, tilt=s*32)
    m.panel(MESH, x, 38, 135, 2.91, 3.04, 70, .83, .44)
    for j in range(60):
        m.panel(STEEL, x+.26*(-1)**j, 39.53, 102+j*1.11, 1.19, .26, .61)
    m.panel(STEEL, x, 39.96, 164.11, 1.61, .91, 5.76, .77, .29)
    m.dial(PAPER, x+10.41, 36, 149, 5.41, 2.44, 28)
    m.dial(TWEED, x+10.41, 38.39, 149, 4.74, .31, 28)
    for i in range(-2, 3):
        m.panel(PAPER, x+10.41+i*1.33, 38.74, 149, .87, .19, (3, 6, 4, 7, 2)[i+2], .33)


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


def luggage(m):
    # Valigia portacostumi in pelle, manico snodato e doppia serratura.
    m.slab(WALNUT, -30, 29, 32.34, 49.66, 23.41, 30.68, 3.41, 2.23, 6)
    m.rim(MESH, -30, 31.61, 32.34, 49.94, 31.13, 2.71, .72, 1.41, 6)
    for s in (-1, 1):
        x = -30+s*16.54
        m.slab(MESH, x, 29, 47.64, 4.2, 20.13, .72, .44)
        m.panel(MESH, x, 40.66, 32.39, 4.16, .63, 28.87, .87)
        m.rim(STEEL, x, 40.73, 37.34, 5.71, 6.93, 1.03, .63, .76)
        m.slab(STEEL, x, 32.48, 47.86, 5.8, 8.75, .91, .91, .36)
        m.turn(BLACK, -30+s*8.44, 32, [(47.54, 1.62), (49.43, 1.62)], 14)
    m.wire(MESH, [(-30+u, 32, z) for u, z in [(-8.44, 49), (-7.68, 52.43), (-6.22, 53.71),
                                              (6.22, 53.71), (7.68, 52.43), (8.44, 49)]], 1.46, 12)
    m.tag(-30, 40.68, 33.31, 13.96, 6.41)
    # Cilindro in feltro e pochette della protagonista.
    m.turn(MESH, 29, 28, [(17, 14), (18.12, 17.84), (19.47, 18.36), (20, 12.57),
                          (36.14, 12.54), (38.22, 12.96), (39.16, 11.87)], 36)
    m.collar(RED, (29, -28, 24), (0, 0, 1), 12.86, 12.52, 5.72, 32)
    m.slab(TWEED, 89, 33, 24.84, 32.11, 12.73, 15.68, 4.81, 2.56, 6)
    m.rim(STEEL, 89, 33, 31.74, 31.01, 11.87, 4.26, .66, 1.26, 6, True)
    m.wire(STEEL, [(89+10.67*cos(t), 33, 32.69+8.77*sin(t)) for t in
                   (j*pi/18 for j in range(19))], .72)
    m.dial(STEEL, 89, 39.04, 25.61, 2.82, 1.24)
    m.dial(RED, 89, 40.11, 25.61, 1.88, .53)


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
    for x in (-60, 0, 60):
        m.collar(DARK, (x, -29, 186), (1, 0, 0), 3.03, 1.88, 3.71, 16)
        m.rail(DARK, (x, 29, 188), (x, 29, 196), .93)
    for x, half in ((-90, 21), (-30, 21), (30, 20), (90, 15)):
        hanger(m, x, half)
    trench(m, -90)
    varsity(m, -30)
    dinner_suit(m, 30)
    gown(m, 90)
    boot(m, -98, 28)
    boot(m, -81.57, 31.56)
    luggage(m)
    case(m, -84, TEAL)
    case(m, 83, WALNUT)
    m.panel(DARK, 0, 47.83, 212, 112, 4, 24, 1.39, .44)
    for s in (-1, 1):
        m.screw(s*51, 49.83, 212)
    return m.finish(name, 95000)


if __name__ == "__main__":
    export_static(__file__, build)
