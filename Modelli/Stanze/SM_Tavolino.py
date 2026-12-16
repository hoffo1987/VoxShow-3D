"""Tavolino in noce, con libri, occhiali piegati e cappuccino sulla ceramica."""

import sys
from math import cos, radians, sin, tau
from pathlib import Path

from mathutils import Euler, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


WOOD = "MI_Legno"
BRASS = "MI_Ottone"
DARK = "MI_Noce"
PAPER = "MI_Avorio"
INK = "MI_Metallo"
TEAL = "MI_Petrolio"
HONEY = "MI_Ocra"


def oval(m, slot, profile, n=128):
    m.loft(slot, [[(rx*cos(a), ry*sin(a), z) for a in (i*tau/n for i in range(n))]
                  for z, rx, ry in profile])


def place(m, start, center, degrees):
    rotation = Euler((0, 0, radians(degrees))).to_matrix()
    for i in range(start, len(m.vertices)):
        m.vertices[i] = Vector(center) + rotation @ m.vertices[i]


def book(m, center, size, angle, color, print_cover):
    """Blocco delle pagine, costa curva e due copertine rigide con unghiatura."""
    start = len(m.vertices)
    width, length, height = size
    x, y = width/2, length/2
    for z in (.115, height-.115):
        m.box(color, (0, 0, z), size[:2]+(.23,), .38, .085, 4)
    for i in range(6):
        thick = (height-.42)/6
        m.box(PAPER, (.09, .022*cos(3*i), .21 + (i+.5)*thick),
              (width-.87+.044*sin(i*1.41), length-.87, thick+.004), .145, .034, 3)
    m.box(color, (-x+.19, 0, height/2), (.86, length, height-.05), .414, .22, 6)
    for offset in (-y+1.55, -y+1.94, y-2.1, y-1.66):
        m.box(BRASS, (-x+.18, offset, height/2), (.89, .185, height-.03), .085, .06)
    m.box(HONEY, (x*.57, -y+.25, height*.5), (1.22, 4.4, .041))
    if print_cover:
        # Copertina serigrafata. Sole al tramonto e solchi di un disco.
        top = height+.052
        m.rod(HONEY, (.87, 3, top-.082), (.87, 3, top), 5.2, 72)
        for k in range(5):
            r = 5.83+k*.64
            m.collar(BRASS, (.87, 3, top-.023), (0, 0, 1), r, r-.14, .079, 96)
        # Marchio VOX in battuta sulla copertina, con il centro della O forato.
        for s in (-1,1):
            m.box(PAPER, (-6.14+s*.64, -8.67, top-.023), (.54,3.54,.079), .086,
                  rotation=(0,0,-s*22))
            m.box(PAPER, (1.51,-8.67,top-.026+s*.006), (.54,3.96,.079), .086,
                  rotation=(0,0,s*36))
        m.collar(PAPER, (-2.46,-8.67,top-.023), (0,0,1), 1.77,1.22,.079,48)
        for j in range(5):
            m.box(BRASS, (6.59,-8.67+(j-2)*.73,top-.023), (4.38,.13,.079), .06)
        # Tacca di piegatura sul dorso e fregio in lamina sul piatto.
        m.box(DARK, (-x+1.23, 0, top-.024), (.12,length-.74,.071), .052)
        for i in range(-5, 6):
            height_mark = .55 + 1.94*cos(i*1.1)**2 + .75*sin(i*1.4)
            m.box(BRASS, (.87+i*.55, 3, top+.026), (.24, height_mark+.35, .087), .1)
    place(m, start, center, angle)


def spectacles(m):
    """Cerchi in ottone con ponte nasale e stanghette ripiegate."""
    start = len(m.vertices)
    for s in (-1, 1):
        m.collar(BRASS, (s*3.09, 0, .63), (0, 0, 1), 2.43, 2.27, .23, 72)
        m.box(BRASS, (5.64*s, .36, .51), (.79, .44, .54), .14, .085, 4)
        m.tube(INK, [(s*x, y, z, .112) for x, y, z in (
            (5.94, .36, .49), (5.87, .36, .2), (5.55, .28, .13), (4.8, .14, .13),
            (-2.96, -.63, .18+s*.066), (-3.81, -.93, .18), (-4.2, -1.27, .19),
            (-4.47, -1.81, .21), (-4.65, -2.13, .22))], 12)
    m.tube(BRASS, [(x, y, .63, .12) for x, y in (
        (-.86,.75), (-.6,.81), (-.29,.94), (0,1.02), (.29,.94), (.6,.81), (.86,.75))], 12)
    place(m, start, (.5, -15.6, 42), -9)


