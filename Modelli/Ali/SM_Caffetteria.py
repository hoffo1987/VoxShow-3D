"""Bar interno. Macchina professionale a due gruppi, dosatore, scorte e vassoio della pausa."""
import sys
from math import cos, sin, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comune import export_static
from banco_ala import Joinery, WALNUT, WOOD, DARK, BLACK, GLOW, TEAL, PAPER, OCHRE, RED, STEEL

MILK, BRASS = "MI_Ceramica", "MI_Ottone"


def cup(m, x, d, z, s, served=False):
    if served:
        m.turn(MILK, x, d, [(z, 4), (z+.71, 6), (z+1.36, 7.4), (z+1.62, 7.37),
                            (z+1.72, 6.99), (z+.75, 4.12), (z+.61, 3.26)], 24)
        m.collar(TEAL, (x, -d, z+1.69), (0, 0, 1), 7.16, 6.96, .13)
        z += .61
    m.turn(MILK, x, d, [(z, 2.37), (z+.68, 2.32), (z+1.24, 3.08), (z+2.32, 3.79),
                        (z+4.95, 4.24), (z+5.33, 4.21), (z+5.52, 4.01),
                        (z+5.38, 3.79), (z+2.3, 3.42), (z+1.04, 1.94)], 22)
    m.collar(TEAL, (x, -d, z+4.42), (0, 0, 1), 4.27, 4.04, .52, 22)
    m.wire(MILK, [(x+s*u, d, z+t) for u, t in
                  [(3.67, 4.35), (5, 4.78), (5.82, 4.61), (6.2, 4.1),
                   (6.12, 3.24), (5.24, 2.17), (4.39, 1.87), (3.16, 1.92)]], .47)
    if served:
        m.turn(OCHRE, x, d, [(z+4.11, 3.5), (z+4.39, 3.71)])
        m.turn(WALNUT, x, d, [(z+4.34, 3.34), (z+4.45, 3.18)])
        if s < 0:
            # La foglia di latte si assottiglia verso la punta.
            for j in range(7):
                w = 2.54-j*.26
                for a in (-1, 1):
                    m.wire(MILK, [(x+a*u*w, d+1.7-j*.53+v*w, z+4.45)
                                  for u, v in [(0, 0), (.44, -.12), (.79, -.35), (1, -.62)]], .17, 6)
            m.rail(MILK, (x, d-2.44, z+4.47), (x, d+2.43, z+4.47), .18, 8)


def pressure(m, x, d, z, angle):
    # Quadrante laccato con intervallo di lavoro e indice su due piani.
    m.bezel(DARK, x, z, [(d, 5.66), (d+1.36, 5.81), (d+2.23, 5.54)], 36)
    m.collar(STEEL, (x, -d-2.56, z), (0, 1, 0), 5.61, 4.94, 1.46, 36)
    m.dial(PAPER, x, d+2.16, z, 4.97, .44, 32)
    for j in range(-12, 13):
        a = j*pi/16
        length = 1.22 if j%3 == 0 else .65
        r = 4.67-length*.5
        m.panel(RED if j>7 else BLACK, x+r*sin(a), d+2.64, z+r*cos(a),
                .21 if j%3 else .31, .15, length, tilt=j*11.25)
    a = angle*pi/180
    m.panel(BLACK, x+1.41*sin(a), d+2.89, z+1.41*cos(a), .38, .31, 5.34, tilt=angle)
    m.dial(BRASS, x, d+2.58, z, .84, .71, 16)
    m.screw(x, d+3.26, z, angle)


