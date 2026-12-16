"""Divano a due posti su telaio di noce. Il fronte in Blender guarda −Y."""

import sys
from math import cos, exp, log, radians, sin, tau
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


def settle(p, base):
    """Il bordo inferiore si allarga nella zona compressa dalla seduta."""
    if p.z < base+7:
        p.z = base + log(1+exp(p.z-base))
    return p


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
                z *= 1 - .62*r**3*corner
                z += 1.15*sin(2*a + .51)*r*r
                z -= max(0, h)*1.47*exp(-((x/4.6)**2+(y/4.3)**2))
                x *= 1 - .074*(1 - v*v)*r
                y *= 1 - .085*(1 - u*u)*r
            elif seat:
                z -= .028*y + 1.4*exp(-((x/20)**2+(y/19)**2))*max(0, h)
                z -= max(0, h)*.85*exp(-(((x-11)/13)**2+((y+1)/11)**2))
            else:
                z += .00155*x*x
                y += .62*r*sin(4*a+phase)
                if h > 0:
                    # La tensione del tessuto si attenua intorno al bottone.
                    z -= h * 2.95 * exp(-((x/6)**2 + (y/5.5)**2))
                    z -= h * .58 * exp(-((x/12)**2 + (y/10)**2))*cos(4*a + phase)*min(1,r*8)
            pull = exp(-((r - .81)/.18)**2) * max(0, h)
            z -= pull * (.29 + .92*abs(u*v)) * (.5+.5*cos(16*a+5*r+phase+sin(7*a)))**3
            z += r*r*(.31*sin(3*a+phase) + .21*sin(7*a+3*r))
            y += r*r*.35*sin(5*a+phase+1.6*h)
            points.append((x, y, z))
        return points

    side = [(.70,-.92), (.86,-.84), (.955,-.67), (.99,-.42), (1,-.19), (.994,-.05),
            (.991,0), (.994,.05), (1,.19), (.996,.34), (.982,.53), (.956,.68), (.92,.77)]
    crown = [(r, 1.09-.32*(r/.92)**3) for r in (.88,.84,.80,.76,.72,.68,.63,.57,.51,.45,.39,.33,.28,
                                                  .23,.19,.15,.12,.09,.06,.035)]
    offset = len(m.surface)
    if throw:
        crown.insert(2, (.827, 1.09-.32*(.827/.92)**3))
    m.loft(TEAL if throw else VELVET, [ring(r, h) for r, h in side+crown])
    if throw:
        # Piccolo impunto discontinuo, parallelo al profilo del cuscino.
        for i in range(0,80,2):
            m.surface[offset+80*(len(side)+1)+i] = (LINEN, True)
    piping(m, LINEN if throw else VELVET, ring(1.001, 0), .32 if throw else .37)
    if not seat:
        button = depth*1.09 - (1.55 if throw else 3.06)
        m.tube(TEAL if throw else VELVET, [(0, 0, button + z, radius)
               for z, radius in ((-.62,1.3),(.25,1.62),(.57,1.57),(.82,1.21),(.96,.54))], 24)
        if throw:
            m.collar(LINEN, (0,0,button+.46), (0,0,1), 1.63, 1.39, .16, 24)
    for i in range(start, len(m.vertices)):
        p = Vector(center) + transform @ m.vertices[i]
        m.vertices[i] = settle(p,42.1) if throw else p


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
        m.vertices[i] = settle(Vector((46, -9, 52.15)) + rot @ m.vertices[i],42.1)