def coffee(m):
    """Sottobicchiere, tazza smaltata con filetto e schiuma del cappuccino."""
    start = len(m.vertices)

    def spin(slot, profile):
        m.loft(slot, [[(r*cos(a), r*sin(a), z) for a in (i*tau/72 for i in range(72))]
                      for z, r in profile])

    spin(DARK, [(0, 7.18), (.1, 7.35), (.51, 7.35), (.67, 7.16), (.68, 6.62),
                (.51, 6.49), (.47, 6.26)])
    m.collar(BRASS, (0, 0, .31), (0, 0, 1), 7.38, 7.22, .12, 96)
    # Il bordo arrotondato rientra sotto la superficie del caffè.
    spin(PAPER, [(.47, 2.82), (.58, 2.96), (.87, 2.96), (1.05, 3.28), (1.33, 3.6), (1.83, 3.92),
                 (2.88, 4.37), (4.61, 4.73), (6.6, 4.89), (7.36, 4.94), (7.49, 4.9),
                 (7.56, 4.78), (7.49, 4.65), (7.25, 4.62), (5.84, 4.49)])
    m.collar(TEAL, (0, 0, 6.86), (0, 0, 1), 4.972, 4.79, .38, 96)
    m.collar(TEAL, (0, 0, 6.36), (0, 0, 1), 4.94, 4.79, .11, 96)
    for i in range(32):
        a = i*tau/32
        if min(i,32-i) < 2:
            continue
        m.tube(PAPER, [(r*cos(a),r*sin(a),h,w) for r,h,w in (
            (3.77,1.96,.14), (4.11,2.52,.23), (4.41,3.54,.26),
            (4.61,4.35,.24), (4.68,5.75,.2), (4.7,5.98,.11))], 8)
    m.tube(PAPER, [(x, 0, z, r) for x, z, r in (
        (4.58, 6, .79), (5.15, 6.1, .62), (5.82, 6.27, .53), (6.52, 6.21, .5),
        (7.02, 5.92, .48), (7.33, 5.39, .46), (7.38, 4.74, .44), (7.17, 4.13, .44),
        (6.8, 3.66, .44), (6.26, 3.22, .44), (5.54, 2.93, .49), (4.81, 2.71, .58),
        (4.05, 2.63, .72))], 24)
    spin(DARK, [(6.33, 4.63), (6.78, 4.6)])
    spin(WOOD, [(6.75, 4.35), (6.81, 4.3)])
    # Rosetta di latte con foglie progressivamente più corte.
    foam = len(m.vertices)
    for j in range(5):
        d = 2.94-j*.39
        for sign in (-1, 1):
            m.tube(PAPER, [(u*d*sign, j*.86-2.27+y*d, 6.81, r*d)
                           for u, y, r in ((0,0,.036), (.32,-.06,.116), (.67,.02,.145),
                                           (.94,.24,.093), (1,.48,.05), (.92,.71,.011))], 12)
    m.rod(PAPER, (0, -3.2, 6.82), (0, 2.26, 6.82), .106, 12)
    for sign in (-1,1):
        m.tube(PAPER, [(sign*x,y,6.81,r) for x,y,r in (
            (0,1.72,.05),(.17,2.18,.32),(.39,2.53,.39),(.41,2.81,.21),(.31,2.99,.05))],12)
    # La schiuma è a pelo della bevanda. Il disegno affiora di mezzo millimetro.
    for p in m.vertices[foam:]:
        p.z = 6.815 + (p.z-6.81)*.12
    place(m, start, (21, -6.5, 42), -28)


