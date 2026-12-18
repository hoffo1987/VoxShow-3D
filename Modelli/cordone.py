"""Filo della piantana, passacavo sul piede e presa sullo zoccolo. Misure in cm."""

from math import asin, cos, sin, tau

from mathutils import Vector


# A lampada posata (+0,30), il parquet arriva a +0,285. Lo zoccolo
# comincia a Y=381,50 in sala, a 83,50 dal piede verso −Y in Blender.
FLOOR = -.015
RADIUS = .42
OUTLET_X, OUTLET_Z = -7.31, 7.23
ENTRY_Y = -79.18


def _screw(m, center, axis, radius, angle):
    """Testa bombata con taglio scavato tra le due metà, fondo in ombra."""
    origin, normal = Vector(center), Vector(axis)
    side = normal.cross(Vector((1, 0, 0)))
    u = Vector((cos(angle), 0, 0)) + sin(angle)*side
    v = normal.cross(u)
    m.rod("ink", origin-.13*normal, origin-.036*normal, radius*.97, 28)
    for sign in (-1, 1):
        rings = []
        for h, scale, groove in ((-.056, 1, .14), (-.025, 1, .14),
                                 (-.008, .93, .15), (0, .84, .19)):
            r = scale*radius
            start = asin(groove/scale)
            arc = [start + (tau/2 - 2*start)*i/14 for i in range(15)]
            rings.append([origin + h*normal + sign*r*(u*cos(a)+v*sin(a)) for a in arc])
        first = len(m.faces)
        m.loft("bronze", rings)
        # La parete piana lungo la fessura interrompe la lucidatura del bordo.
        for i in range(1, len(rings)):
            m.surface[first + i*len(arc) - 1] = ("bronze", False)


def _gland(m):
    """Rosetta, serracavo in ottone Ø13 × 17 mm e grano di blocco a taglio."""
    def barrel(slot, profile):
        m.tube(slot, [(0, -d, 1.79, r) for d, r in profile], 44)

    # La battuta entra nel fianco curvo del piede. Il risalto davanti
    # al collarino tiene il tessuto lontano dallo spigolo del metallo.
    barrel("bronze", [(17.1, .52), (17.85, .52), (17.92, .99), (17.96, 1.04),
                      (18.05, 1.04), (18.10, 1.01), (18.13, .94)])
    barrel("brass", [(18.03, .85), (18.10, .95), (18.16, .95), (18.22, .89),
                     (18.24, .81), (18.26, .68), (18.31, .65), (19.57, .65),
                     (19.60, .63), (19.64, .63), (19.67, .65), (19.81, .65),
                     (19.87, .63), (19.92, .58), (19.94, .52)])
    barrel("ink", [(19.83, .46), (19.97, .50), (20.03, .51), (20.08, .50),
                   (20.14, .47), (20.18, .45)])
    _screw(m, (0, -18.93, 2.50), (0, 0, 1), .22, -.56)


def _cord(m):
    """Curve di Bézier tangenti fra loro, poi un quarto di cerchio verso la spina."""
    z = FLOOR + RADIUS
    bend = 2.8
    start = ENTRY_Y + bend
    path = [Vector((0, -19.98, 1.79)), Vector((0, -20.5, 1.79))]

    def segment(p, q, end, steps):
        a, b, c, d = path[-1], Vector(p), Vector(q), Vector(end)
        for j in range(1, steps + 1):
            t = j / steps
            path.append((1-t)**3*a + 3*t*(1-t)**2*b + 3*t*t*(1-t)*c + t**3*d)

    segment((0, -24.4, 1.79), (1.1, -27.1, z), (2.6, -30.7, z), 16)
    segment((4.1, -34.3, z), (5.74, -39.6, z), (5.74, -44.66, z), 16)
    segment((5.74, -55.9, z), (OUTLET_X, -62.1, z), (OUTLET_X, start, z), 36)
    for j in range(1, 17):
        angle = j*tau/64
        path.append(Vector((OUTLET_X, start-bend*sin(angle), z+bend*(1-cos(angle)))))
    path.append(Vector((OUTLET_X, ENTRY_Y, 3.78)))

    # Usando per V la lunghezza reale, la trama mantiene il passo nella curva.
    lengths = [0.]
    for a, b in zip(path, path[1:]):
        lengths.append(lengths[-1] + (b-a).length)
    sides = 24
    first = len(m.faces)
    m.tube("braid", [(*p, RADIUS) for p in path], sides)
    for row in range(len(path)-1):
        v0, v1 = lengths[row]/lengths[-1], lengths[row+1]/lengths[-1]
        for j in range(sides):
            u0, u1 = j/sides, (j+1)/sides
            m.uv[first + row*sides + j] = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    # Entrambe le chiusure sono nascoste dentro i manicotti.
    m.surface[-2:] = [("rubber", False)] * 2


