"""Il banco della pausa. Linea inox a due gruppi, scorte e frigorifero sottopiano."""
import sys
from math import cos, sin, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comune import export_static
from banco_ala import Joinery, WALNUT, WOOD, DARK, BLACK, GLOW, TEAL, PAPER, OCHRE, RED, STEEL

MILK = "MI_Ceramica"


def espresso(m, x, d, z, s, saucer=False):
    if saucer:
        m.turn(MILK, x, d, [(z, 4), (z+.7, 6), (z+1.36, 7.4), (z+1.62, 7.37),
                            (z+1.72, 6.99), (z+.75, 4.12), (z+.61, 3.26)], 24)
        m.collar(STEEL, (x, -d, z+1.69), (0, 0, 1), 7.16, 6.96, .13)
        z += .61
    m.turn(MILK, x, d, [(z, 2.15), (z+.68, 2.13), (z+1.31, 3.04), (z+2.32, 3.59),
                        (z+4.95, 4.07), (z+5.44, 4.13), (z+5.58, 3.93),
                        (z+5.38, 3.71), (z+2.3, 3.24), (z+1.04, 1.94)], 24)
    m.collar(TEAL, (x, -d, z+4.1), (0, 0, 1), 4.05, 3.86, .62)
    m.wire(MILK, [(x+s*u, d, z+t) for u, t in
                  [(3.67, 4.35), (5, 4.78), (5.82, 4.61), (6.2, 4.1),
                   (6.12, 3.24), (5.24, 2.17), (4.39, 1.87), (3.16, 1.92)]], .47)
    if saucer:
        m.turn(OCHRE, x, d, [(z+4.11, 3.5), (z+4.39, 3.62)])
        m.turn(WALNUT, x, d, [(z+4.34, 3.14), (z+4.45, 2.97)])


def group(m, x, s):
    m.turn(DARK, x, 34, [(120, 4.54), (122, 5.41), (129, 5.41), (130, 6.55), (134, 6.55)])
    for z, r in [(119, 5.4), (124.2, 6.37), (128.4, 6.14)]:
        m.turn(STEEL, x, 34, [(z, r-.36), (z+.35, r), (z+1.44, r), (z+1.8, r-.36)], 20)
    m.turn(STEEL, x, 34, [(115.9, 1.86), (117, 1.86), (118.7, 4.98), (119.4, 5.02)])
    m.wire(STEEL, [(x-2, 34, 113.8), (x-2, 34, 115), (x, 34, 116.49),
                   (x+2, 34, 115), (x+2, 34, 113.8)], .72)
    m.rail(STEEL, (x+s*3, 36, 121), (x+s*9, 40, 120.5), 1.19)
    m.tube(BLACK, [(x+s*7, -38.67, 120.7, 1.26), (x+s*9, -40, 120.5, 1.92),
                   (x+s*18.6, -46.4, 119.66, 2.04), (x+s*19.6, -47, 119.6, 1.48)], 14)
    # Selettore volumetrico retroilluminato con quattro dosi preimpostate.
    m.panel(BLACK, x, 42, 144, 18.1, 2.26, 10.77, 1.24, .38, 5)
    for i in range(4):
        a = x+(i-1.5)*3.94
        m.dial(STEEL, a, 43.09, 142.6, 1.67, .78, 16)
        m.dial(TEAL, a, 43.81, 142.6, 1.34, .48, 16)
        m.panel(GLOW if i == 1+s else DARK, a, 43.17, 146.8, 2.66, .32, .94, .36)
        for k in range(i%2+1):
            m.panel(PAPER, a+k-.5*(i%2), 44.37, 142.66, .49, .19, .98, .21)
    espresso(m, x, 34, 102, s)


