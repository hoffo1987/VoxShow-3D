"""Biblioteca dei copioni. Sedute sagomate sul corpo e leggio a doppio snodo."""
import sys
from math import cos, sin, pi, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comune import export_static
from banco_ala import Joinery, WALNUT, WOOD, DARK, BLACK, GLOW, TEAL, PAPER, OCHRE, RED, STEEL, MESH

VELVET, FELT = "MI_Parete", "MI_Tela"


def upholstery(m, x, mode):
    # La sezione si arrotonda verso il centro. Gli avvallamenti e le pieghe dei
    # bottoni sono calcolati sulla stessa pelle che termina nel cordoncino.
    back = mode == "back"
    pillow = mode == "pillow"
    a, b = (17.52, 16.13) if pillow else (35.11, 29.08 if back else 26.81)
    n = 64 if not pillow else 48
    surface = FELT if pillow else VELVET
    reverse = MESH if pillow else FELT
    buttons = [(u, v) for u in (-18, 0, 18) for v in (-8, 10)] if back else []

    def shape(u, v, h):
        if back:
            return (x+u, 13.7-.173*v+h, 76+v)
        if pillow:
            return (x+.967*u+.221*v, 36-.33*v+.137*u+.68*h, 65+.97*v-.226*u+.12*h)
        return (x+u, 43.1-v, 30.72+h)

    def peak(u, v):
        q = (u/a)**4+(v/b)**4
        value = (15.92 if back else 17.46)-q*3.5
        if not back and not pillow:
            value -= 1.43*exp(-((u/16)**2+(v/14)**2))
        if pillow:
            value += 1.86*(1-(u/a)**2)*(1-(v/b)**2)
        for dx, dy in buttons:
            l, t = u-dx, v-dy
            value -= 2.98*exp(-.112*(l*l+t*t))
            value -= .45*exp(-.09*l*l-.59*(t-.57*l)**2)
        return value+.31*q*sin(.89*u+.37*v)*sin(.78*v-.22*u)

    def contour(j, r, h=None):
        angle = j*2*pi/n
        c, s = cos(angle), sin(angle)
        scale = r*(.963/(c**6+s**6)**(1/6)+.037)
        u, v = a*c*scale, b*s*scale
        return shape(u, v, peak(u, v) if h is None else h)

    levels = [(.82, -.34), (.92, .6), (.986, 2.6), (1, 5), (1, 8), (.986, 9.91)]
    rings = [[contour(j, r, h) for j in range(n)] for r, h in levels]
    rings.extend([[contour(j, .948*(1-i/20)) for j in range(n)] for i in range(20)])
    start = len(m.faces)
    m.loft(surface, [[(u, -d, z) for u, d, z in row] for row in rings])
    for i in range(n*4):
        m.surface[start+i] = (reverse, True)
    m.surface[-2] = (reverse, False)
    m.piping(MESH if back else reverse, [contour(j, 1.002, 8) for j in range(n)], .47)
    for u, v in buttons:
        h = peak(u, v)
        p, d, z = shape(u, v, h)
        m.bezel(FELT, p, z, [(d-.17, 1.17), (d+1.14, 1.32), (d+1.64, .89)], 14)
        m.dial(VELVET, p, d+1.59, z, .44, .17, 10)
    if pillow:
        for i in range(4):
            path = []
            for j in range(20):
                u, v = -12.54+1.32*j, (i-1.5)*3+2.61*sin(j*pi/9)
                path.append(shape(u, v, peak(u, v)+.14))
            m.wire(OCHRE if i%2 else MESH, path, .29, 6)


