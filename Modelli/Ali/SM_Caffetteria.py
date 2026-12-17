"""Bar dello studio. Macchina a leva a due gruppi, macinino, tazzine e menu del giorno."""
import sys
from math import cos, sin, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comune import export_static
from banco_ala import Joinery, WALNUT, WOOD, GOLD, DARK, BLACK, GLOW, TEAL, PAPER, OCHRE, RED

MILK, STEEL, HONEY = "MI_Ceramica", "MI_Alluminio", "MI_Miele"


def espresso(m, x, d, z, s, saucer=False):
    if saucer:
        m.turn(MILK, x, d, [(z, 4), (z+.7, 6), (z+1.36, 7.4), (z+1.62, 7.37),
                            (z+1.72, 6.99), (z+.75, 4.12), (z+.61, 3.26)], 24)
        m.collar(GOLD, (x, -d, z+1.69), (0, 0, 1), 7.16, 6.96, .13)
        z += .61
    m.turn(MILK, x, d, [(z, 2.15), (z+.68, 2.13), (z+1.31, 3.04), (z+2.32, 3.59),
                        (z+4.95, 4.07), (z+5.44, 4.13), (z+5.58, 3.93),
                        (z+5.38, 3.71), (z+2.3, 3.24), (z+1.04, 1.94)], 24)
    m.collar(TEAL, (x, -d, z+4.1), (0, 0, 1), 4.05, 3.86, .62)
    m.wire(MILK, [(x+s*u, d, z+t) for u, t in
                  [(3.67, 4.35), (5, 4.78), (5.82, 4.61), (6.2, 4.1),
                   (6.12, 3.24), (5.24, 2.17), (4.39, 1.87), (3.16, 1.92)]], .47)
    if saucer:
        m.turn(HONEY, x, d, [(z+4.11, 3.5), (z+4.39, 3.62)])
        m.turn(WALNUT, x, d, [(z+4.34, 3.14), (z+4.45, 2.97)])


def group(m, x, s):
    m.turn(DARK, x, 34, [(120, 4.54), (122, 5.41), (129, 5.41), (130, 6.55), (134, 6.55)])
    for z, r in [(119, 5.4), (124.2, 6.37), (128.4, 6.14)]:
        m.turn(STEEL, x, 34, [(z, r-.36), (z+.35, r), (z+1.44, r), (z+1.8, r-.36)], 20)
    m.turn(GOLD, x, 34, [(115.9, 1.86), (117, 1.86), (118.7, 4.98), (119.4, 5.02)])
    m.wire(STEEL, [(x-2, 34, 113.8), (x-2, 34, 115), (x, 34, 116.49),
                   (x+2, 34, 115), (x+2, 34, 113.8)], .72)
    m.rail(STEEL, (x+s*3, 36, 121), (x+s*9, 40, 120.5), 1.19)
    m.tube(BLACK, [(x+s*7, -38.67, 120.7, 1.26), (x+s*9, -40, 120.5, 1.92),
                   (x+s*18.6, -46.4, 119.66, 2.04), (x+s*19.6, -47, 119.6, 1.48)], 14)
    # Perno frontale, levetta d'erogazione e rondelle.
    m.dial(GOLD, x, 40.2, 144, 5.32, 2.6, 24)
    m.dial(DARK, x, 42.64, 144, 4.39, 2.13)
    m.dial(STEEL, x, 44.69, 144, 2.53, 1.36)
    m.screw(x, 46, 144)
    m.rail(STEEL, (x, 43.76, 144), (x+s*5, 43.76, 157), 1.23)
    m.tube(BLACK, [(x+s*4.3, -43.76, 155.18, 1.31), (x+s*5.7, -43.76, 158.82, 2.08),
                   (x+s*7.9, -43.76, 164.54, 2.01), (x+s*8.46, -43.76, 166, 1.39)], 14)
    espresso(m, x, 34, 102, s)