def machine(m):
    # Scocca a ponte su colonne con griglie di aspirazione laterali.
    x = -67
    for s in (-1, 1):
        for d in (15, 41):
            m.turn(DARK, x+s*39, d, [(94, 3.62), (95.1, 3.84), (97.46, 2.74)], 16)
        m.slab(TEAL, x+43*s, 20, 118, 10, 20, 43, 2.19, .79, 6)
        for k in range(9):
            m.rail(BLACK, (x+s*47.94, 14, 107+k*2.7), (x+s*47.94, 26, 107+k*2.7), .59)
        m.panel(STEEL, x+43*s, 30.21, 118, 6.71, 1.24, 31.7, 1.36, .51)
        for z in (105, 129):
            m.screw(x+s*43, 30.83, z)
        for j in range(7):
            m.panel(DARK, x+43*s, 30.92, 111+j*2.11, 4.15, .31, .76, .31)
        m.slab(DARK, x+s*48.84, 25.65, 144, 2.5, 33, 24.79, 1.21, .71)
    m.slab(STEEL, x, 28, 99, 97, 39.9, 4.8, 1.77, .77, 6)
    m.slab(DARK, x, 34, 101.55, 84, 23, .46, 2)
    for i in range(-23, 24):
        m.slab(STEEL, x+i*1.72, 34, 101.81, .92, 20, .38, .43)
    m.slab(STEEL, x, 16.2, 120, 78, 13, 38, 1.91, .78)
    for d in (24, 27):
        m.rail(DARK, (x-42, d, 104), (x+42, d, 104), .61)
    m.slab(TEAL, x, 25.65, 144, 98, 31.3, 23, 2.78, 1.3, 5)
    m.slab(STEEL, x, 25.65, 156, 95, 29, 1.74, 2.64, .56, 6)
    m.slab(GLOW, x, 26, 132.4, 70, 2.59, .66, .88, .21)
    m.rim(STEEL, x, 25.65, 158.99, 92, 26, 2.16, .91, 1.24, 5, True)
    for s in (-1, 1):
        for dx in (12, 36):
            m.rail(STEEL, (x+s*dx, 38.12, 156.71), (x+s*dx, 38.12, 159.74), .64)
            m.rail(STEEL, (x+s*dx, 13.14, 156.71), (x+s*dx, 13.14, 159.74), .64)
        group(m, x+s*16, s)
        # Rubinetto del vapore a rosetta con cannello e isolante corrugato.
        a = x+s*34
        m.dial(STEEL, a, 40.46, 144, 3.65, 2.86)
        m.dial(BLACK, a, 43, 144, 3.12, 3)
        for j in range(7):
            m.dial(BLACK, a+3*cos(j*2*pi/7), 43.4, 144+3*sin(j*2*pi/7), 1.21, 2.24, 10)
        m.dial(STEEL, a, 45.81, 144, 1.49, .7, 14)
        m.wire(STEEL, [(a, 34, 133), (a, 34, 129), (a+s*7, 36, 124),
                       (a+s*9, 37, 120), (a+s*9, 37, 110), (a+s*11, 38, 108)], 1.02, 10)
        for j in range(4):
            m.turn(BLACK, a+s*9, 37, [(113+j*1.6, 1.51), (114.32+j*1.6, 1.51)], 12)
    m.dial(DARK, x, 41, 144, 8.01, 1.43, 32)
    m.dial(PAPER, x, 42.4, 144, 6.79, .84, 32)
    m.collar(STEEL, (x, -43.1, 144), (0, -1, 0), 7.91, 6.63, 1.53, 32)
    for j in range(-9, 10):
        a = j*pi/12
        m.panel(RED if j>5 else DARK, x+5.43*sin(a), 43.29, 144+5.43*cos(a),
                .32, .19, 1.42 if j%3 == 0 else .87, tilt=15*j)
    m.panel(BLACK, x+1.37, 43.56, 145.64, .62, .32, 6.41, tilt=40)
    m.dial(STEEL, x, 43.62, 144, 1.03, .36)
    for dx in (-34, -22, 23, 35):
        espresso(m, x+dx, 25, 156.87, 1)


def grinder(m):
    x, d = 4, 22
    m.slab(DARK, x, 28, 95.48, 24, 31, 2.96, 6, 1)
    m.turn(TEAL, x, d, [(96.84, 10.79), (99, 10.62), (102, 8.93), (123, 8.22),
                         (127, 9.94), (129, 9.86), (130, 7.34)])
    m.turn(STEEL, x, d, [(129, 8.1), (129.5, 9.45), (133.1, 9.45), (133.6, 7.87)])
    for j in range(28):
        a = j*pi/14
        m.rail(DARK, (x+9.34*cos(a), d+9.34*sin(a), 129.74),
               (x+9.34*cos(a), d+9.34*sin(a), 132.94), .34, 6)
    m.turn(WALNUT, x, d, [(133.45, 6.32), (144, 12.63), (153, 12.63), (155, 11.92)], 32)
    m.turn(BLACK, x, d, [(154.64, 13.04), (156.62, 13.04), (157.4, 10.2), (157.54, 3),
                         (159, 2.54), (159.76, 1.65)])
    m.panel(STEEL, x, 34, 119, 9, 8, 9, 2.29, .68)
    m.turn(BLACK, x, 34, [(110.71, 2.16), (114.83, 3.91)])
    m.turn(STEEL, x, 34, [(96.96, 4.12), (106, 5.4), (106, 4.98), (97.75, 3.78)])


    # Finestre di controllo sulla tramoggia e spia di servizio.
    for j in range(3):
        m.panel(PAPER, x+3, d+12.19, 146+j*2.44, 2.27, .33, .38)
    m.panel(BLACK, x, 38.12, 119, 7.24, .47, 6.38, 1.21, .14)
    m.dial(RED, x-1.61, 38.24, 118.36, 1.11, .73, 16)
    m.dial(GLOW, x+1.47, 38.24, 118.36, .71, .66, 12)
    m.panel(PAPER, x, 38.39, 120.81, 4.88, .21, .47)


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


