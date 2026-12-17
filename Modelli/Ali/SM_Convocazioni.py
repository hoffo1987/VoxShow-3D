"""Piano di lavorazione aperto. Lavagna magnetica, prove di sincronismo e accessori."""
import sys
from math import cos, sin, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comune import export_static
from banco_ala import Joinery, WALNUT, WOOD, DARK, BLACK, GLOW, TEAL, PAPER, OCHRE, RED, STEEL


def notice(m, x, z, ink, sheet, index):
    # La piega in basso si stacca dal fondo fin sotto la linea di perforazione.
    rings = []
    for h, d in [(-32, 9.16), (-31, 8.33), (-29, 7.5), (-26, 7.14), (32, 7.14)]:
        rings.append([(x+w, -d+v, z+h) for w, v in
                      [(22, .16), (-22, .16), (-22, -.16), (22, -.16)]])
    m.loft(sheet, rings)
    m.panel(ink, x, 7.36, z+15.2, 39.4, .18, 14, 1)
    m.panel(ink, x, 7.37, z-12.5, 38, .2, .5)
    for i in range(13):
        m.panel(DARK, x-18+i*3, 7.39, z-22.1, 1.53, .2, .31)
    for i in range(21):
        m.panel(BLACK, x-16.5+1.12*i, 7.39, z-24.34, (.27, .62, .46)[i%3], .2, 3)
    for s in (-1, 1):
        m.dial(ink, x+17.6*s, 7.28, z+27, 1.27, .21, 12)
        m.dial(DARK, x+17.6*s, 7.43, z+27, .65, .21, 12)
    m.dial(ink, x+14, 7.29, z-24, 2.86, .23)
    m.dial(sheet, x+14, 7.5, z-24, 2.17, .18)
    m.dial(ink, x+14, 7.65, z-24, 1.02, .16)
    # Il contrassegno della sala impegna il lato destro del foglio.
    m.panel(ink, x+22.74, 7.09, z-4, 3.11, .26, 10.77, .77)
    for k in range(index+1):
        m.panel(PAPER, x+23.31, 7.24, z-.76-k*1.94, 1.07, .19, .58)
    # Miniatura della battuta e margini del doppiaggio.
    for i in range(41):
        h = .46+abs(cos(i*.39+index))**3*(1.94+2.4*sin(i*.27+index)**2)
        m.panel(ink, x+(i-20)*.87, 7.36, z-17.41, .47, .2, h)
    for side in (-1, 1):
        m.panel(RED, x+side*18.62, 7.46, z-17.41, .36, .12, 6.42)
    # Pinza a molla con ganasce e occhielli in filo d'acciaio.
    m.panel(DARK, x, 7.79, z+29.6, 12, 1.13, 5.2, .84, .32)
    m.rail(STEEL, (x-6.2, 8.56, z+28), (x+6.2, 8.56, z+28), .72)
    m.wire(STEEL, [(x+w, 8.78, z+t) for w, t in
                  [(-4, 28), (-4, 32), (-3, 34.8), (-2, 35.6), (2, 35.6),
                   (3, 34.8), (4, 32), (4, 28)]], .35)
    m.screw(x, 8.37, z+30)


def clock(m):
    x, z = -101, 198
    m.dial(DARK, x, 0, z, 16.37, 9.01, 48)
    m.collar(STEEL, (x, -9.43, z), (0, -1, 0), 15.58, 14.38, 1.16, 52)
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
    m.dial(STEEL, x, 9.6, z, 1.23, 1.46)


def marker(m, x, d, length, color):
    m.rail(PAPER, (x, d, 81.68), (x+length, d, 81.68), 1.08, 12)
    m.rail(BLACK, (x-.7, d, 81.68), (x+.8, d, 81.68), 1.07, 12)
    m.rail(color, (x+length-3.86, d, 81.68), (x+length+.56, d, 81.68), 1.19, 14)
    m.slab(color, x+length-2.69, d, 82.96, 5.84, .81, .34, .29, .11)


def slate(m):
    # Ciak in alluminio. Il perno unisce le due aste in posizione di riposo.
    m.panel(DARK, 106, 3.48, 196.86, 39.84, 6.96, 23.88, 1.07, .31)
    for z in (205.4, 212.8):
        m.panel(BLACK, 106, 4.12, z, 40, 6.31, 7.24, .81, .24)
        for i in range(4):
            m.panel(PAPER, 92+i*9.39, 7.38, z, 4.14, .25, 6.19, tilt=(1 if z>210 else -1)*29)
    m.panel(STEEL, 87.6, 8, 209, 4.29, 1.65, 12, 1.69, .29)
    m.hinge(87.6, 8.62, 212.6, 1.52)
    m.screw(87.6, 8.81, 205.84)
    for z in (190, 195):
        m.panel(PAPER, 106, 7.02, z, 35, .29, .37)
    for x in (100, 112):
        m.panel(PAPER, x, 7.04, 194.5, .37, .31, 12.52)
    for j in range(3):
        m.dial((RED, OCHRE, "MI_LED")[j], 90.5+3.36*j, 6.93, 197.91, .81, .72, 12)