def machine(m):
    x = -56
    for s in (-1, 1):
        for d in (15, 41):
            m.turn(DARK, x+s*39, d, [(94, 3.62), (95.1, 3.84), (97.46, 2.74)], 16)
        m.slab(RED, x+43*s, 20, 118, 10, 20, 43, 4.57, 1.76, 6)
        for k in range(7):
            m.rail(GOLD, (x+s*47.94, 16, 108+k*3.1), (x+s*47.94, 24, 108+k*3.1), .53)
    m.slab(RED, x, 28, 99, 97, 39.9, 4.8, 6, 1.32, 6)
    m.slab(DARK, x, 34, 101.55, 84, 23, .46, 2)
    for i in range(-23, 24):
        m.slab(STEEL, x+i*1.72, 34, 101.81, .92, 20, .38, .43)
    m.slab(STEEL, x, 16.2, 120, 78, 13, 38, 3, 1)
    m.slab(RED, x, 25.65, 144, 98, 31.3, 23, 9.73, 4.77, 9)
    m.slab(STEEL, x, 25.65, 156, 95, 29, 1.74, 8.3, .56, 6)
    for z in (136.73, 150.69):
        m.rim(GOLD, x, 25.65, z, 98.42, 31.75, 10, .85, .96, 7, True)
    m.rim(STEEL, x, 25.65, 158.99, 92, 26, 6.83, .91, 1.24, 6, True)
    for s in (-1, 1):
        for dx in (12, 36):
            m.rail(STEEL, (x+s*dx, 38.12, 156.71), (x+s*dx, 38.12, 159.74), .64)
        group(m, x+s*16, s)
        # Rubinetto del vapore a rosetta con cannello e isolante corrugato.
        a = x+s*34
        m.dial(STEEL, a, 40.46, 144, 3.65, 2.86)
        m.dial(BLACK, a, 43, 144, 3.12, 3)
        for j in range(7):
            m.dial(BLACK, a+3*cos(j*2*pi/7), 43.4, 144+3*sin(j*2*pi/7), 1.21, 2.24, 10)
        m.dial(GOLD, a, 45.81, 144, 1.49, .7, 14)
        m.wire(STEEL, [(a, 34, 133), (a, 34, 129), (a+s*7, 36, 124),
                       (a+s*9, 37, 120), (a+s*9, 37, 110), (a+s*11, 38, 108)], 1.02, 10)
        for j in range(4):
            m.turn(BLACK, a+s*9, 37, [(113+j*1.6, 1.51), (114.32+j*1.6, 1.51)], 12)
    m.dial(DARK, x, 41, 144, 8.01, 1.43, 32)
    m.dial(PAPER, x, 42.4, 144, 6.79, .84, 32)
    m.collar(GOLD, (x, -43.1, 144), (0, -1, 0), 7.91, 6.63, 1.53, 32)
    for j in range(-9, 10):
        a = j*pi/12
        m.panel(RED if j>5 else DARK, x+5.43*sin(a), 43.29, 144+5.43*cos(a),
                .32, .19, 1.42 if j%3 == 0 else .87, tilt=15*j)
    m.panel(BLACK, x+1.37, 43.56, 145.64, .62, .32, 6.41, tilt=40)
    m.dial(GOLD, x, 43.62, 144, 1.03, .36)
    for dx in (-30, -14, 14, 30):
        espresso(m, x+dx, 25, 156.87, 1)


def grinder(m):
    x, d = 13, 24
    m.slab(DARK, x, 28, 95.48, 24, 31, 2.96, 6, 1)
    m.turn(TEAL, x, d, [(96.84, 10.79), (99, 10.62), (102, 8.93), (123, 8.22),
                         (127, 9.94), (129, 9.86), (130, 7.34)])
    m.turn(GOLD, x, d, [(129, 8.1), (129.5, 9.45), (133.1, 9.45), (133.6, 7.87)])
    for j in range(28):
        a = j*pi/14
        m.rail(DARK, (x+9.34*cos(a), d+9.34*sin(a), 129.74),
               (x+9.34*cos(a), d+9.34*sin(a), 132.94), .34, 6)
    m.turn(HONEY, x, d, [(133.45, 6.32), (144, 12.63), (153, 12.63), (155, 11.92)], 32)
    m.turn(BLACK, x, d, [(154.64, 13.04), (156.62, 13.04), (157.4, 10.2), (157.54, 3),
                         (159, 2.54), (159.76, 1.65)])
    m.panel(STEEL, x, 34, 119, 9, 8, 9, 2.29, .68)
    m.turn(BLACK, x, 36, [(110.71, 2.16), (114.83, 3.91)])
    m.turn(STEEL, x, 36, [(96.96, 4.12), (106, 5.4), (106, 4.98), (97.75, 3.78)])


