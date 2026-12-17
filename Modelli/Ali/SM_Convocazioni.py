"""Centrale di chiamata della produzione. Postazioni radio, matrice e microfono di regia."""
import sys
from math import cos, sin, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comune import export_static
from banco_ala import Joinery, WALNUT, WOOD, DARK, BLACK, GLOW, TEAL, PAPER, OCHRE, RED, STEEL, MESH


def timecode(m):
    # Quarzo da studio con moduli a sette segmenti e spie di aggancio.
    m.panel(DARK, -105.5, 5.18, 198, 45, 10.36, 27.1, 2.43, .73, 6)
    m.panel(BLACK, -105.5, 10.66, 199.8, 41.87, .87, 18.86, 1.53, .32)
    for x, lit in zip((-120, -111.6, -99.4, -91), ("abcdef", "abcdfg", "bc", "abcdfg")):
        for i, (dx, dz, w, h) in enumerate(((0, 6, 5.3, .92), (2.97, 3, .94, 4.93),
                                          (2.97, -3, .94, 4.93), (0, -6, 5.3, .92),
                                          (-2.97, -3, .94, 4.93), (-2.97, 3, .94, 4.93),
                                          (0, 0, 5.3, .92))):
            m.panel(GLOW if "abcdefg"[i] in lit else DARK, x+dx, 11.19, 199.8+dz, w, .29, h, .41)
    for s in (-1, 1):
        m.dial(RED, -105.5, 11, 199.8+3*s, 1.13, .52, 16)
        m.screw(-105.5+19*s, 10.36, 187.8)
    for i in range(10):
        m.panel(TEAL if i == 6 else BLACK, -114.5+2*i, 10.47, 187.8, .89, .41, 2.97, .35)
    m.dial(GLOW, -119, 10.28, 187.8, .78, .51)
    m.dial(RED, -92, 10.28, 187.8, .78, .51)


def slate(m):
    # Asta mobile aperta, col perno posto sul centro del primo tassello.
    m.panel(TEAL, 106, 3.17, 195, 43.56, 6.34, 24.9, 1.74, .57)
    m.panel(PAPER, 106, 6.42, 193.04, 41, .47, 17.76, .71)
    for z in (188.69, 193.54, 197.18):
        m.panel(DARK, 106, 6.71, z, 38.41, .13, .26)
    for j in range(3):
        m.panel(DARK, 93+j*12.77, 6.73, 199.34, 9.91, .21, 1.26)
        m.panel((TEAL, RED, TEAL)[j], 90.3+j*12.77, 6.76, 195.54, 4.39, .24, 1.04)
    for i in range(15):
        m.panel(BLACK, 91+2.2*i, 6.71, 186.45, .34+.29*(i%3), .16, 2)
    for a, z in ((0, 205), (17*pi/180, 211.11)):
        m.panel(BLACK, 87+19*cos(a), 6.86, z+19*sin(a), 44, 2.17, 6.33, .77, .31, tilt=-a*180/pi)
        for j in range(5):
            u = 4+7.86*j
            mat = (PAPER, OCHRE, PAPER, RED, PAPER)[j] if a else PAPER
            m.panel(mat, 87+u*cos(a), 8, z+u*sin(a), 3.31, .23, 5.53,
                    tilt=(29 if a else -29)-a*180/pi)
    m.panel(STEEL, 87, 8.44, 208.04, 5, 1.26, 13.41, 1.32, .19)
    m.hinge(87, 9, 211.11, 1.88)
    m.screw(87, 9, 205)