def _outlet(m):
    """Placca avorio per due moduli e presa P40 montata a filo."""
    x, z = OUTLET_X, OUTLET_Z
    m.box("ink", (x, -83.53, z), (8.02, 8.02, .37), 1.03, .11, 6, (90, 0, 0))

    # Cornice con apertura vera. Il bordo interno proietta un'ombra
    # sul frutto da 44,7 × 52,8 mm e sul piccolo giunto perimetrale.
    def ring(y, w, h, r):
        points = []
        for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for j in range(9):
                a = (i+j/8)*tau/4
                points.append((x + sx*(w-r) + r*cos(a), y, z + sz*(h-r) + r*sin(a)))
        return points

    m.loft("ceramic", [ring(*section) for section in (
        (-82.885, 3.69, 3.69, .81), (-82.915, 3.85, 3.85, .94),
        (-82.996, 4.00, 4.00, 1.04), (-83.12, 4.08, 4.08, 1.10),
        (-83.25, 4.10, 4.10, 1.11), (-83.45, 4.10, 4.10, 1.11),
        (-83.50, 4.04, 4.04, 1.06), (-83.50, 2.30, 2.71, .18),
        (-82.98, 2.30, 2.71, .18), (-82.92, 2.33, 2.74, .21),
        (-82.885, 2.39, 2.80, .27), (-82.885, 2.52, 2.93, .38))], closed=True)
    m.box("ceramic", (x, -83.21, z), (4.47, 5.28, .54), .18, .076, 5, (90, 0, 0))
    m.tube("ink", [(x, y, z, r) for y, r in (
        (-83.04, 1.93), (-82.89, 1.93), (-82.85, 1.88))], 48)
    m.loft("ceramic", [[(x+r*cos(j*tau/48), y, z+r*sin(j*tau/48)) for j in range(48)]
                        for y, r in ((-82.82, 2.03), (-82.86, 2.08), (-82.96, 2.11),
                                     (-83.05, 2.11), (-83.05, 1.91), (-82.86, 1.91),
                                     (-82.82, 1.95))], closed=True)


def _plug(m):
    """Spina a squadra. Il guscio si apre lungo la linea tra dorso e impugnatura."""
    x, z = OUTLET_X, OUTLET_Z

    def turn(slot, profile, sides=56):
        # Sezioni parallele anche nel risvolto della sede della vite.
        m.loft(slot, [[(x+r*cos(j*tau/sides), y, z-r*sin(j*tau/sides))
                       for j in range(sides)] for y, r in profile])

    turn("ink", [(-82.99, 1.70), (-82.75, 1.78), (-82.54, 1.78),
                 (-82.49, 1.82), (-82.43, 1.93), (-82.36, 1.95), (-82.32, 1.94)])
    turn("rubber", [(-82.35, 1.91), (-82.31, 2.01), (-82.24, 2.08),
                    (-82.13, 2.11), (-81.99, 2.11), (-81.9, 2.06),
                    (-81.70, 1.97), (-81.42, 1.93), (-80.48, 1.93),
                    (-80.36, 1.91), (-80.33, 1.87)])
    turn("ink", [(-80.42, 1.82), (-80.35, 1.86), (-80.23, 1.86), (-80.15, 1.82)])
    turn("rubber", [(-80.26, 1.83), (-80.22, 1.92), (-80.13, 1.97),
                    (-79.45, 1.97), (-79.14, 1.93), (-78.85, 1.81),
                    (-78.64, 1.64), (-78.47, 1.36), (-78.40, 1.05),
                    (-78.37, .82), (-78.37, .53), (-78.39, .46),
                    (-78.45, .41), (-78.48, .38)])
    # Tre nervature di presa per fianco, raccordate nel corpo.
    for sign in (-1, 1):
        for y in (-81.37, -81.02, -80.67):
            ridge = []
            for j in range(17):
                a = (j/16-.5)*1.6
                r = 1.94 - .08*(2*j/16-1)**8
                ridge.append((x+sign*r*cos(a), y, z+r*sin(a), .085))
            m.tube("rubber", ridge, 10)
    turn("ink", [(-78.54, .32), (-78.46, .38), (-78.44, .33)], 28)
    _screw(m, (x, -78.34, z), (0, 1, 0), .28, .35)

    # Manicotto salvacavo rastremato, con gole a passo costante.
    profile = [(3.54, .45), (3.57, .49), (3.64, .51)]
    for i in range(5):
        h, r = 3.68 + .27*i, .53 + .034*i
        profile.extend(((h, r), (h+.07, r), (h+.11, r-.055),
                        (h+.19, r-.055), (h+.23, r+.012)))
    profile.extend(((5.04, .75), (5.12, .80), (5.54, .82)))
    m.tube("rubber", [(x, ENTRY_Y, h, r) for h, r in profile], 32)


def add_cord(m):
    _gland(m)
    _cord(m)
    _outlet(m)
    _plug(m)