def couch(m):
    # Multistrato curvato in un pezzo, sotto le due sedute. La sezione passa dalla
    # fascia anteriore alla tangente del dorso senza spigoli contro il velluto.
    profile = [(66.31, 25.47), (66.97, 26.41), (66.84, 29.61),
               (66.11, 30.5), (25, 30.5), (21.16, 31.31), (18.71, 34),
               (17.22, 38.21), (6.48, 101.92), (2.31, 101.39), (12.36, 36.2),
               (13.58, 31.3), (16.71, 27.57), (21.56, 25.47)]
    m.loft(WALNUT, [[(u, -d, z) for d, z in reversed(profile)] for u in (-72, 72)])
    for s in (-1, 1):
        for d in (15, 57):
            u = s*56
            m.turn(DARK, u, d, [(0, 2.4), (1.69, 2.57), (3, 2.07), (5, 2.07)], 16)
            m.tube(WOOD, [(u, -d, 3.26, 2.14), (u, -d, 5, 2.36),
                          (s*49, -30 if d == 15 else -45, 22.26, 3.73)], 16)
        m.slab(DARK, s*49, 37.5, 23.42, 10.3, 35, 4.11, 2.18, .73)
        for d in (26, 50):
            m.rail(STEEL, (s*72.39, d, 28), (s*72.39, d, 58), 1.33)
            m.rail(DARK, (s*72.39, d, 25.19), (s*72.39, d, 34), 2.13)
        m.slab(WALNUT, s*72.39, 38, 57.32, 8.77, 47.18, 4, 3.34, .71, 6)
        m.slab(MESH, s*72.39, 38, 61.22, 9.44, 46, 5.32, 4.55, 2.51, 8)
        m.rim(FELT, s*72.39, 38, 61.21, 9.88, 46.44, 4.77, .57, .41, 6, True)
        upholstery(m, s*35.39, "seat")
        upholstery(m, s*35.39, "back")
    upholstery(m, -46.5, "pillow")


def shelves(m):
    x = -103
    for s in (-1, 1):
        a = x+s*23.5
        for d in (4, 37):
            m.slab(DARK, a, d, 102, 3.12, 3.15, 204, .56, .24)
            m.slab(BLACK, a, d, 1.61, 3.73, 3.74, 3.22, .58, .25)
        for z in (5, 38, 67, 114, 155, 201):
            m.slab(DARK, a, 20.5, z, 3.12, 33, 2.87, .42, .22)
            m.screw(a, 38.57, z, s*z)
    m.panel(WALNUT, x, 2, 102, 46, 4, 200, .82, .31)
    for z in (6, 39, 68, 115, 156, 202):
        m.slab(WOOD, x, 21.67, z, 44.12, 35.33, 3, 1.11, .38)
    # Volumi con sovraccoperta, dorsi tondi, etichette e blocco delle pagine.
    for row, (z, count, h) in enumerate(((7.5, 8, 29), (116.5, 9, 37), (157.5, 7, 41))):
        for j in range(count):
            u = x-19.2+j*4.74
            length = h-1-(j*5+row)%8
            d = 33-(j*3+row)%5
            mat = (TEAL, VELVET, DARK, PAPER, OCHRE, FELT, RED)[(j+2*row)%7]
            m.slab(PAPER, u, d-11, z+length/2, 3.9, 21, length-.77, .39)
            for s in (-1, 1):
                m.slab(mat, u+2.07*s, d-11, z+length/2, .28, 22.53, length, .12)
            m.slab(mat, u, d, z+length/2, 4.45, 4.93, length, 2.17, .37, 4)
            m.panel(PAPER if mat != PAPER else TEAL, u, d+2.35, z+.69*length, 2.79, .41, 7)
            m.dial(BLACK, u, d+2.35, z+4.41, 1.03, .17, 10)
            for k in range(3):
                m.panel(DARK if mat != PAPER else PAPER, u, d+2.57, z+.69*length+2-k*1.23,
                        1.91 if k < 2 else 1.19, .13, .32)
        m.slab(STEEL, x+count*4.74-21.28, 20, z+9.75, .86, 14, 19.5, .33, .13)
    # Album orizzontali, legature a vite e una scatola per le parti ancora da leggere.
    for i in range(6):
        z, u = 42.26+3.52*i, x+2.18*cos(i)
        m.slab(PAPER, u, 22, z, 32, 24.7, 2.98, .51)
        mat = (FELT, OCHRE, WALNUT, VELVET, BLACK, TEAL)[i]
        m.rail(mat, (u-16.61, 34.11, z), (u+16.61, 34.11, z), 1.77, 14)
        for s in (-1, 1):
            m.slab(mat, u, 22, z+1.6*s, 33.26, 25.11, .33, .71)
            m.dial(STEEL, u+13.41*s, 35.66, z, .71, .31, 10)
    m.slab(FELT, x, 20, 214.14, 38.43, 30, 21.31, 1.31, .49)
    m.slab(TEAL, x, 20, 225.74, 39.96, 31.32, 3.28, 1.14, .49)
    m.handle(x, 35, 217.1, 12.31)
    m.tag(x, 34.94, 208.78, 13.42, 4.86)
    for i in range(5):
        d, w = 9+4.29*i, 29.7+i%2
        top = 111-i*3.1
        m.panel(PAPER, x+1, d, (69.5+top)/2, w, 3.81, top-69.5, .86, .28)
        m.panel((TEAL, BLACK, OCHRE, RED, TEAL)[i], x+1, d+1.94, (69.5+top)/2, w+.62, .31, top-69.47)
        m.panel(PAPER, x+1, d+2.11, top-1.6, 21, .22, .74)
    m.panel(DARK, x, 31, 82.4, 43.96, .99, 25.8, 1.31, .29)
    for s in (-1, 1):
        m.panel(TEAL, x+18.47*s, 31.5, 82.4, 4.18, .41, 24, .44)
        for z in (73, 92):
            m.screw(x+18.47*s, 31.71, z)
    m.rail(STEEL, (x-22, 31, 95.25), (x+22, 31, 95.25), .84)


