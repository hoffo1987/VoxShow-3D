"""Divano a due posti su telaio di noce. Il fronte in Blender guarda −Y."""

import sys
from math import cos, exp, radians, sin, tau
from pathlib import Path

from mathutils import Euler, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


VELVET = "MI_Ocra"
TEAL = "MI_Petrolio"
WOOD = "MI_Legno"
BRASS = "MI_Ottone"
LINEN = "MI_Avorio"


def piping(m, slot, path, radius):
    """Cordoncino continuo, con la sezione normale al bordo anche sugli angoli."""
    points = [Vector(p) for p in path]
    rings = []
    for i, p in enumerate(points):
        tangent = (points[(i+1) % len(points)] - points[i-1]).normalized()
        across = tangent.cross(Vector((0, 0, 1))).normalized()
        up = across.cross(tangent)
        rings.append([p + radius * (cos(a)*up + sin(a)*across) for a in (k*tau/8 for k in range(8))])
    m.loft(slot, rings, closed=True)


def contour(a, power):
    x, y = cos(a), sin(a)
    k = (abs(x)**power + abs(y)**power)**(-1/power)
    return x*k, y*k


def cushion(m, center, size, angles=(0, 0, 0), *, seat=False, throw=False):
    """Due facce imbottite, fianchi trattenuti dalla cucitura e piegoline diagonali."""
    width, length, depth = (s/2 for s in size)
    phase = center[0] * .12
    start = len(m.vertices)
    transform = Euler(tuple(radians(a) for a in angles)).to_matrix()
    # Il cuscino libero ha punte più sottili. Su quello di seduta pesa il corpo.
    def ring(r, h):
        points = []
        for i in range(80):
            a = tau*i/80
            u, v = contour(a, 3 + (8 if throw else 5)*r)
            corner = (u*v)**4
            x, y, z = width*r*u, length*r*v, depth*h
            if throw:
                z *= 1 - .6*r*corner
                z += .9*sin(2*a + .51)*r*r
                x *= 1 - .074*(1 - v*v)*r
                y *= 1 - .085*(1 - u*u)*r
            elif seat:
                z -= .028*y + 1.05*exp(-((x/20)**2+(y/19)**2))*max(0, h)
            else:
                z += .00155*x*x
                y += .62*r*sin(4*a+phase)
                if h > 0:
                    # La tensione del tessuto si attenua intorno al bottone.
                    z -= h * 2.95 * exp(-((x/6)**2 + (y/5.5)**2))
                    z -= h * .48 * exp(-((x/12)**2 + (y/10)**2))*cos(4*a + phase)
            pull = exp(-((r - .81)/.18)**2) * max(0, h)
            z -= pull * (.12 + .72*abs(u*v)) * (.5+.5*cos(24*a+6*r+phase))**3
            points.append((x, y, z))
        return points

    side = [(.70,-.92), (.86,-.84), (.955,-.67), (.99,-.42), (1,-.19), (.994,-.05),
            (.991,0), (.994,.05), (1,.19), (.996,.34), (.982,.53), (.956,.68), (.92,.77)]
    crown = [(r, 1.09-.32*(r/.92)**3) for r in (.88,.84,.80,.76,.72,.68,.63,.57,.51,.45,.39,.33,.28,
                                                  .23,.19,.15,.12,.09,.06,.035)]
    m.loft(TEAL if throw else VELVET, [ring(r, h) for r, h in side+crown])
    piping(m, LINEN if throw else VELVET, ring(1.001, 0), .32 if throw else .37)
    if not seat and not throw:
        m.tube(VELVET, [(0, 0, depth*1.09 + z, radius)
                        for z, radius in ((-3.8,1.3),(-2.87,1.63),(-2.57,1.53),(-2.32,1.02))], 24)
    for i in range(start, len(m.vertices)):
        m.vertices[i] = Vector(center) + transform @ m.vertices[i]