def brew(m, x, s):
    # Gruppo in ottone cromato, camera di preinfusione e ghiera del portafiltro.
    m.turn(STEEL, x, 35, [(118, 4.47), (118.34, 5.22), (120, 5.31),
                          (121.11, 6.19), (123.44, 6.31), (124.11, 5.92), (128, 5.88),
                          (129.11, 6.29), (130.43, 6.42), (132.97, 5.49), (137.32, 5.48)], 28)
    for z, r in [(120, 5.61), (123.2, 6.57), (128.7, 6.24), (134.41, 5.92)]:
        m.collar(DARK, (x, -35, z), (0, 0, 1), r, r-.69, .74, 24)
    m.turn(DARK, x, 35, [(114.71, 1.54), (115.82, 1.61), (118.24, 5.12)], 20)
    m.turn(STEEL, x, 35, [(114.51, 1.79), (115.39, 1.79)], 12)
    m.wire(BRASS, [(x-2.28, 35, 112.44), (x-2.28, 35, 113.69),
                   (x, 35, 115.51), (x+2.28, 35, 113.69), (x+2.28, 35, 112.44)], .71)
    for j in range(-2, 3):
        a = j*.64
        m.dial(STEEL, x+5.54*sin(a), 35+5.13*cos(a), 122, .67, 1.33, 6)
    m.bezel(BRASS, x, 127.28, [(39.81, 2.82), (41.97, 2.82), (42.37, 2.41)], 8)
    m.dial(STEEL, x, 42.24, 127.28, 1.99, .66, 12)
    m.screw(x, 42.91, 127.28)
    # Tre tubazioni di ritorno sul blocco di riscaldamento.
    for j, r in enumerate((1.11, .84, .67)):
        u, h = x+2.38*(j-1), 127.62-j*6
        m.dial(BRASS if j==0 else STEEL, u, 22, h, r*1.52, 2.71, 8)
        m.wire(BRASS, [(u, 24, h), (u, 26, h), (u, 28.41, h+.91),
                       (u, 30, 123.21+j*3.13), (u, 31.52, 124.36+j*3.39)], r, 10)
    # La leva è leggermente inclinata verso il banco, con pomolo di noce tornito.
    m.tube(STEEL, [(x+s*1.73, -38, 120.3, 1.38), (x+s*5.12, -43.2, 119.46, 1.69),
                   (x+s*5.32, -43.52, 119.42, 2.14), (x+s*6.59, -45.48, 119.1, 2.14)], 14)
    m.tube(WALNUT, [(x+s*6.51, -45.36, 119.15, 2.06), (x+s*8, -47.67, 118.79, 1.72),
                    (x+s*13.72, -56.47, 117.41, 2.51), (x+s*14.37, -57.47, 117.26, 2.39),
                    (x+s*14.87, -58.24, 117.14, 1.67)], 16)
    cup(m, x, 35, 102.21, s)
    # Riquadro incassato e comandi di estrazione.
    m.panel(DARK, x+s*4.11, 42.54, 146.26, 20.36, 2.31, 10.77, 1.24, .38, 5)
    for j in range(4):
        u = x+s*4.11+(j-1.5)*4.66
        m.dial(STEEL, u, 43.56, 145, 1.87, 1.17, 16)
        m.dial(BLACK, u, 44.68, 145, 1.54, .71, 16)
        m.panel(GLOW if j==1+s else TEAL, u, 43.73, 149.32, 3.46, .33, .77, .31)
        for k in range(1+j%2):
            m.panel(PAPER, u+k-.5*(j%2), 45.43, 145, .61, .22, .93, .26)


def steam(m, x, s):
    m.knob(x, 42, 146, 4.41, s*31, WALNUT, 22)
    m.bezel(BRASS, x, 134, [(29, 3.91), (36.21, 3.91), (36.74, 3.37)], 8)
    m.bezel(STEEL, x, 134, [(36.63, 2.42), (39.14, 2.42), (40.37, 1.71)], 16)
    m.wire(STEEL, [(x, 38, 133.11), (x, 38, 130.71), (x+s*1.17, 38.3, 128),
                   (x+s*5.48, 40, 125.16), (x+s*7, 41, 122.32),
                   (x+s*7, 41, 112), (x+s*8, 41.5, 109.7), (x+s*10, 43, 107.7)], .93, 12)
    for j in range(5):
        h = 114.13+j*1.37
        m.turn(BLACK, x+s*7, 41, [(h, 1.47), (h+.21, 1.61), (h+1.13, 1.56)], 12)
    m.tube(DARK, [(x+s*9.41, -42.54, 108.24, 1.36), (x+s*11, -43.76, 106.71, 1.33)], 10)