def callsheet(m, x, z, mat, index):
    # Il foglio avorio si arriccia sopra la cartella di scena. La piega cambia fra le copie.
    m.panel(WALNUT, x, 3.3, 142, 52.96, 3.82, 77.17, 1.76, .45)
    m.panel(MESH, x, 5.62, 142, 51.72, 1.04, 76.34, 1.07, .36)
    m.panel(mat, x+.62, 6.48, z-.92, 45.23, .79, 64.23, .96, .24)
    m.panel(PAPER, x+.26, 6.91, z-.33, 43.68, .2, 63.34, .41)
    sheet = OCHRE if index == 1 else PAPER
    rings = []
    for h, d in [(-31, 9.91), (-30.31, 9.21), (-29, 8.38), (-27, 7.72),
                 (-24, 7.26), (-20, 7.12), (31, 7.12)]:
        rings.append([(x+w, -d+v-.014*w*(d-7.12)*(-1)**index, z+h)
                      for w, v in [(21.42, .13), (-21.42, .13), (-21.42, -.13), (21.42, -.13)]])
    m.loft(sheet, rings)
    m.panel(mat, x, 7.35, z+15.2, 38.73, .24, 13.36, .51)
    m.panel(mat, x, 7.29, z-11.35, 38, .14, .42)
    for j in range(61):
        amplitude = .58+abs(cos(j*.23+index))**3*(1.68+3.16*sin(j*.17+index)**2)
        m.panel(mat, x+(j-30)*.57, 7.31, z-16.11, .33, .18, amplitude)
    for j in range(19):
        m.panel(BLACK, x-18+j*.96, 7.43, z-22.31, .19+(3*j%7)*.071, .32, 2.8)
    for j in range(index+1):
        m.panel(mat, x+6+j*3.23, 7.49, z-22.12, 2.49, .43, 2.47, .39)
    m.panel(RED, x+9.71, 7.46, z-16.04, .34, .16, 7.11)
    for s in (-1, 1):
        m.dial(mat, x+17.4*s, 7.21, z+26.45, 1.47, .21, 16)
        m.dial(DARK, x+17.4*s, 7.39, z+26.45, .89, .22, 16)
    # Pinza da cartellina con ganascia antiscivolo, molla doppia e foro per appenderla.
    m.panel(STEEL, x, 6.81, z+33.44, 16.81, 1.96, 5.43, .89, .27)
    m.panel(DARK, x, 8.26, z+28.74, 15.78, 1.65, 5.76, .83, .32)
    m.panel(BLACK, x, 7.67, z+26, 14.67, .99, 1.11, .36)
    m.rail(STEEL, (x-8.3, 8.49, z+31.71), (x+8.3, 8.49, z+31.71), .71)
    for s in (-1, 1):
        m.screw(x+s*6.66, 7.72, z+34.48)
        m.wire(DARK, [(x+s*(3.52+j*.041), 8.49+cos(j*pi/4), z+31.71+sin(j*pi/4))
                      for j in range(49)], .14, 6)
    m.wire(STEEL, [(x+u, 9.04+v, z+h) for u, v, h in
                   [(-4, 0, 31.7), (-4, 1.66, 34.21), (-2, 2, 35.2), (2, 2, 35.2),
                    (4, 1.66, 34.21), (4, 0, 31.7)]], .38)


def radio(m, x, channel):
    # Portatili sullo zoccolo di ricarica. Batterie, cornici, griglie, prese e selettori.
    m.slab(BLACK, x, 21, 85.93, 13, 14.77, 8.67, 1.94, .72)
    m.slab(DARK, x, 21, 87.62, 13.56, 15.12, 2.41, 1.84, .34)
    m.panel(GLOW if channel else RED, x, 28.64, 87.54, 5, .61, .94, .43)
    m.slab(MESH, x, 20, 99.22, 10.23, 6.87, 22.76, 1.72, .62)
    m.panel(TEAL, x, 23.65, 100, 9.6, 2.29, 19.33, 1.31, .36)
    m.panel(BLACK, x, 24.9, 105, 8.36, .79, 4.89, .81, .21)
    for k in range(7):
        m.panel(GLOW if k <= (2+channel*3) else DARK, x+(k-3)*.84, 25.32, 105.47,
                .45, .2, 1.79)
    for k in range(5):
        m.panel(BLACK, x, 24.87, 97.31+.93*k, 6.59, .54, .62, .28)
    for j in (-1, 0, 1):
        for k in (0, 1):
            m.panel(RED if j==1 and k else BLACK, x+2.41*j, 24.91, 92.74+1.79*k,
                    1.82, .87, 1.25, .48, .26)
    m.turn(DARK, x-2.65, 20, [(110.5, 1.54), (113, 1.54), (114, .99),
                              (125+channel*3, .59), (125.61+channel*3, .41)], 14)
    m.turn(RED, x-2.65, 20, [(112, 1.64), (112.73, 1.64)], 14)
    m.turn(BLACK, x+2.49, 20, [(110.5, 1.46), (113, 1.48), (113.54, 1.21)], 16)
    for j in range(12):
        a = j*pi/6
        m.rail(DARK, (x+2.49+1.46*cos(a), 20+1.46*sin(a), 110.55),
               (x+2.49+1.46*cos(a), 20+1.46*sin(a), 112.93), .17, 6)