def biscuits(m):
    """Un piattino coordinato con la tazza e due frollini con gocce di cioccolato."""
    start = len(m.vertices)
    m.loft(PAPER, [[(r*cos(t),r*sin(t),z) for t in (tau*i/64 for i in range(64))]
                  for r,z in ((4.85,0),(5.04,.21),(5.15,.42),(6.21,.56),(7.7,1.04),(8.44,1.47),
                              (8.57,1.61),(8.43,1.77),(8.21,1.79),(7.16,1.25),(6.21,.92),(5.76,.86))])
    m.collar(TEAL, (0,0,1.67), (0,0,1), 8.61,8.48,.105,72)
    m.collar(TEAL, (0,0,1.44), (0,0,1), 7.61,7.44,.09,96)
    for j in range(11):
        a = 1.25+.19*sin(3*j) if j%3 else -1.73+.11*j
        d = 3.4+1.92*cos(j)**2
        r = .062+.09*sin(2.4*j)**2
        m.tube(HONEY, [(d*cos(a),d*sin(a),.86+h*r,k*r)
                       for h,k in ((-.4,.73),(.49,1),(1.21,.47))],6)
    for sign in (-1,1):
        center = 3.08*sign
        rings = []
        for r,z in ((2.42,.84),(2.77,.97),(2.84,1.49),(2.62,1.84),(2.03,1.99),(.91,2.06)):
            ring = []
            for i in range(42):
                a = tau*i/42
                u = r + .091*sin(13*a+sign) + .089*cos(5*a+2*sign) + .12*sin(3*a+sign)
                ring.append((center+u*cos(a), .33*sign+u*sin(a), z+.065*cos(7*a+sign)+.05*sign*u*cos(a)))
            rings.append(ring)
        m.loft(HONEY, rings)
        for j in range(9):
            a = 2.4*j+sign
            x,y = .72*j**.5*cos(a), .72*j**.5*sin(a)
            z = 2.02+.05*sign*x-.019*j
            r = .203+.068*cos(3*j+sign)
            m.tube(DARK, [(center+x,.33*sign+y,z+h,k*r) for h,k in (
                (-.23,1.2), (.045,1), (.12,.63), (.15,.35))], 8)
    place(m, start, (10.3,9.3,42), -16)


def spoon(m):
    """Cucchiaino con coppa concava e manico schiacciato."""
    start = len(m.vertices)
    oval(m, BRASS, [(0,.45,.74),(.054,.76,1.22),(.19,1.14,1.82),(.45,1.49,2.27),
                    (.58,1.57,2.44),(.64,1.55,2.40),(.61,1.44,2.26),
                    (.35,1.12,1.76),(.16,.71,1.17),(.11,.38,.64)], 40)
    m.loft(BRASS, [[(r*cos(a),y,h-.076*sin(a)) for a in (i*tau/12 for i in range(12))]
                    for y,h,r in ((1.96,.54,.42), (2.42,.61,.41), (3.2,.56,.31), (6,.4,.34),
                                  (9.5,.165,.49), (10.72,.086,.65), (11.4,.09,.63),
                                  (11.78,.11,.43), (11.95,.13,.16))])
    place(m, start, (32.6,-7.2,42), -19)


def build(name):
    m = Model()
    # Bordo raccordato sopra l'inserto di ottone.
    oval(m, WOOD, [(38.4, 51, 24), (38.57, 51.72, 24.72), (39.82, 54.41, 27.41),
                   (40.14, 54.82, 27.82), (40.53, 55, 28), (41.3, 55, 28),
                   (41.68, 54.87, 27.87), (41.92, 54.55, 27.55), (42, 54.1, 27.1)])
    m.loft(BRASS, [[(x*cos(a), y*sin(a), z) for a in (i*tau/128 for i in range(128))]
                   for x, y, z in ((54.84,27.84,40.28), (55.04,28.04,40.55),
                                   (55.04,28.04,40.76), (54.84,27.84,40.8))], closed=True)
    for slot, inset, width in ((DARK, .53, .74), (BRASS, 1.71, .18)):
        m.loft(slot, [[((54-inset-d)*cos(a), (27-inset-d)*sin(a), h)
                       for a in (i*tau/144 for i in range(144))]
                      for d,h in ((0,41.91),(0,42.048),(width,42.048),(width,41.91))],
               False, closed=True)
    oval(m, DARK, [(35.68, 45, 20.25), (36.19, 45.4, 20.65), (38.52, 45.4, 20.65)])
    for sx in (-1, 1):
        for sy in (-1, 1):
            def leg(z, r):
                return (sx*(37-.138*z), sy*(16-.083*z), z, r)
            m.tube(BRASS, [leg(.28, 1.75), leg(.53, 1.95), leg(5.5, 2.09), leg(5.69, 2.01)], 32)
            m.tube(WOOD, [leg(5.55, 2.04), leg(6, 2.08), leg(32, 3.15), leg(35.3, 3.44), leg(36.8, 3.39)], 32)
            m.tube(BRASS, [leg(33.18, 3.28), leg(33.47, 3.47), leg(36.5, 3.63)], 32)
    book(m, (-21, 4, 42), (23, 28, 3.4), -15, HONEY, False)
    book(m, (-19.5, 4.42, 45.4), (21, 25, 2.8), 5.5, TEAL, True)
    spectacles(m)
    coffee(m)
    biscuits(m)
    spoon(m)
    m.collision((0, 0, 21), (83, 39, 42))
    for sign in (-1, 1):
        m.collision((47*sign, 0, 40), (12, 21, 4))
        m.collision((0, 22.8*sign, 40), (54, 7, 4))
    return m.finish(name, 80000)


if __name__ == "__main__":
    export_static(__file__, build)