def machine(m):
    x = -69
    # Fianchi pressofusi. L'aggetto superiore protegge i gruppi, la base resta sottile.
    outline = [(8, 98), (8, 145), (8.53, 149), (11.54, 153), (15.64, 155.6),
               (20, 156.52), (38, 156.52), (41, 155.6), (43, 152.64), (43, 141),
               (42, 138), (39.11, 136.68), (30, 133), (26.11, 129), (25, 122),
               (25, 110), (26.41, 106), (31, 102.1), (44, 101.91), (44, 98)]
    for s in (-1, 1):
        for d in (14, 43):
            m.turn(DARK, x+s*39, d, [(94, 3.54), (94.94, 3.81), (98.18, 2.81)], 16)
        rows = [[(x+s*u, -d, z) for d, z in outline] for u in (45.54, 50.33)]
        m.loft(TEAL, rows if s>0 else rows[::-1], smooth=False)
        for k in range(10):
            z = 108.74+3*k
            m.rail(BLACK, (x+s*50.31, 12, z), (x+s*50.31, 21, z), .67)
        for d, z in ((12, 102), (15, 149), (37, 151), (37, 141)):
            m.rail(STEEL, (x+s*50.26, d, z), (x+s*50.74, d, z), .97, 8)
        m.slab(STEEL, x+s*44.81, 17.31, 119, 3.41, 15, 38, 1.36, .86)
    m.slab(DARK, x, 28.97, 99.29, 98, 42.41, 4.46, 3.17, .71)
    m.rim(STEEL, x, 34, 101.22, 94.11, 30.27, 3, 1.36, 1.37, 6, True)
    for i in range(-25, 26):
        m.slab(STEEL, x+i*1.74, 34, 101.94, .94, 28.43, .54, .41)
    m.slab(STEEL, x, 15.43, 119, 91.14, 14.81, 38, 2.17, .59)
    m.slab(TEAL, x, 25.56, 146.69, 93.79, 33.67, 20.36, 3.61, 1.57, 6)
    m.panel(STEEL, x, 42.01, 146, 91, .87, 15.67, 2.19, .26)
    m.slab(BLACK, x, 25.41, 157.43, 94.74, 32.11, 1.67, 3.62, .51)
    m.slab(GLOW, x, 27, 136.33, 70, 2, .61, .61, .26)
    for s in (-1, 1):
        brew(m, x+s*18.24, s)
        pressure(m, x+s*5.96, 42.19, 146, -37*s+13)
        steam(m, x+s*38.11, s)
        for u in (43, 34):
            for z in (140.21, 151.71):
                m.screw(x+s*u, 42.49, z)
        for d in (12, 39):
            for u in (43, 17):
                m.rail(STEEL, (x+s*u, d, 158), (x+s*u, d, 162), .67)
        # Condotti a vista e dadi di raccordo sullo scambiatore.
        u = x+s*31
        for z in (109, 129):
            m.dial(BRASS, u, 22.56, z, 2.11, 2.66, 8)
        m.wire(BRASS, [(u, 24.62, 109), (u, 28, 109), (u, 29.41, 110.57),
                       (u, 29.41, 127.37), (u, 28, 129), (u, 24.61, 129)], .91, 10)
    # Rubinetto centrale dell'acqua e parapetto dello scaldatazze.
    m.bezel(STEEL, x, 125.54, [(22.61, 3.67), (26.21, 3.67), (27, 2.46)], 12)
    m.wire(BRASS, [(x, 26, 125.54), (x, 32, 125.54), (x, 35.41, 123), (x, 35.41, 117.36)], .97)
    m.turn(DARK, x, 35.41, [(115.31, 1.54), (118, 1.54)], 12)
    m.rim(STEEL, x, 25.5, 161.21, 88, 28, 2.6, .99, 1.03, 5, True)
    for i in range(5):
        cup(m, x+(i-2)*16.84, 26, 158.26, 1 if i%2 else -1)