def talkback(m):
    # Collo d'oca, capsula orientata verso chi chiama e cuffia antivento.
    m.turn(BLACK, 106, 19.41, [(81.57, 6.4), (84, 6.4), (85.13, 4.34),
                                 (85.84, 2.14), (92, 1.77)])
    path = [(106, 19.41, 90), (106, 19.41, 112), (106.2, 20, 116),
            (107.36, 21, 119), (109.84, 22.25, 122), (113.1, 24, 124),
            (117, 26, 125), (119, 29, 125), (119, 32, 125)]
    m.wire(BLACK, path, 1.08, 12)
    for j in range(26):
        z = 92+j*.76
        m.turn(DARK, 106, 19.41, [(z, 1.13), (z+.41, 1.13)], 12)
    m.bezel(STEEL, 119, 125, [(29.8, 1.31), (31, 2.46), (32.81, 2.46)])
    m.bezel(MESH, 119, 125, [(32.64, 2.64), (33.24, 3.17), (37.9, 3.14),
                              (39.14, 2.78), (40.04, 1.67), (40.33, .81)], 24)
    m.collar(RED, (119, -33.89, 125), (0, 1, 0), 3.33, 3.07, .81)
    m.wire(BLACK, [(106, 13.51, 83), (104, 11, 82.79), (96, 9.81, 82.4),
                   (75, 9, 82.46), (69, 11.72, 82.82), (64, 11.79, 83.36)], .54)


