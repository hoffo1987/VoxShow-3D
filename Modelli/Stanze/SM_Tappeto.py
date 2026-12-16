"""Tappeto da studio con un'onda a due lobi che gira attorno a un sole di lana."""

import sys
from math import asin, cos, pi, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


TEAL = "MI_Petrolio"
RUST = "MI_Parete"
OCHRE = "MI_Ocra"
CREAM = "MI_Avorio"
HALF_WIDTH = 156
CORNER_X = HALF_WIDTH-15


def border(m, slot, inset, width, height):
    """Segue gli angoli stondati, con la stessa distanza dall'orlo sui due lati."""
    section = ((0, .34), (0, height-.04), (.06, height),
               (width-.06, height), (width, height-.04), (width, .34))
    rings = []
    for side, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for k in range(25):
            a = (side + k/24)*pi/2
            rings.append([(sx*CORNER_X + (15-inset-d)*cos(a), sy*115 + (15-inset-d)*sin(a), h)
                          for d, h in section])
    # La tangente lungo il perimetro punta in senso antiorario.
    m.loft(slot, [list(reversed(ring)) for ring in rings], False, closed=True)


def stitch(m):
    """Impuntura a cavallo dei due fili del bordo. Un punto ogni due centimetri."""
    for side, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for k in range(11):
            a = (side + (k+.5)/11)*pi/2
            b = a+.034
            m.rod(OCHRE, (CORNER_X*sx + 14.29*cos(a), 115*sy + 14.29*sin(a), .497),
                  (CORNER_X*sx + 13.05*cos(b), 115*sy + 13.05*sin(b), .497), .089, 7)
        if side % 2:
            for k in range(115):
                y = -114+k*2
                m.rod(OCHRE, ((HALF_WIDTH-.71)*sx, y, .497),
                      ((HALF_WIDTH-1.95)*sx, y+.42*sx, .497), .089, 7)
        else:
            for k in range(CORNER_X):
                x = 1-CORNER_X+k*2
                m.rod(OCHRE, (x, 129.29*sy, .497), (x-.42*sy, 128.05*sy, .497), .089, 7)


def fringe(m):
    """Frangia corta a nodi doppi, con una cimosa color miele ogni otto nodi."""
    for s in (-1, 1):
        start = len(m.vertices)
        for i in range(147):
            y = (i-73)*1.55
            phase = i*2.39+s
            slant = .22*sin(.19*i)+.1*cos(phase)
            length = 3.59+.24*sin(phase)+.13*sin(3*phase)
            slot = OCHRE if i%8 == 1 else CREAM
            for strand in (-1,1):
                m.tube(slot, [((HALF_WIDTH+x)*s, y+offset, h, r) for x,offset,h,r in (
                    (-.31, .45*strand, .21, .19), (.31, .23*strand, .24, .225),
                    (.84, .14*strand, .31+.07*strand, .21),
                    (1.45, .22*strand, .23, .216),
                    (length+.13*strand*cos(phase), .38*strand+slant, .184, .178))], 5)
        # La punta resta all'interno dei 320 cm anche con l'ultimo filo obliquo.
        edge = max(abs(v.x) for v in m.vertices[start:])
        for v in m.vertices[start:]:
            v.x = s*(HALF_WIDTH + (abs(v.x)-HALF_WIDTH)*4/(edge-HALF_WIDTH))