def lamp(m):
    # Due aste per lato, molla di trazione avvolta attorno alla guida inferiore.
    m.panel(BLACK, 102, 3.38, 134, 13.41, 6.76, 25.73, 1.83, .67)
    for z in (124, 144):
        m.screw(102, 6.79, z)
    m.dial(STEEL, 102, 6.35, 134, 3.97, 23)
    joints = [(102, 134), (121, 177), (78, 162)]
    for x, z in joints:
        m.dial(DARK, x, 27, z, 4.09, 8.3, 20)
        m.hinge(x, 35.2, z, 3.82)
    for (x, z), (u, h) in zip(joints, joints[1:]):
        for d in (28, 34):
            m.rail(DARK, (x, d, z), (u, d, h), 1.28)
        m.rail(STEEL, (x, 31, z), (u, 31, h), 1.17)
    m.wire(BLACK, [(102, 6.4, 129), (102, 18, 123), (104, 26, 125),
                   (108, 31, 137), (126, 31, 175), (126, 31, 179),
                   (123, 31, 182), (118, 31, 181), (79, 31, 166), (77, 31, 162)], .58)
    m.wire(STEEL, [(102+19*t+1.98*cos(a), 34+1.98*sin(a), 134+43*t-.88*cos(a))
                   for j in range(145) for t, a in [(.15+.45*j/144, j*pi*.25)]], .32, 6)
    m.turn(DARK, 78, 31, [(145, 12.93), (146.71, 13.22), (153.22, 7.18),
                             (154.33, 6.42), (154.61, 4.6), (159.94, 4.34)], 32)
    m.turn(GLOW, 78, 31, [(143.62, 8), (144, 11.41), (145.15, 11.92)], 32)
    m.collar(TEAL, (78, -31, 145.88), (0, 0, 1), 13.61, 12.29, 2.29, 32)
    for j in range(24):
        t = 2*pi*j/24
        m.rail(STEEL, (78+4.51*cos(t), 31+4.51*sin(t), 154.43),
               (78+4.51*cos(t), 31+4.51*sin(t), 158.56), .44, 6)


def pencils(m, x):
    m.turn(TEAL, x, 14, [(70, 5), (70.56, 5.57), (82, 6.31),
                         (82.33, 6), (82, 5.62), (71.4, 4.93)], 26)
    for z, r in [(71.2, 5.86), (80.8, 6.45)]:
        m.collar(STEEL, (x, -14, z), (0, 0, 1), r, r-.46, .81)
    for j in range(8):
        a, h = .25*pi*j, 88+(j*5%7)
        u, v = cos(a), sin(a)
        def point(r, z):
            return (x+u*r, 14+v*r, z)
        m.rail((OCHRE, RED, PAPER)[j%3], point(2.81, 71.4), point(5, h), .59, 6)
        m.tube(WOOD, [(x+5*u, -14-5*v, h-.14, .6),
                      (x+5.25*u, -14-5.25*v, h+1.9, .18)], 6)
        m.rail(BLACK, point(5.25, h+1.83), point(5.31, h+2.38), .17, 6)


