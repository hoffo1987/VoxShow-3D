"""Ordine del giorno. Sportello su due cerniere, orologio e schede a strappo."""
import sys
from math import cos, sin, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comune import export_static
from banco_ala import Joinery, WALNUT, WOOD, GOLD, DARK, BLACK, GLOW, TEAL, PAPER, OCHRE, RED


def notice(m, x, z, ink, sheet):
    # La piega in basso si stacca dal fondo fin sotto la linea di perforazione.
    rings = []
    for h, d in [(-32, 9.16), (-31, 8.33), (-29, 7.5), (-26, 7.14), (32, 7.14)]:
        rings.append([(x+w, -d+v, z+h) for w, v in
                      [(22, .16), (-22, .16), (-22, -.16), (22, -.16)]])
    m.loft(sheet, rings)
    m.panel(ink, x, 7.36, z+15.2, 39.4, .18, 14, 1)
    m.panel(ink, x, 7.37, z-12.5, 38, .2, .5)
    for i in range(13):
        m.panel(DARK, x-18+i*3, 7.39, z-20.4, 1.53, .2, .31)
    for i in range(21):
        m.panel(BLACK, x-16.5+1.12*i, 7.39, z-23.9, (.27, .62, .46)[i%3], .2, 3)
    for s in (-1, 1):
        m.dial(ink, x+17.6*s, 7.28, z+27, 1.27, .21, 12)
        m.dial(DARK, x+17.6*s, 7.43, z+27, .65, .21, 12)
    m.dial(ink, x+14, 7.29, z-24, 2.86, .23)
    m.dial(sheet, x+14, 7.5, z-24, 2.17, .18)
    m.dial(ink, x+14, 7.65, z-24, 1.02, .16)
    # Pinza a molla con ganasce e occhielli di ottone.
    m.panel(DARK, x, 7.79, z+29.6, 12, 1.13, 5.2, .84, .32)
    m.rail(GOLD, (x-6.2, 8.56, z+28), (x+6.2, 8.56, z+28), .72)
    m.wire(GOLD, [(x+w, 8.78, z+t) for w, t in
                  [(-4, 28), (-4, 32), (-3, 34.8), (-2, 35.6), (2, 35.6),
                   (3, 34.8), (4, 32), (4, 28)]], .35)
    m.screw(x, 8.37, z+30)


def clock(m):
    x, z = -96, 193
    m.dial(DARK, x, 7, z, 16, 2, 48)
    m.collar(GOLD, (x, -9.43, z), (0, -1, 0), 15.58, 14.38, 1.16, 52)
    m.dial(PAPER, x, 8.8, z, 14.35, .76, 48)
    for i in range(60):
        a = i*pi/30
        h = 2.58 if i%5 == 0 else .87
        r = 13.42-.5*h
        m.panel(DARK, x+r*sin(a), 9.65, z+r*cos(a), h*.36, .22, h, tilt=i*6)
    for a, length, width, slot, d in [(-pi*.47, 7.9, 1, DARK, 9.94),
                                       (pi*.63, 11.6, .79, DARK, 10.26),
                                       (pi*.09, 12.2, .32, RED, 10.58)]:
        m.panel(slot, x+.4*length*sin(a), d, z+.4*length*cos(a),
                width, .32, length*1.2, tilt=a*180/pi)
    m.dial(GOLD, x, 9.6, z, 1.23, 1.46)


def build(name):
    m = Joinery()
    m.panel(WALNUT, 0, 3, 149, 262, 6, 142, 14, .84, 9)
    m.rim(WALNUT, 0, 5.96, 149, 261, 141, 13.5, 10, 11, 10)
    m.rim(GOLD, 0, 16.8, 149, 257, 137, 11.5, 1.15, .55, 10)
    m.rim(WOOD, 0, 16.75, 149, 252, 132, 9, 2.4, 1.22, 9)
    m.rim(GOLD, 0, 16.81, 149, 244, 124, 5, .76, .64, 9)
    m.panel("MI_Parete", 0, 6.49, 149, 241, 1, 121, 3.5, 0, 7)
    m.panel(TEAL, 11, 7.41, 195, 207, .94, 24.5, 7.3, .32, 7)
    m.rim(GOLD, 11, 7.85, 195, 204, 21.5, 5.8, .47, .28)
    for side in (-1, 1):
        for j in range(4):
            w = 17-j*3.1
            m.panel(GOLD, 11+side*(75+w*.5), 8, 200-j*3.4, w, .4, .88, .41)
        for j in range(3):
            m.rail(GOLD, (side*(125+j*1.53), 17, 119),
                   (side*(125+j*1.53), 17, 179), .31)
        for z in (96, 202):
            m.screw(side*125, 17.98, z, side*25)
    m.canopy(0, 219, 266, 22.8, 8.7)
    # La fresatura percorre anche i fianchi e il sotto della bacheca, visibili dal corridoio.
    for j in range(4):
        d = 3.6+3.45*j
        mat = GOLD if j == 1 else WOOD
        m.rim(mat, 0, d, 149, 261.99 if not j else 261.62, 141.62, 13.95,
              .8, .83, 16)
    for x in (-54, 0, 54):
        m.rail(GOLD, (x, 7, 107), (x, 7, 169), .34)
        for z in (105, 171):
            m.dial(GOLD, x, 6.84, z, 1.94, .59)
            m.dial(TEAL, x, 7.41, z, 1.42, .27)
            m.screw(x, 7.68, z)
    clock(m)
    for x, z, ink, sheet in [(-81, 139, TEAL, PAPER), (-27, 137, DARK, OCHRE),
                              (27, 143, RED, PAPER), (81, 139, TEAL, PAPER)]:
        notice(m, x, z, ink, sheet)
    m.panel(BLACK, 0, 7.69, 96.6, 220, 1.55, 12, 5.9, .51, 6)
    for side in (-1, 1):
        for j in range(10):
            m.panel(OCHRE, (64+j*4.32)*side, 8.6, 96.6, 2.05, .34, 3, .44)
    # Cerniere ad anelli, piastra fissa e battente. A sinistra il cilindro della serratura.
    for z in (111, 187):
        m.panel(DARK, 125, 17.93, z, 9.42, 2, 14, 1.6, .34)
        for j in range(3):
            a = z-7.26+4.9*j
            m.turn(GOLD, 128, 19, [(a, 1.63), (a+.28, 1.86), (a+4.55, 1.86),
                                   (a+4.75, 1.63)], 14)
        for h in (-4.2, 4.2):
            m.screw(123.6, 18.99, z+h)
    m.panel(GOLD, -125.5, 18, 149, 8.1, 1.71, 16, 3.84, .4, 6)
    m.dial(DARK, -125.5, 18.76, 149, 3.37, 1.43)
    m.dial(GOLD, -125.5, 20.14, 149, 2.64, .48)
    m.panel(BLACK, -125.5, 20.68, 149, .62, .17, 3)
    for z in (143.4, 154.6):
        m.screw(-125.5, 18.87, z)
    return m.finish(name, 50000)


if __name__ == "__main__":
    export_static(__file__, build)