def build(name):
    m = Joinery()
    # Quattro lastre magnetiche distinte sulla coppia di binari da parete.
    for z in (95, 169):
        m.panel(DARK, 0, 1.16, z, 258, 2.32, 6, .96, .31)
        for x in (-126, 126):
            m.screw(x, 2.32, z)
    for i, (x, z, ink) in enumerate(((-81, 139, TEAL), (-27, 137, DARK),
                                      (27, 143, RED), (81, 139, TEAL))):
        m.panel(WALNUT, x, 3.84, 142, 53.67, 3.05, 78, .92, .37)
        m.panel("MI_Tela", x, 6.17, 142, 53.65, 1.64, 77.78, .87, .27)
        m.panel(ink, x, 6.98, 178.67, 49.4, .19, 1.3, .56)
        notice(m, x, z, ink, OCHRE if i == 1 else PAPER, i)
    for s in (-1, 1):
        x = 116.56*s
        m.panel(WOOD, x, 4.6, 142, 16.61, 4.61, 78, 1.09, .32)
        for j in range(15):
            for i in range(3):
                m.dial(DARK, x+4.8*(i-1), 6.89, 107+5*j, .66, .13, 8)
        for j in range(3):
            z = 168-23*j
            m.panel((OCHRE, PAPER, "MI_Smalto")[(j+s)%3], x, 7.16, z,
                    13.72, .57, 14.5, .34, tilt=5*s*(-1)**j)
            m.dial(DARK, x, 7.38, z+5, 1.61, .91, 16)
            m.dial((RED, STEEL, TEAL)[j], x, 8.21, z+5, 1.24, .48, 16)
            for k in range(3):
                m.panel(BLACK, x-.6*k, 7.48, z-.5-1.6*k, 8.5-k, .13, .52, tilt=5*s*(-1)**j)
    clock(m)
    slate(m)
    m.panel(DARK, 0, 3.94, 197, 160, 7.88, 29, 1.32, .55)
    m.panel(TEAL, -66, 7.92, 197, 23, .53, 24, 1)
    for k in range(7):
        x, h = -66+(k-3)*2.63, (4, 9, 15, 11, 6, 13, 5)[k]
        m.panel(GLOW, x, 8.24, 197, 1.33, .39, h, .55)
    m.panel(BLACK, 0, 5.38, 95, 247, 6.18, 15.3, .91, .32)
    for s in (-1, 1):
        for j in range(5):
            x = s*(70+j*10.67)
            m.panel(TEAL, x, 8.66, 95, 9.71, .58, 11, .88)
            for k in range(5):
                m.panel(GLOW if k <= (j+2*s)%5 else DARK, x, 9.01, 91+2*k, 6.7, .34, 1)
    # Righello di montaggio e canalina dei pennarelli, senza copertura di vetro.
    m.panel(DARK, 0, 2.11, 84, 247, 4.22, 7.11, .54, .23)
    m.slab(WOOD, 0, 10.6, 79.05, 249, 21.2, 3.02, 1.1, .41)
    m.panel(DARK, 0, 20.82, 81.02, 249, 1.23, 3.4, .46, .22)
    for j in range(-60, 61):
        m.panel(STEEL, j*2, 21.49, 81.91, .18, .19, 1.34 if j%5==0 else .58)
    for i, color in enumerate((BLACK, RED, TEAL)):
        marker(m, -108+2*i, 9+i*3.42, 16, color)
    m.slab(BLACK, -65, 12, 81.4, 18, 9, 1.71, 1.77, .59)
    m.slab(TEAL, -65, 12, 83.47, 17.68, 8.83, 2.54, 2, .92)
    for s in (-1, 1):
        m.collar(RED if s < 0 else OCHRE, (102+6*s, -12, 82.12), (0, 0, 1), 5.4, 3.83, 3.14)
        m.collar(PAPER, (102+6*s, -12, 82.12), (0, 0, 1), 3.84, 3.38, 3.19)
    return m.finish(name, 65000)


if __name__ == "__main__":
    export_static(__file__, build)