def armrest(m, side):
    """Sezioni trasversali. La calotta e il plaid condividono la curva d'appoggio."""
    sections = []
    for j in range(41):
        y = -44.5 + 86*(.5-.5*cos(tau*j/80))
        end = max(0,(abs(y+1.5)-32.2)/10.8)
        k = (.04+.96*(1-end*end))**.5
        lift = 14*((y+44.5)/86)**2
        ring = []
        for i in range(49):
            a = tau*i/48
            x = 11*k*cos(a)
            if i == 24:
                ring.append((83*side+x,y,25.5))
                ring.append((83*side+x*1.024,y,38+.39*lift))
            if i < 24:
                z = 25.5 - 7.5*k*sin(a)
            else:
                z = 51 + lift - 11*k*sin(a)
            ring.append((83*side+x,y,z))
        ring.append((83*side+11*k*1.024,y,38+.39*lift))
        sections.append(ring)
    m.loft(VELVET, sections)
    for row in (7,33):
        rim = sections[row]
        path = [Vector(p) for p in rim]
        rings = []
        for i, p in enumerate(path):
            tangent = (path[(i+1)%len(path)]-path[i-1]).normalized()
            axis = Vector((0,1,0))
            across = tangent.cross(axis)
            rings.append([p+.34*(cos(a)*axis+sin(a)*across) for a in (j*tau/8 for j in range(8))])
        m.loft(VELVET, rings, closed=True)


def blanket(m):
    """Plaid sul bracciolo. La trama si allenta alle due estremità del risvolto."""
    guide = [(69,41.25), (69.5,44.45), (70.45,49)]
    guide += [(83-11.43*cos(i*tau/24),51+11.43*sin(i*tau/24)) for i in range(13)]
    guide += [(94.55,49), (94.49,45), (94.55,41),
             (94.89,37.25), (95,35), (95.14,33.85), (95.36,33.11),
             (95.39,32.33), (95.26,30.73), (95.09,29.9), (95.18,29.18)]
    count = len(guide)
    def section(t):
        bands = []
        for i, (x,z) in enumerate(guide):
            prev, nxt = guide[max(0,i-1)], guide[min(count-1,i+1)]
            normal = Vector((prev[1]-nxt[1], 0, nxt[0]-prev[0])).normalized()
            y = -34+26*t+1.63*sin(i*.27+t)-1.9*t*t
            z += 14*((y+44.5)/86)**2 + max(0, (i-17)/10)*(.65*sin(9*t)+1.9*t)
            fold = .33*(1+sin(19*t+.25*i+sin(i*.28))) + .117*cos(35*t-.1*i)
            p = Vector((x,y,z)) + normal*fold
            bands.append((p+normal*.42, p-normal*.42))
        return [v[0] for v in bands]+[v[1] for v in reversed(bands)]
    start = len(m.surface)
    rows = 54
    strips = [section(i/rows) for i in range(rows+1)]
    m.loft(LINEN, strips)
    for row in range(rows):
        for i in range(count-1):
            selvage = min(row, rows-row-1)
            if i in (20, 23, 24) or selvage in (1, 4, 5, 6):
                slot = VELVET if i in (20, 24) and selvage in (4, 5, 6) else TEAL
                for j in (i, 2*count-2-i):
                    m.surface[start+row*2*count+j] = (slot, True)
    for i in range(1,rows,2):
        p = (strips[i][count-1]+strips[i][count])*.5
        m.tube(LINEN, [(*(p+Vector((.12*sin(i+h), .28*sin(i*.61+h*.28), -h))),r)
                       for h,r in ((-.31,.17),(.45,.22),(.97,.29),(1.38,.18),(3.86,.24),
                                   (5.45+.65*sin(i),.31))], 8)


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
        armrest(m, side)
        x = 36*side
        cushion(m, (x, -10.5, 34.8), (71.8, 68, 19.2), seat=True)
        cushion(m, (x, 19, 62), (72.1, 50, 23), (76, 0, 0))
        m.collision((83*side, 0, 53), (22, 84, 21))
    cushion(m, (-47, -3, 60), (39, 38, 17), (67, -6, 14), throw=True)
    bolster(m)
    blanket(m)
    m.collision((0, -1, 21), (185, 85, 42))
    m.collision((0, 25, 64), (144, 32, 44))
    return m.finish(name, 80000)


if __name__ == "__main__":
    export_static(__file__, build)
