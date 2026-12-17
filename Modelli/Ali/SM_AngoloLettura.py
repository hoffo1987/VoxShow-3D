"""Nicchia acustica a due posti, con copioni, matite e libro aperto in intarsio."""
import sys
from math import cos, sin, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comune import export_static
from banco_ala import Joinery, WALNUT, WOOD, GOLD, DARK, BLACK, GLOW, TEAL, PAPER, OCHRE, RED

VELVET, FELT = "MI_Parete", "MI_Tela"


def seat(m, x):
    # Cuciture perimetrali sui due cuscini, con spigoli trattenuti dalla passamaneria.
    m.slab(VELVET, x, 40, 38.8, 77.3, 60, 16, 10.1, 7.39, 8)
    for z in (34.55, 42.07):
        m.rim(OCHRE, x, 40, z, 76.49, 59.17, 9.69, .86, .51, 8, horizontal=True)
    # Schienale a coste con inclinazione di 7 gradi, fianchetti arrotondati.
    m.box(VELVET, (x, -15.1, 71), (77.4, 12, 57), 5.79, 3.9, 5, (-7, 0, 0))
    for j in range(7):
        a = x+(j-3)*10.97
        m.box(VELVET, (a, -20.6, 71.8), (11.01, 11.6, 54),
              5.43, 5.19, 6, (-7, 0, 0))
        m.dial(OCHRE, a, 25.49, 74, 1.24, .81, 16)
        m.dial(VELVET, a, 26.18, 74, .94, .36, 16)
    m.rail(OCHRE, (x-34.6, 16.91, 99.29), (x+34.6, 16.91, 99.29), .41)


def rack(m, x):
    m.panel(WALNUT, x, 10, 102, 32, 4, 64, 3.1, .6)
    for s in (-1, 1):
        m.slab(WOOD, x+15*s, 20, 91, 2, 20, 42, .83, .4)
    for i, mat in enumerate((PAPER, RED, TEAL, OCHRE)):
        a, d, h = x+(-1)**i*.94, 13.7+3.46*i, 56-5.3*i
        m.panel(PAPER, a, d, 70+h/2, 23.8, 2.71, h-.56, .64, .19)
        for side in (-1, 1):
            m.panel(mat, a, d+side*1.48, 70+h/2, 24.7, .28, h, .73)
        m.rail(mat, (a-12, d, 70), (a-12, d, 70+h), 1.58, 12)
        m.panel(DARK, a, d+1.69, 66+h, 18, .16, .64)
    m.panel(TEAL, x, 30, 82.4, 32, 3, 25, 2.19, .45)
    m.rim(GOLD, x, 31.41, 82.4, 29.5, 22.5, 2.2, .53, .47, 4)
    m.rail(GOLD, (x-16, 30, 95.1), (x+16, 30, 95.1), .78)
    for a in (-12, 12):
        for h in (74.7, 90.1):
            m.screw(x+a, 31.51, h)
    for i, mat in enumerate((RED, TEAL)):
        z = 71.6+i*3.23
        m.slab(PAPER, x, 47, z, 21, 26, 2.8, .57, .19)
        for s in (-1, 1):
            m.slab(mat, x, 47, z+s*1.49, 21.7, 26.7, .25, .48)
        m.rail(mat, (x-10.4, 33.65, z), (x-10.4, 60.35, z), 1.58)
    m.rim(GOLD, x+1, 47, 76.39, 16, 22.3, 1.3, .46, .10, 4, True)
    m.slab(PAPER, x+1, 44, 76.43, 12, 6, .18, .86)


def pencils(m, x):
    m.turn(TEAL, x, 35, [(70, 5), (70.56, 5.57), (82, 6.31),
                         (82.33, 6), (82, 5.62), (71.4, 4.93)], 26)
    for z, r in [(71.2, 5.86), (80.8, 6.45)]:
        m.collar(GOLD, (x, -35, z), (0, 0, 1), r, r-.46, .81)
    for j in range(8):
        a, h = .25*pi*j, 88+(j*5%7)
        u, v = cos(a), sin(a)
        def point(r, z):
            return (x+u*r, 35+v*r, z)
        m.rail((OCHRE, RED, PAPER)[j%3], point(2.81, 71.4), point(5, h), .59, 6)
        m.tube(WOOD, [(x+5*u, -35-5*v, h-.14, .6),
                      (x+5.25*u, -35-5.25*v, h+1.9, .18)], 6)
        m.rail(BLACK, point(5.25, h+1.83), point(5.31, h+2.38), .17, 6)