def grinder(m):
    x, d = 5, 21
    m.slab(BLACK, x, 26, 95.17, 27, 37, 2.34, 3.28, .52, 5)
    m.slab(STEEL, x, 26, 96.88, 26.1, 36.1, 1.23, 2.89, .41)
    m.slab(DARK, x, 16.5, 112.42, 20, 16, 31.34, 4.6, .91, 5)
    for s in (-1, 1):
        for j in range(7):
            m.rail(BLACK, (x+s*9.98, 13, 104+j*2.62), (x+s*9.98, 19, 104+j*2.62), .61, 8)
    m.turn(TEAL, x, d, [(117, 9.91), (118, 11.82), (126, 11.82),
                         (129, 10.44), (132, 10.38)], 26)
    # Ghiera micrometrica, riferimento fisso e pomello di blocco.
    m.turn(STEEL, x, d, [(130.71, 10.7), (131.41, 12.23), (136.44, 12.23), (137, 11.54)], 32)
    for j in range(36):
        a = pi*j/18
        u, v = x+12.17*cos(a), d+12.17*sin(a)
        m.rail(DARK, (u, v, 131.69), (u, v, 136.19 if j%3==0 else 134.21), .31, 6)
    m.panel(RED, x, 32.7, 129.74, 1.06, 3.38, 3.62, .48, .24)
    m.bezel(BLACK, x+9.71, 133.64, [(27, 1.43), (30.4, 1.43), (31.46, 2.24), (35, 2.24)], 16)
    # Tramoggia smaltata con finestra verticale di livello e chicchi visibili.
    m.turn(TEAL, x, d, [(136.77, 6.52), (138.91, 6.64), (146.71, 13.41),
                         (158.44, 13.41), (160.21, 12.91)], 36)
    m.turn(BLACK, x, d, [(159.88, 13.82), (161.33, 13.82), (162.43, 10.31),
                          (162.5, 3.12), (164.11, 2.17), (164.92, 1.68)])
    m.panel(BLACK, x, 34, 152.99, 8.44, 1.61, 13.49, 1.44, .39)
    m.rim(STEEL, x, 34.66, 152.99, 8.61, 13.51, 1.71, .66, .72, 4)
    for k in range(7):
        for j in range(3):
            u, z = x+(j-1)*2.12+.27*cos(k), 147.91+1.31*k+.24*sin(j)
            m.panel(WALNUT, u, 34.89, z, 1.91, .57, 1.14, .56, .26, 2, 17*(-1)**(j+k))
            m.panel(BLACK, u, 35.22, z, 1.31, .12, .17, tilt=17*(-1)**(j+k))
    m.panel(BLACK, x, 33.51, 122.46, 15, 7.31, 10, 1.66, .47)
    m.knob(x-3.77, 37.09, 122, 2.41, 46, TEAL, 12)
    m.dial(RED, x+3.38, 37, 121.26, 1.89, 1.06, 16)
    m.panel(GLOW, x+3.38, 37.21, 124.71, 4.64, .41, 1.11, .44)
    m.turn(STEEL, x, 34.67, [(112.61, 1.91), (113, 2.38), (117.69, 3.44)], 18)
    m.turn(STEEL, x, 34.67, [(97.42, 4.46), (106.21, 5.62), (106.21, 5.13), (98.31, 4.08)])
    for s in (-1, 1):
        m.wire(DARK, [(x+s*6, 24.31, 101.31), (x+s*6, 34, 101.31),
                      (x+s*4.68, 37.64, 101.31)], .58)