def build(name):
    m = Joinery()
    m.panel(WALNUT, 0, 3, 118, 254, 6, 224, 29, 1.26, 10)
    m.panel(TEAL, 0, 6.6, 147, 242, 1.54, 155, 25, .48, 9)
    m.rim(GOLD, 0, 7.34, 147, 237, 150, 22.5, 1.18, .45, 10)
    m.slab(DARK, 0, 23, 5, 228, 46, 10, 10, 1)
    m.slab(WALNUT, 0, 25.5, 49, 246, 51, 78, 13, 1.84, 8)
    for x in range(-108, 109, 4):
        m.rail(WOOD, (x, 50.71, 15), (x, 50.71, 82), 1.48, 8)
    for s in (-1, 1):
        for j in range(1, 10):
            a = j*pi/19
            x, d = s*(110+12.82*sin(a)), 38+12.82*cos(a)
            m.rail(WOOD, (x, d, 15), (x, d, 82), 1.39, 8)
        for j in range(7):
            m.rail(WOOD, (123*s, 10+j*4, 15), (123*s, 10+j*4, 82), 1.42, 8)
    for z in (14, 82):
        m.rim(GOLD, 0, 26.5, z, 249, 52.3, 14.33, 2.19, 1.23, 8, True)
    m.slab(MILK, 0, 27.93, 91, 260, 55.86, 6, 15, 1.39, 9)
    m.rim(GOLD, 0, 27.97, 90.01, 260.38, 55.94, 15.18, .66, 1.37, 9, True)
    m.canopy(0, 222, 224, 42, 14)
    m.panel(WALNUT, 0, 8.11, 199, 186, 2.25, 28, 13, .86, 8)
    m.rim(GOLD, 0, 9.1, 199, 183, 25, 11.5, .61, .61)
    for s in (-1, 1):
        for j in range(4):
            m.panel(GOLD, s*(70+j*4), 9.5, 199, 1.69, .94, 16-j*3, .81)
    machine(m)
    grinder(m)
    # Lavagna e ripiano per lo zucchero e i due espressi già serviti.
    m.panel(WOOD, 73, 9, 146, 78, 4, 74, 8, .91, 7)
    m.panel(BLACK, 73, 11.43, 146, 73, 1.08, 69, 6, .29, 6)
    m.rim(GOLD, 73, 11.92, 146, 71, 67, 5, .47, .36, 6)
    for z, w in [(158, 53), (122, 26)]:
        m.panel(GOLD, 73, 12, z, w, .46, .71)
        for s in (-1, 1):
            m.panel(GOLD, 73+s*(w/2+2.74), 12, z, 2.11, .46, 2.11, tilt=45)
    m.slab(TEAL, 78, 33, 94.66, 72, 31, 1.32, 10, .53, 6)
    m.rim(GOLD, 78, 33, 95.11, 72, 31, 10, .74, 1.42, 6, True)
    for x in (56, 99):
        espresso(m, x, 33, 95.32, 1, True)
    m.turn(MILK, 77, 33, [(95.32, 4.12), (97, 6.4), (100, 7), (103, 6.03), (104, 5.66)])
    m.turn(GOLD, 77, 33, [(103.96, 6.15), (104.86, 6.06), (105.6, 2.17),
                          (106.8, 1.13), (107.36, 1.64), (108, .9)])
    return m.finish(name, 50000)


if __name__ == "__main__":
    export_static(__file__, build)
