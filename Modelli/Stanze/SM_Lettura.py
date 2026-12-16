"""Piantana da lettura, con noce tornito e paralume plissettato."""

import sys
from math import cos, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


BRASS = "MI_Ottone"
WOOD = "MI_Legno"
INK = "MI_Metallo"
SILK = "MI_Opale"


def trim(m, z, radius):
    """Orlo cucito su una fascia di noce. Il filo passa sopra il telaio di ottone."""
    m.collar(WOOD, (0, 0, z), (0, 0, 1), radius, radius-1.11, 2.26, 144)
    for sign in (-1, 1):
        m.collar(BRASS, (0, 0, z+.99*sign), (0, 0, 1), radius+.05, radius-.23, .24, 144)
    for i in range(72):
        a = (i+.5)*tau/72
        m.tube(BRASS, [((radius+r)*cos(a+t), (radius+r)*sin(a+t), z+h, .097)
                       for t, h, r in ((-.019,-.64,-.08), (-.015,-.59,.08),
                                       (.015,.59,.08), (.019,.64,-.08))], 6)


def build(name):
    m = Model()

    def turn(slot, profile, n=64):
        m.tube(slot, [(0, 0, z, r) for z, r in profile], n)

    # Zoccolo zavorrato e piede di noce tornito con due filetti a contrasto.
    turn(INK, [(0, 16), (.16, 16.4), (.68, 16.4), (.93, 16)], 96)
    turn(WOOD, [(.81, 17.1), (1.05, 17.7), (1.32, 18), (2.43, 18), (2.8, 17.8),
                (3.15, 17.3), (3.45, 16.5), (3.84, 11), (4.38, 6), (4.55, 4.65)], 96)
    m.collar(BRASS, (0, 0, 1.77), (0, 0, 1), 18.06, 17.8, .32, 96)
    turn(BRASS, [(4.35, 5.2), (4.65, 5.2), (4.8, 4.95), (4.88, 3.64), (5.14, 3.42),
                 (7.85, 3.42), (8, 3.25)])
    turn(WOOD, [(7.86, 3.25), (10, 3.06), (14, 3.25), (20, 3.42),
                (32, 3.29), (48, 2.92), (68, 2), (81, 1.78), (83, 1.68)])
    turn(BRASS, [(82.9, 1.84), (83.22, 1.96), (85.6, 1.96), (85.82, 1.78),
                 (85.88, 1.18), (86.1, 1.04), (124.6, 1.04)])
    for z in (83.78, 84.28, 84.78):
        m.collar(INK, (0, 0, z), (0, 0, 1), 1.98, 1.85, .12, 48)
    # Rotella di serraggio sul giunto telescopico. Le godronature prendono luce di taglio.
    m.rod(INK, (0,-1.7,84.34), (0,-3.22,84.34), .44, 20)
    m.tube(BRASS, [(0,y,84.34,r) for y,r in (
        (-2.62,1.04),(-2.78,1.29),(-3.54,1.29),(-3.68,1.09),(-3.72,.70))], 40)
    for i in range(20):
        a = i*tau/20
        x,z = 1.28*cos(a),84.34+1.28*sin(a)
        m.rod(BRASS, (x,-2.83,z), (x,-3.48,z), .092, 7)
    m.rod(INK, (0,-3.7,84.34), (0,-3.79,84.34), .46, 20)
    m.box(BRASS, (0,-3.79,84.34), (.66,.052,.11), rotation=(0,26,0))
    turn(INK, [(124, 1.28), (124.26, 1.58), (125.85, 1.58), (126.6, 2.53), (132, 2.53)])
    turn(BRASS, [(131.3, 2.6), (131.58, 2.74), (132.22, 2.74), (132.43, 2.54)])
    turn(SILK, [(132.3, 1.76), (134.5, 2.14), (137.9, 4.64), (139.66, 4.85),
                (141.54, 4.65), (143, 3.97), (144.1, 2.83), (144.8, 1.01)])

    # Ogni piega ha cresta e valle arrotondate. Il retro ha la propria superficie.
    def ring(z, base, pleat):
        points = []
        for i in range(72*8):
            a = tau*i/(72*8)
            bulge = sin((z-121)*tau/82)
            twist = bulge*(.007*sin(5*a)+.006*cos(7*a))
            r = base + pleat*(.59*cos(72*a)+.043*cos(216*a))
            r += bulge*(.75+.16*cos(3*a)+.09*sin(11*a))
            points.append((r*cos(a+twist), r*sin(a+twist), z))
        return points

    # Un gallone di rombi nel bordo inferiore. Ogni punta arriva alla cresta
    # di una piega. Il profilo rientra insieme alla seta, anche in controluce.
    start = len(m.surface)
    m.loft(SILK, [ring(z, r, fold) for z, r, fold in (
        (121, 24.7, 0), (121.45, 24.98, .23), (122.53, 24.83, .91), (123.8, 24.63, 1),
        (124.6,24.48,1), (125.4,24.34,1), (126.2,24.19,1), (127,24.04,1),
        (127.8,23.90,1), (128.6,23.75,1),
        (131, 23.31, 1), (141, 21.49, 1), (152, 19.48, 1),
        (159, 18.2, 1), (160.28, 18, .86), (161.5, 17.8, .16), (161.9, 17.6, 0),
        (161.9, 17.36, 0), (161.3, 17.34, .10), (160, 17.62, .7), (159, 17.82, 1),
        (152, 19.10, 1), (141, 21.11, 1), (131, 22.93, 1),
        (123.8, 24.25, 1), (122.6, 24.42, .77), (121.38, 24.44, 0), (121, 24.38, 0))], closed=True)
    for row in range(6):
        for i in range(72*8):
            d = abs(i%32-15.5)/4+abs(row-2.5)
            if d <= 3.2:
                m.surface[start+(3+row)*72*8+i] = (WOOD if d < 1.7 else BRASS,True)
    trim(m, 122, 25.59)
    trim(m, 160.95, 18.93)

    # Archetto portalampada e raggiera di sostegno, visibili anche da sotto.
    for sign in (-1, 1):
        m.tube(BRASS, [(x*sign, 0, z, .24) for x, z in (
            (1, 127.5), (6.6, 127.5), (8, 128.1), (8.75, 130.3), (8.75, 153.5),
            (8.1, 156.7), (6.44, 159.05), (3.3, 160.7), (0, 161))], 12)
    for i in range(3):
        a = i*tau/3 + .44
        m.rod(BRASS, (0, 0, 161), (18.2*cos(a), 18.2*sin(a), 161.56), .21)
    turn(BRASS, [(160.46, 1.84), (161.3, 2), (161.5, 1.96), (161.8, 1.27),
                 (162.24, 1.12), (163, 1.54), (164.13, 1.45), (164.78, .92), (165, .48)])

    # Tirante in metallo con impugnatura lignea.
    m.rod(BRASS, (1.4, 0, 129), (6.5, -2, 129), .39)
    m.rod(INK, (6.5, -2, 129), (6.5, -2, 106), .10)
    for j in range(28):
        z = 107.3+j*.78
        m.tube(BRASS, [(6.5, -2, z+d, r) for d, r in ((-.23,.14),(0,.24),(.23,.14))], 8)
    m.tube(WOOD, [(6.5, -2, z, r) for z, r in (
        (102.5,.23), (102.68,.74), (103.1,.94), (103.7,.98), (106.8,.49), (107,.32))], 24)
    m.tube(BRASS, [(6.5,-2,z,r) for z,r in (
        (106.04,.59), (106.12,.67), (106.82,.57), (107.11,.24))], 24)
    m.collar(BRASS, (6.5,-2,103.51), (0,0,1), 1.02, .87, .22, 24)
    # Filo di alimentazione con scarico di trazione sul retro del basamento.
    # Il tratto sul pavimento punta alla presa dietro il divano, fuori dal passaggio.
    m.rod(BRASS,(0,-17.1,1.79),(0,-18.64,1.79),1.04,20)
    m.rod(INK,(0,-18.4,1.79),(0,-20.68,1.79),.74,16)
    for i in range(4):
        y = -18.75-i*.48
        m.collar(INK,(0,y,1.79),(0,1,0),.88,.55,.18,12)
    m.tube(INK,[(x,-y,h,.42) for x,y,h in (
        (0,20.53,1.79),(0,22.17,1.75),(.34,24.51,1.32),(1.2,27.1,.63),
        (2.54,30.74,.45),(4.27,35.18,.42),(5.32,39.6,.42),(5.74,44.66,.42),
        (4.38,51.25,.42),(.85,57.5,.42),(-3.16,63.14,.42),(-6.48,69.78,.42),
        (-7.16,74.9,.42),(-7.31,77.3,.58),(-7.31,78.95,1.51),
        (-7.31,79.18,3.54),(-7.31,79.18,5.22))],10)
    m.box(INK,(-7.31,-83.3,7.23),(8.2,8.2,.83),1.11,.29,5,(90,0,0))
    m.rod(BRASS,(-7.31,-82.94,7.23),(-7.31,-82.3,7.23),2.56,24)
    m.rod(INK,(-7.31,-82.3,7.23),(-7.31,-78.18,7.23),2.14,24)
    m.rod(INK,(-7.31,-79.18,5.46),(-7.31,-79.18,4.52),.68,12)
    m.collision((0, 0, 62), (27, 27, 124))
    m.collision((0, 0, 141), (40, 40, 39))
    return m.finish(name, 80000)


if __name__ == "__main__":
    export_static(__file__, build)