def lower_unit(m):
    # Tre moduli separati. Alla base del frigorifero ci sono le asole del condensatore.
    m.slab(BLACK, 0, 25, 3.86, 252, 50, 7.72, 1.19, .59)
    m.slab(WALNUT, 0, 27, 47.86, 263.62, 54, 80.28, 1.07, .42)
    m.slab(WOOD, 0, 32, 90.99, 270, 64, 6.02, 2.14, 1.14, 5)
    m.slab(DARK, 0, 29.27, 87.37, 264, 58.54, 1.36, .89, .24)
    m.panel(BLACK, 0, 54.41, 47.11, 258, .91, 79.51, 1.16, .36)
    for i in range(4):
        z = 17.72+19.69*i
        color = WALNUT if not i else TEAL
        m.panel(color, -82.15, 56.34, z, 92.74, 3.2, 18.92, 1.25, .48)
        m.handle(-82.15, 57.87, z, 18.11)
        m.tag(-111, 57.92, z, 16.44, 5.17)
        m.dial(BLACK, -44, 57.77, z, 1.62, .68, 16)
        m.screw(-44, 58.45, z, 89)
    m.panel(STEEL, 0, 56.44, 53.53, 69.19, 3.47, 63.49, 1.13, .59)
    m.panel(DARK, 0, 58.52, 79.14, 68.36, 1.01, 8.67, .84, .39)
    m.panel(BLACK, 20.86, 59.16, 79.14, 18.71, .96, 6.17, .53, .27)
    for i in range(2):
        x = 16.09+i*4.32
        for z in ((77.13, 81.15) if not i else (79.13,)):
            m.panel(GLOW, x, 59.68, z, 2.44, .23, .47)
        for s in (-1, 1):
            m.panel(GLOW, x+1.35*s, 59.68, 80.14, .44, .24, 1.53)
        for s in ((-1, 1) if not i else (1,)):
            m.panel(GLOW, x+1.35*s, 59.68, 78.17, .44, .24, 1.53)
    m.collar(GLOW, (24.91, -59.68, 80.47), (0, 1, 0), .87, .38, .23, 12)
    m.dial(RED, 27.83, 59.61, 79.22, .89, .39, 12)
    m.panel(DARK, 0, 56.44, 14.76, 69.19, 3.47, 13.14, .74, .31)
    for k in range(4):
        for s in (-1, 1):
            m.panel(BLACK, s*16.19, 58.23, 10.83+k*2.67, 29.1, .32, 1.34, .63)
    for z in (41, 67):
        m.dial(DARK, -27, 58.13, z, 1.61, 4.41, 16)
    m.rail(DARK, (-27, 62.31, 39), (-27, 62.31, 69), 1.48, 16)
    for i in range(2):
        x = 58.79+46.87*i
        m.panel(WALNUT, x, 56.21, 47, 46.41, 2.99, 77.14, 1.13, .46)
        u = 76.66+11.13*i
        for z in (51, 67):
            m.dial(STEEL, u, 57.62, z, .92, 3.29, 12)
        m.rail(DARK, (u, 60.76, 49), (u, 60.76, 69), 1.1)
    # Strofinaccio con orlo ripiegato, appeso al gancio sotto il banco.
    m.dial(DARK, 114, 57.56, 79.62, 1.23, 3.44, 16)
    m.dial(STEEL, 114, 60.91, 79.62, 1.66, .45, 16)
    sections = []
    for z, w in [(36, 11), (46, 10.72), (58, 9.46), (74, 5.2), (80.41, 1.61)]:
        row = [(114+u*w, -59.29+.92*sin(12*u), z+w*.11*sin(4*u))
               for u in [(j-9)/9 for j in range(19)]]
        sections.append([(x, y-.34, h) for x, y, h in row]+[(x, y+.34, h) for x, y, h in reversed(row)])
    m.loft("MI_Parete", sections)


def moka(m, x, d):
    # Ottagono, valvola di sicurezza, coperchio, leva e becco versatore.
    m.turn(STEEL, x, d, [(193.5, 6.81), (194.18, 7.33), (204, 5.94),
                         (205, 5.94), (215.13, 8.67), (216.31, 8.71)], 8)
    m.turn(BLACK, x, d, [(203.66, 6.21), (205.66, 6.26)], 8)
    m.turn(STEEL, x, d, [(216.11, 8.94), (216.91, 8.94), (218.91, 2.76)], 8)
    m.turn(BLACK, x, d, [(218.66, 1.41), (220.92, 1.92), (221.61, 1.54)], 8)
    m.dial(BRASS, x, d+6.11, 201.24, .81, 1.21, 8)
    m.dial(DARK, x, d+7.26, 201.24, .49, .24, 8)
    m.wire(BLACK, [(x+7, d, 214.11), (x+10.91, d, 214.11), (x+12.61, d, 212.21),
                   (x+11.31, d, 201), (x+10.31, d, 199.86)], 1.31)
    m.panel(STEEL, x+8.41, d, 216.12, 4.65, 3.13, 2.26, .73, .27)
    m.loft(STEEL, [[(x-u+r*cos(t), -d+r*sin(t), z) for t in (j*pi/4 for j in range(8))]
                   for z, u, r in [(207.33, 5.81, 1.38), (212.63, 8.22, 1.92),
                                    (216.36, 10.11, 1.86), (217.71, 11.74, 1.61)]])
    m.turn(BLACK, x-11.74, d, [(217.61, 1.23), (217.78, 1.23)], 8)