def wave(m, slot, offset, width, height, tail):
    """Due archi di verso opposto, raccordati con la stessa tangente al flesso."""
    radius = 62
    # A ogni aumento del raggio a sinistra corrisponde la stessa riduzione a destra.
    half = width/2
    cross = ((-half, .32), (half, .32), (half, .44), (half-.125, height-.045),
             (half-.28, height-.013), (0, height), (-half+.28, height-.013),
             (-half+.125, height-.045), (-half, .44))
    # La ciuffatura termina in una calotta, come un punto girato.
    # Il raggio è limitato sulle fasce larghe per non accorciare troppo la coda.
    def end(sign):
        r = min(half, 3.8)
        rings = []
        for i in range(9):
            # Testata appena piatta per chiudere il filo senza vertici sovrapposti.
            a = (.05+.95*i/8)*pi/2
            y = sign*(tail-r+r*cos(a))
            rings.append([(sign*2*radius-offset-d*sin(a), y, z) for d,z in cross])
        return rings

    rings = end(-1)
    for sign in (1, -1):
        for i in range(0 if sign > 0 else 1, 97):
            a = pi-sign*i*pi/96
            # La stessa imperfezione percorre ogni fila, senza aprire fessure fra le fibre.
            shift = (.1*sin(a*22+offset)+.12*sin(a*9))*sin(a)
            rings.append([(-sign*radius + (radius+sign*(offset+d+shift))*cos(a),
                           (radius+sign*(offset+d+shift))*sin(a), z) for d, z in cross])
    rings.extend(reversed(end(1)))
    m.loft(slot, rings)


def sun(m):
    def disc(x, y, r, slot):
        m.loft(slot, [[(x+radius*cos(a), y+radius*sin(a), z) for a in (i*tau/96 for i in range(96))]
                      for radius, z in ((r,.32), (r,.5), (r-.08,.58))], False)

    # Il tramonto delle stampe si riflette sull'acqua. Ogni fascia
    # è intarsiata nel fondo, così la lana resta alla stessa quota.
    for low, high, slot in ((-33,-25,OCHRE), (-21,-14,OCHRE),
                            (-11,-4,RUST), (-2,33,RUST)):
        def segment(radius, z):
            bottom = asin(max(-1, low/radius))
            top = asin(min(1, high/radius))
            steps = 32 if high == 33 else 12
            edge = [(62+radius*cos(a), 55+radius*sin(a), z)
                    for a in (bottom+(top-bottom)*j/steps for j in range(steps+1))]
            # Un solo vertice alle due tangenti orizzontali.
            reflected = edge[int(low == -33):len(edge)-int(high == 33)]
            return edge+[(124-x, y, z) for x,y,z in reversed(reflected)]

        m.loft(slot, [segment(33,.32), segment(33,.5), segment(32.92,.58)], False)
    for k in range(4):
        # Echi concentrici intorno al sole.
        r = 37.5+4.1*k
        rings = []
        for j in range(65):
            a = pi*(.13+j*.74/64)
            rings.append([(62+(r-d)*cos(a), 55+(r-d)*sin(a), z)
                          for d, z in ((0,.34), (0,.485), (.066,.555), (1.32,.555), (1.386,.485), (1.386,.34))])
        m.loft(CREAM, [list(reversed(ring)) for ring in rings], False)
    for k, r in enumerate((2.1, 3.35, 5.18, 8.6)):
        disc(-86 + 15*k, -54, r, CREAM if k < 3 else OCHRE)


def build(name):
    m = Model()
    # Da pavimento a cresta della lana sono 6 mm, inclusa la ricamatura.
    m.box(TEAL, (0, 0, .205), (2*HALF_WIDTH, 260, .41), 15, .16, 24)
    border(m, TEAL, .21, 2.67, .5)
    border(m, RUST, 3.12, 1.74, .55)
    border(m, CREAM, 5.71, .58, .55)
    stitch(m)
    fringe(m)

    # Il campo resta libero per poter appoggiare i piedi del leggio e del microfono.
    wave(m, CREAM, 18.3, 1.56, .55, 16)
    wave(m, OCHRE, 12.5, 6.1, .56, 20)
    wave(m, RUST, .6, 14.4, .6, 25.5)
    wave(m, CREAM, -10.8, 3.08, .58, 31)
    wave(m, OCHRE, -15.75, 1.45, .55, 35)
    sun(m)
    return m.finish(name, 80000)


if __name__ == "__main__":
    export_static(__file__, build)