def book(m):
    # Fascio di pagine in rilievo col dorso centrale e segnalibro di smalto.
    xz = [(0, 131), (7, 133.6), (18, 134.55), (27, 133.89), (36, 132.4)]
    for s in (-1, 1):
        for i in range(4):
            path = [(s*(x-i*1.42 if x else 0), 10.31, z+i*4.85+(x/36)*2.1*i)
                    for x, z in xz]
            m.wire(GOLD if not i else PAPER, path, 1.16 if not i else .92, 10)
        m.rail(GOLD, (36*s, 10.26, 132.4), (36*s, 10.26, 149.4), 1.12)
        for j in range(5):
            h = (6, 12, 21, 10, 4)[j]
            x = s*(46+4.6*j)
            m.panel(GOLD, x, 10.69, 142, 1.99, 2.52, h, .95, .6)
    m.panel(RED, 0, 11.88, 137.5, 3.6, 1, 26, 1.44, .36)
    m.dial(GOLD, 0, 12.31, 145.4, 1.5, .47)


def build(name):
    m = Joinery()
    m.panel(WALNUT, 0, 3, 116, 254, 6, 226, 38, .82, 12)
    m.panel(FELT, 0, 7.75, 120, 239, 3.66, 202, 32, .91, 11)
    for w, h, r, d in ((249, 221, 35.5, 5.9), (234, 197, 29.5, 9.41)):
        m.rim(GOLD, 0, d, 116 if w == 249 else 120, w, h, r, 1.12, .91, 12)
    for s in (-1, 1):
        for k in range(8):
            x = s*(84+k*4.2)
            h = 143-1.42*k*k
            m.panel(WOOD, x, 10, 63+h/2, 3, 3.24, h, 1.44, .69)
        for z in (115, 124, 133):
            m.rail(GOLD, (s*86, 11.74, z), (s*112, 11.74, z), .51)
        # Applique con paralume di opalina e gabbia a due anelli.
        x = s*98
        m.panel(DARK, x, 12.21, 165, 16, 2.5, 41, 7.96, .65, 6)
        m.turn(GLOW, x, 17, [(152, 4.75), (153, 5.48), (177, 5.48), (178, 4.75)], 20)
        for h in (151, 179):
            m.turn(GOLD, x, 17, [(h-1.4, 5.56), (h-1, 6.21), (h+1, 6.21), (h+1.4, 5.56)])
        for h in (155, 175):
            m.collar(DARK, (x, -17, h), (0, 0, 1), 5.98, 5.31, .75)
        for a in (-4.2, 4.2):
            m.rail(GOLD, (x+a, 21, 152), (x+a, 21, 178), .39)
    m.slab(DARK, 0, 34, 3.2, 216, 55, 6.4, 10, .9, 6)
    m.slab(WALNUT, 0, 35, 16.7, 231, 62, 20.6, 12, 1.14, 7)
    for x in range(-99, 100, 4):
        m.rail(WOOD, (x, 65.76, 8), (x, 65.76, 25), .71, 8)
    m.slab(WALNUT, 0, 36, 29, 240, 70, 4, 12.2, 1.2, 8)
    m.rim(GOLD, 0, 36, 28.5, 240.5, 70.5, 12.45, .54, .92, 8, True)
    for s in (-1, 1):
        seat(m, 39*s)
        m.slab(WALNUT, 99*s, 37, 49, 40, 60, 36, 8, 1, 6)
        m.slab(WOOD, 99*s, 37, 68.5, 41, 61, 3, 8.5, .68, 6)
        m.rim(GOLD, 99*s, 37, 65, 40.37, 60.4, 8.2, .46, .94, 6, True)
        for i in range(-3, 4):
            m.rail(WOOD, (99*s+i*3.4, 66.86, 35), (99*s+i*3.4, 66.86, 61), .82)
    rack(m, -99)
    pencils(m, 99)
    book(m)
    m.canopy(0, 218, 198, 29, 12)
    m.panel(TEAL, 0, 10, 184, 133, 2.5, 31, 15, .95, 10)
    m.rim(GOLD, 0, 11.22, 184, 129, 27, 13, .86, .37, 8)
    return m.finish(name, 50000)


if __name__ == "__main__":
    export_static(__file__, build)