def stores(m):
    m.shelf(76.5, 192, 107, 32)
    moka(m, 43, 17)
    # Coppia di confezioni di caffè sigillate con graffette e valvole di sfiato.
    for j, mat in enumerate((PAPER, TEAL)):
        x = 70+19.81*j
        m.loft(mat, [[(x+w*cos(j*pi/8), -16+r*sin(j*pi/8), z)
                      for j in range(16)] for z, w, r in [(193.5, 7.8, 6.29), (196, 8.41, 7.46),
                      (214.11, 8.91, 7.44), (219.22, 9.26, 2.4), (222, 9.36, 1.14)]])
        m.panel(DARK, x, 16, 222.16, 19.2, 2.84, 2.33, .97, .43)
        for s in (-1, 1):
            m.screw(x+s*6.41, 17.45, 222.16)
        m.dial(WALNUT if j==0 else BLACK, x, 21.83, 208, 4.76, 1.99, 24)
        m.panel(OCHRE if not j else MILK, x, 23.9, 208, 4, .38, 6.6, 1.96, .14, 6, 25)
        m.panel(WALNUT, x, 24.17, 208, .45, .26, 6.69, tilt=25)
        m.tag(x, 23.39, 199, 10.11, 4.66)
        m.dial(BLACK, x, 21.21, 216.77, .98, 1.24, 14)
    # Bicchieri da asporto impilati e dispenser con una paletta già estratta.
    for i in range(9):
        z = 193.5+i*1.41
        m.turn(PAPER, 108.41, 13, [(z, 4.3), (z+11.44, 5.61),
                                  (z+11.69, 5.37), (z+1.41, 4.02)], 16)
        m.collar(TEAL, (108.41, -13, z+11.29), (0, 0, 1), 5.81, 5.42, .61, 16)
    m.turn(STEEL, 120.71, 22, [(193.5, 4.44), (204, 4.44), (204, 3.91), (194, 3.91)], 16)
    for i in range(9):
        t = i*pi/4.5
        m.slab(WOOD, 120.71+2.56*cos(t), 22+2.56*sin(t), 201+i%3, .81, .44, 14+2*(i%3), .16)


def pitcher(m):
    x, d = -7, 55.67
    m.slab(BLACK, 0, d, 94.41, 35, 15.5, .82, 2.1, .31)
    for j in range(16):
        m.slab(DARK, -15.75+2.11*j, d, 94.89, .41, 13, .21, .19)
    # Beccuccio ricavato dall'orlo piegato della lattiera.
    m.loft(STEEL, [[(x+r*cos(t)+p*max(0, cos(t))**21, -d+r*sin(t),
                     z+p*.36*max(0, cos(t))**8) for t in (j*pi/16 for j in range(32))]
                   for z, r, p in [(94.9, 5.36, 0), (95.71, 6.11, 0), (102, 5.83, 0),
                                   (106, 5.31, 1.56), (108, 5.41, 2.73),
                                   (108, 5.06, 2.73), (106, 4.97, 1.56),
                                   (102, 5.49, 0), (96.01, 5.77, 0)]])
    m.wire(STEEL, [(x-5.06, d, 106), (x-8, d, 106), (x-9.16, d, 104.11),
                   (x-9.16, d, 98), (x-5.73, d, 97)], .69)
    m.turn(MILK, x, d, [(100, 5.48), (101, 5.52)], 24)
    m.turn(STEEL, 9, d, [(94.91, 4.11), (96.23, 4.11), (97.43, 2.41)])
    m.turn(WALNUT, 9, d, [(97.34, 2.66), (100, 1.94), (102.13, 3.34),
                           (104, 3.33), (105, 2.45), (105.31, 1.07)])