def bolster(m):
    """Rullo in tessuto con capi arricciati e passamaneria avorio."""
    start = len(m.vertices)
    sections = [(-19.1, 2), (-19.6, 6), (-19.5, 8), (-19.1, 9.2), (-18.7, 9.55),
                (-18.35, 9.7), (-17.9, 9.58), (-16.1, 9.75), (-15.55, 9.8),
                (-14, 9.9), (-12.3, 10), (-11.6, 10), (-11.1, 10), (-7.5, 10.1)]
    profile = sections + [(0, 10.35)] + [(-x, r) for x, r in reversed(sections)]
    def ring(x, r):
        return [(x, q*cos(a), q*sin(a)) for a in (tau*i/64 for i in range(64))
                for q in (r - .28*exp(-((19-abs(x))/2.4)**2)*cos(14*a+x*.24),)]
    offset = len(m.surface)
    m.loft(TEAL, [ring(x, r) for x, r in profile])
    for i, (x, _) in enumerate(profile[:-1]):
        t = abs((x+profile[i+1][0])/2)
        if 15.55 <= t <= 16.1 or 12.3 <= t <= 14 or 11.1 <= t <= 11.6 or 18.35 <= t <= 18.7:
            first = offset + 64*i
            m.surface[first:first+64] = [(LINEN, True)]*64
    for side in (-1, 1):
        m.rod(TEAL, (19*side, 0, 0), (19.57*side, 0, 0), 1.65, 24)
    rot = Euler((0, radians(-1.5), radians(24))).to_matrix()
    for i in range(start, len(m.vertices)):
        m.vertices[i] = Vector((46, -9, 54)) + rot @ m.vertices[i]


def build(name):
    m = Model()
    for side in (-1, 1):
        for end in (-1, 1):
            # Piedi inclinati con puntali in ottone.
            def foot(z, radius):
                return ((81-.29*z)*side, (33-.22*z)*end, z, radius)
            m.tube(BRASS, [foot(.588, 1.72), foot(.82, 1.98), foot(3.9, 2.35), foot(4.09, 2.24)], 24)
            m.tube(WOOD, [foot(3.9, 2.28), foot(4.28, 2.32), foot(12, 3.34)], 24)
    m.box(WOOD, (0, 0, 12.5), (184, 83, 5), 10, 1.5, 8)
    m.box(BRASS, (0, 0, 12.5), (184.2, 83.2, .38), 10.1, .10, 8)
    m.box(VELVET, (0, 0, 20.25), (188, 88, 12), 12, 5, 9)
    m.box(VELVET, (0, 32, 46), (184, 23, 60), 10, 8, 8)
    for side in (-1, 1):
        start = len(m.vertices)
        m.box(VELVET, (83*side, -1.5, 40.5), (22, 86, 45), 10.8, 9.4, 10)
        # Il cordoncino segue l'ultimo anello prima del raccordo superiore.
        rim = [tuple(v) for v in m.vertices[start+3*44:start+4*44]]
        piping(m, VELVET, rim, .33)
        for v in m.vertices[start:]:
            t = (v.z-18)/45
            v.z += t*(14*((v.y+44.5)/86)**2 - 1)
            v.x += side*t*(1.9 - .014*(v.x-83*side)**2)
        x = 36*side
        cushion(m, (x, -10.5, 34.8), (71.8, 68, 19.2), seat=True)
        cushion(m, (x, 19, 62), (72.1, 50, 23), (76, 0, 0))
        m.collision((83*side, 0, 53), (22, 84, 21))
    cushion(m, (-47, -2, 60), (39, 38, 17), (67, -11, 14), throw=True)
    bolster(m)
    m.collision((0, -1, 21), (185, 85, 42))
    m.collision((0, 25, 64), (144, 32, 44))
    return m.finish(name, 80000)


if __name__ == "__main__":
    export_static(__file__, build)