def console(m):
    m.shelf(0, 79.6, 258, 37, thickness=4)
    for s in (-1, 1):
        m.slab(WALNUT, s*65, 21.22, 85.5, 5, 26.36, 7.89, 1.46, .71)
        m.slab(MESH, s*81.2, 21, 83.51, 26.44, 23, 3.91, 1.1, .41)
        for k in range(11):
            m.slab(DARK, s*81.2, 11.53+1.89*k, 85.56, 23.92, .62, .64, .29)
        m.slab(DARK, s*71, 4, 95, 22, 8, 14, .8)
        m.knob(71*s, 8, 95, 3.54, s*53)
        for j in range(15):
            a = (j-7)*pi/10
            m.panel(PAPER, s*71+5.33*sin(a), 8.19, 95+5.33*cos(a), .21, .44,
                    1.44 if j%2 else .81, tilt=a*180/pi)
    m.slab(BLACK, 0, 21.22, 84.29, 125, 25.22, 5.56, 1.17, .58)
    m.slab(TEAL, 0, 21.22, 87.11, 122.61, 24.04, .94, .71, .31)
    for i in range(10):
        x = (i-4.5)*11.77
        if i in (0, 1, 8, 9):
            for j in range(3):
                d = 13.67+j*7.42
                m.slab(DARK, x, d, 87.86, 9.6, 6.88, .91, .91, .26)
                m.slab((PAPER, RED, OCHRE)[(j+i)%3], x, d, 88.61, 7.81, 5.42, 1.44, .91, .48)
                m.slab(BLACK, x, d, 89.34, 3.81, .72, .18)
        else:
            m.slab(BLACK, x, 22, 87.63, 1.42, 17, .21, .67)
            d = 17+(i*7)%11
            m.slab(STEEL, x, d, 88.33, 5.83, 3.21, 1.61, .52, .26)
            m.slab(BLACK, x, d, 89.11, 5.12, .39, .18)
            for j in range(10):
                m.slab(PAPER, x-2.93, 14+1.7*j, 87.67, 1.61 if j%2 else .91, .23, .22)
            m.slab(GLOW if i%2 else RED, x, 11.76, 87.81, 5.71, .96, .47, .34)
    for x in (-58, -35, 35, 58):
        m.dial(BLACK, x, 33.77, 84.38, 1.97, .61, 16)
        m.collar(STEEL, (x, -34.51, 84.38), (0, 1, 0), 1.52, .91, .46, 16)
    m.panel(BLACK, 0, 4.24, 95, 119, 8.48, 14.62, .84, .24)
    # Matrice di ritorno sotto la plancia con prese jack collegate per fila.
    m.slab(DARK, 0, 14.11, 72.21, 136, 28.22, 10.83, .91, .41)
    m.panel(BLACK, 0, 28.54, 72.21, 132, .82, 8.44, .54, .23)
    for i in range(12):
        x = (i-5.5)*10.33
        for z in (70.11, 74.37):
            m.collar(STEEL, (x, -29.42, z), (0, 1, 0), 1.68, 1.11, 1.28, 12)
            m.dial(RED if i%5 == 0 else TEAL, x+3.46, 28.86, z, .61, .45, 10)
    for i, j in ((-5.5, -3.5), (-1.5, 1.5), (3.5, 5.5)):
        for t, z in ((i, 74.37), (j, 70.11)):
            m.bezel(DARK, t*10.33, z, [(29.14, 1), (30.26, 1), (30.36, 1.53),
                                         (33.4, 1.53), (34.55, .91)], 14)
        m.wire(BLACK, [(i*10.33, 34, 74.37), (i*10.33, 37, 73.11),
                       (i*10.33+2, 38, 67.21), ((i+j)*5.165, 37, 63.53),
                       (j*10.33-2, 37.5, 65.12), (j*10.33, 36.2, 68.53),
                       (j*10.33, 34, 70.11)], .69)
    for x in (-118, -103):
        m.wire(BLACK, [(x, 14.22, 83), (x, 9.97, 82.23), (x+2, 7.13, 82.16),
                       (x+10, 4.93, 82.11), (x+10, .51, 82.11)], .51)
    radio(m, -118, 0)
    radio(m, -103, 1)
    talkback(m)


def build(name):
    m = Joinery()
    m.panel(DARK, 0, .74, 141.8, 252, 1.48, 77, 1.08, .42)
    for i, (x, z, mat) in enumerate(((-81, 139, TEAL), (-27, 137, DARK),
                                      (27, 143, RED), (81, 139, TEAL))):
        callsheet(m, x, z, mat, i)
    for s in (-1, 1):
        x = s*117.53
        m.panel(TEAL, x, 4.49, 142, 17.74, 6.17, 77.21, 1.87, .43)
        m.panel(BLACK, x, 7.66, 144, 14.22, .61, 66, 1.62, .22)
        for j in range(3):
            for k in range(19):
                lit = k < 8+(7*j+5*s)%11
                color = DARK if not lit else (RED if k>15 else OCHRE if k>12 else GLOW)
                m.panel(color, x+4.1*(j-1), 8.04, 116+3.18*k, 3.27, .33, 1.63, .38)
        for z in (107, 178):
            m.screw(x, 7.63, z, 38*s)
    timecode(m)
    slate(m)
    m.panel(DARK, 0, 3.94, 197, 160, 7.88, 29, 1.32, .55)
    m.bezel(STEEL, -66, 197, [(7.77, 9.22), (8.64, 9.22), (9.13, 8.23)], 36)
    m.bezel(RED, -66, 197, [(9, 7.98), (10.13, 7.76), (11.26, 6.69), (11.64, 5.33)], 36)
    m.collar(GLOW, (-66, -9.34, 197), (0, 1, 0), 8.49, 7.71, .68, 32)
    console(m)
    return m.finish(name, 95000)


if __name__ == "__main__":
    export_static(__file__, build)