def tray(m):
    m.slab(WALNUT, 78, 41, 94.81, 78, 37, 1.62, 4.32, .44, 5)
    m.rim(DARK, 78, 41, 95.48, 78, 37, 4.31, 1.12, 2.23, 5, True)
    for s in (-1, 1):
        m.wire(STEEL, [(78+s*u, d, z) for u, d, z in
                       [(38.4, 33, 96), (39.14, 33, 99.22), (40.14, 34, 100.21),
                        (40.14, 48, 100.21), (39.14, 49, 99.22), (38.4, 49, 96)]], .61)
    for x, d, s in ((56, 34, -1), (99, 41, 1)):
        cup(m, x, d, 95.62, s, True)
        m.rail(STEEL, (x+10*s, d-6, 95.93), (x+10*s, d+6, 95.93), .36)
        m.slab(STEEL, x+10*s, d-6, 95.97, 2.68, 4.36, .83, 1.3, .39, 6)
    # Frollini sul piattino. Il bordo ondulato nasce dalla stessa pasta.
    m.turn(MILK, 77, 38, [(95.62, 6.2), (96.71, 10.31), (97.23, 10.41),
                          (97.43, 9.89), (96.39, 6.16)], 32)
    for j in range(3):
        x, d, z = 77+4.57*cos(j*2.094), 38+4.56*sin(j*2.094), 96.39
        m.loft(OCHRE, [[(x+r*cos(t), -d+r*sin(t), z+h)
                        for t in (k*pi/24 for k in range(48)) for r in [radius+.23*sin(12*t)]]
                       for h, radius in [(0, 3.24), (.33, 3.47), (1.14, 3.47), (1.49, 3.24)]])
        for k in range(6):
            t = k*pi/3
            m.turn(WALNUT, x+2*cos(t), d+2*sin(t), [(97.74, .44), (98.11, .26)], 8)
    for i in range(4):
        m.slab(PAPER, 56+i*.23, 51, 95.78+i*.31, 18, 8.31, .32, .28, yaw=2*i)
    for j in range(2):
        m.slab(TEAL if j else "MI_Parete", 54+6*j, 51.26, 97.29, 4.71, 6, .81, .67, .28)
        m.slab(PAPER, 54+6*j, 51.26, 97.72, 3.43, .81, .21)


def bottle(m, x, d, mat):
    m.turn(mat, x, d, [(94, 4.43), (94.62, 5.13), (112, 5.13), (114, 4.33),
                       (115.63, 2.22), (117, 2.21)], 20)
    m.turn(BLACK, x, d, [(116.7, 2.66), (118.43, 2.66), (118.7, 1.11), (121.11, 1.11)], 16)
    m.wire(STEEL, [(x, d, 120), (x, d, 122), (x-1.42, d, 123.11),
                   (x-6, d, 123.11), (x-7.17, d, 121.26)], .69)
    m.dial(DARK, x, d+4.33, 103.22, 4.07, 1.13, 20)
    m.dial(OCHRE, x, d+5.33, 103.22, 3.36, .41, 20)
    for j in range(3):
        m.panel(BLACK, x, d+5.79, 104.41-j, 4-j*.51, .19, .37)


def build(name):
    m = Joinery()
    lower_unit(m)
    m.panel(DARK, 0, 1.83, 138, 262.53, 3.66, 88, .92, .36)
    for j in range(8):
        for k in range(11+j%2):
            x = (k-5-.5*(j%2))*23.83
            short = j%2 and k in (0, 11)
            if short:
                x += 5.96 if not k else -5.96
            m.panel(MILK, x, 4.21, 99.5+11*j, 11.57 if short else 23.49,
                    1.22, 10.73, .66, .23, 1)
    m.panel(TEAL, -50, 4.62, 199, 144, 9.24, 24.14, 1.14, .33)
    for x in (-118, 18):
        m.screw(x, 9.24, 199)
    m.slab(GLOW, -50, 5.41, 186.68, 136, 2.34, .52, .69, .16)
    m.panel(WALNUT, 73, 7.83, 146, 78, 6.14, 70.83, 1.76, .45)
    m.panel(BLACK, 73, 11.43, 146, 75.14, 1.08, 68.1, 1.21, .29)
    for z, w in [(158, 53), (122, 26)]:
        m.panel(PAPER, 73, 12, z, w, .46, .5)
    for s in (-1, 1):
        m.panel(STEEL, 73+s*31, 12.31, 179, 6, 1.64, 6.08, 1.16, .41)
        m.screw(73+s*31, 13.08, 179)
    stores(m)
    machine(m)
    grinder(m)
    pitcher(m)
    tray(m)
    bottle(m, 123, 16, WALNUT)
    bottle(m, 24, 17, TEAL)
    return m.finish(name, 95000)


if __name__ == "__main__":
    export_static(__file__, build)