def stores(m):
    # Mensola con tre barattoli etichettati e un pacco di caffè a soffietto.
    m.shelf(76.5, 192, 107, 32)
    for j, mat in enumerate((TEAL, MILK, WALNUT)):
        x = 43+j*23
        m.turn(mat, x, 17, [(193.5, 8.22), (194.4, 9.41), (214, 9.41), (214.77, 8.92)], 28)
        m.turn(DARK, x, 17, [(214.51, 9.79), (216.31, 9.79), (216.81, 8.9)], 24)
        m.panel(DARK, x, 26, 204, 12, 1.21, 8.32, 1.21, .29)
        m.tag(x, 26.53, 204, 10.41, 6.19)
    x = 116
    m.loft(PAPER, [[(x+w*cos(j*pi/8), -16+r*sin(j*pi/8), z)
                    for j in range(16)] for z, w, r in [(193.5, 8.52, 6.29), (196, 9.13, 7.46),
                    (213.64, 9.04, 7.44), (219.22, 9.87, 2.4), (222, 10.01, 1.14)]])
    m.panel(TEAL, x, 16, 222.16, 20.45, 2.84, 2.33, .97, .43)
    m.dial(WALNUT, x, 21.83, 205, 5.14, 1.99, 24)
    m.panel(OCHRE, x, 23.9, 205, 4, .38, 6.6, 1.96, .14, 6, 25)
    m.panel(WALNUT, x, 24.17, 205, .45, .26, 6.69, tilt=25)


def counter(m):
    # Lattiera con manico, pressino e tappetino.
    x, d = -15, 54
    m.slab(BLACK, x, d, 94.41, 39, 16, .82, 2.1, .31)
    m.turn(STEEL, x-7, d, [(94.82, 5.62), (96, 6.45), (107, 5.41),
                             (107, 5.01), (95.84, 5.91)])
    m.wire(STEEL, [(x-12, d, 105), (x-15, d, 105), (x-16, d, 104.11),
                   (x-16, d, 98), (x-13, d, 97)], .69)
    m.turn(STEEL, x+9, d, [(94.82, 4.11), (96.23, 4.11), (97.43, 2.41)])
    m.turn(WALNUT, x+9, d, [(97.34, 2.66), (100, 1.94), (102.13, 3.34),
                             (104, 3.33), (105, 2.45), (105.31, 1.07)])
    m.slab(WALNUT, 77, 41, 94.81, 79, 36, 1.62, 3.32, .44, 5)
    m.rim(DARK, 77, 41, 95.48, 79, 36, 3.31, 1.12, 2.23, 5, True)
    for x, d, s in ((57, 34, -1), (94, 45, 1)):
        espresso(m, x, d, 95.62, s, True)
        m.rail(STEEL, (x+10*s, d-6, 95.93), (x+10*s, d+6, 95.93), .36)
        m.slab(STEEL, x+10*s, d-6, 95.97, 2.68, 4.36, .83, 1.3, .39, 6)
    m.turn(MILK, 76, 34, [(95.62, 4.12), (97, 6.4), (100, 7), (103, 6.03), (104, 5.66)])
    m.turn(STEEL, 76, 34, [(103.96, 6.15), (104.86, 6.06), (105.6, 2.17),
                           (106.8, 1.13), (107.36, 1.64), (108, .9)])
    for i in range(4):
        m.slab(PAPER, 63+i*.23, 51, 95.78+i*.31, 18, 8.31, .32, .28, yaw=2*i)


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
                    1.22, 10.73, .66, .23)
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
    counter(m)
    return m.finish(name, 65000)


if __name__ == "__main__":
    export_static(__file__, build)