def lectern(m):
    # Prisma porta-fogli inclinato. I profili delle pagine e la stampa sono locali
    # al piano e seguono il dorso. Si trasforma l'insieme una sola volta.
    x = 104
    start = len(m.vertices)
    m.slab(WALNUT, 0, 0, 0, 49.62, 37, 2.36, 1.47, .39, 6)
    m.slab(MESH, 0, 0, 1.32, 47.81, 35.54, .33, 1.19)
    m.slab(DARK, 0, 16.41, 3.82, 45, 1.09, 6.72, .46, .22)
    m.rail(STEEL, (-22.44, 16.41, 7.17), (22.44, 16.41, 7.17), .54)
    heights = [(0, 1.36), (1, 1.94), (2.4, 2.49), (4.32, 2.83),
               (8, 2.86), (13.36, 2.37), (17.26, 2.04), (20.55, 1.98)]
    for s in (-1, 1):
        m.slab(TEAL, s*10.61, 0, 1.73, 21.19, 31.42, .51, .49)
        rings = [[(s*u, v*s, 1.94+h) for v, h in [(-15.27, 0), (15.27, 0),
                                                     (15.27, t), (-15.27, t)]] for u, t in heights]
        m.loft(PAPER, rings)
        for j in range(4):
            m.rail(WOOD, (s*20.52, -15.21, 2.22+j*.41),
                   (s*20.52, 15.21, 2.22+j*.41), .059, 6)
        for j in range(21):
            v = -12.57+j*1.22
            if j%7 == 6:
                continue
            if j%7 == 0:
                m.wire(TEAL, [(s*u, v, h+2) for u, h in heights[3:5]], .29, 6)
            else:
                last = 6 if j%7==5 else 7
                m.wire(BLACK, [(s*u, v, h+1.98) for u, h in heights[2:last]], .102, 6)
        for v in (-7.66, 6.97):
            m.wire(RED, [(s*u, v, h+2.09) for u, h in heights[3:7]], .086, 6)
        for j in range(3):
            m.slab((OCHRE, RED, TEAL)[j], s*21.57, -11.92+9.22*j, 2.59+.42*j,
                   2.5, 4.17, .24, .26)
    m.rail(RED, (0, -14.46, 3.26), (0, 15.14, 3.26), .25)
    m.rail(OCHRE, (-16, 15.39, 5.27), (2.19, 15.39, 5.27), .49, 6)
    m.tube(WOOD, [(2.19, -15.39, 5.27, .49), (3.81, -15.39, 5.27, .13)], 6)
    m.rail(BLACK, (3.77, 15.39, 5.27), (4.09, 15.39, 5.27), .13)
    # Pinze fermapagina ai due estremi.
    for s in (-1, 1):
        m.wire(STEEL, [(s*u, d, h) for u, d, h in
                       [(22, 14, 1.37), (22, 14, 4.27), (21.33, 14, 5),
                        (20, 14, 5), (16.33, 14, 4.29)]], .29)
        m.rail(MESH, (s*18, 14, 4.52), (s*16, 14, 4.21), .46)
    a = 38*pi/180
    for p in m.vertices[start:]:
        u, v, h = p
        p[:] = (x+u, -44+v*cos(a)-h*sin(a), 90+v*sin(a)+h*cos(a))


def table(m):
    x = 104
    m.slab(DARK, x, 36, 1.56, 42, 50, 3.12, 4.16, .91, 6)
    m.turn(BLACK, x, 36, [(3, 12), (5.66, 10.12), (8, 4.54), (39, 4.4)], 22)
    m.turn(STEEL, x, 36, [(38, 3.61), (61, 3.61), (63, 5.6), (65, 12.33)])
    m.turn(DARK, x, 36, [(36, 5.83), (42, 5.83)])
    m.knob(x, 41.45, 39.33, 2.67, -39)
    m.slab(WOOD, x, 36, 67.42, 51, 63.41, 5.16, 2.11, .82)
    pencils(m, x)
    for s in (-1, 1):
        u = x+16.71*s
        m.slab(DARK, u, 41, 70.99, 5.33, 35, 2.07, .81, .34)
        for d in (25, 55):
            m.rail(DARK, (u, d, 71), (u, 41, 88), 1.69)
        m.rail(STEEL, (u-3.66, 41, 88), (u+3.66, 41, 88), 2.65, 16)
        m.rail(BLACK, (u+s*3.6, 41, 88), (u+s*5.61, 41, 88), 3.48, 16)
    lectern(m)


def build(name):
    m = Joinery()
    couch(m)
    shelves(m)
    lamp(m)
    table(m)
    m.panel(BLACK, 0, 4.8, 184, 128, 9.6, 23.88, 1.27, .33)
    m.panel(TEAL, 0, 10.32, 184, 127.5, 1.79, 23.17, .91, .28)
    for s in (-1, 1):
        m.screw(60*s, 11.23, 184)
    m.slab(GLOW, 0, 7, 171.77, 119, 3, .81, .94, .19)
    return m.finish(name, 95000)


if __name__ == "__main__":
    export_static(__file__, build)
