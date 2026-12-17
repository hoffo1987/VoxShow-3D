"""Profili dei segni in ottone. Il piano di posa a muro è Y = 0, il fronte guarda −Y."""

import sys
from pathlib import Path

from mathutils import Vector
from mathutils.geometry import tessellate_polygon

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


BRASS = "MI_Ottone"


def curve(a, b, c, d, steps=12):
    """Tratto di Bézier senza il punto finale, da raccordare al successivo."""
    return [tuple((1-t)**3*p + 3*t*(1-t)**2*q + 3*t*t*(1-t)*r + t**3*s
                  for p, q, r, s in zip(a, b, c, d))
            for t in (i/steps for i in range(steps))]


def _contour(points, hole):
    loop = [Vector(p) for p in points]
    if (sum(loop[i-1].cross(p) for i, p in enumerate(loop)) < 0) != hole:
        loop.reverse()
    # Il materiale è sempre a sinistra del percorso, anche lungo i fori.
    normals = [(p-loop[i-1]).normalized() for i, p in enumerate(loop)]
    normals = [Vector((-d.y, d.x)) for d in normals]
    return [(v, (a+b)/(1+a.dot(b)))
            for v, a, b in zip(loop, normals, normals[1:]+normals[:1])]


def plate(m, outline, holes=(), bevel=.52, slot=BRASS):
    """Lastra da 26 mm con raccordi pieni sui bordi esterni e interni."""
    contours = [_contour(outline, False)] + [_contour(h, True) for h in holes]
    start = len(m.vertices)
    width = sum(len(c) for c in contours)
    profile = ((.75, bevel), (.75+.293*bevel, .293*bevel), (.75+bevel, 0),
               (3.35-bevel, 0), (3.35-.293*bevel, .293*bevel), (3.35, bevel))
    for k, (depth, inset) in enumerate(profile):
        for loop in contours:
            first = len(m.vertices)
            for i, (p, n) in enumerate(loop):
                x, z = p + inset*n
                m.vertices.append(Vector((x, -depth, z)))
                if k:
                    a, b = first+i, first+(i+1) % len(loop)
                    m.face((a-width, b-width, b, a), slot, True)

    # La fresatura non interrompe la faccia piana. Riutilizza la stessa
    # triangolazione sul retro per tenere chiusi i bordi dei passanti.
    caps = [[p+bevel*n for p, n in loop] for loop in contours]
    vertices = [p for loop in caps for p in loop]
    front = start + (len(profile)-1)*width
    for i, j, k in tessellate_polygon(caps):
        if (vertices[j]-vertices[i]).cross(vertices[k]-vertices[i]) < 0:
            j, k = k, j
        m.face((start+k, start+j, start+i), slot)
        m.face((front+i, front+j, front+k), slot)


def mounts(m, positions):
    for x, z in positions:
        m.tube(BRASS, [(x, y, z, r) for y, r in (
            (0., 1.61), (-.16, 1.61), (-.22, 1.18), (-.75, 1.18))], 8)


def arrow(m, direction):
    """Dardo e asta in un solo pezzo di ottone con angoli addolciti."""
    points = [(40, -3.4), (79.6, -3.4), (67.1, -16.3), (71.9, -21.1),
              (92, 0), (71.9, 21.1), (67.1, 16.3), (79.6, 3.4), (40, 3.4)]
    points = [Vector((x*direction, z)) for x, z in points]
    perimeter = []
    for a, b, c in zip(points[-1:]+points[:-1], points, points[1:]+points[:1]):
        u, v = (a-b).normalized(), (c-b).normalized()
        middle = (u+v).normalized()
        center = b + middle * (1.1/abs(u.cross(middle)))
        start, end = b + u*(center-b).dot(u), b + v*(center-b).dot(v)
        for i in range(5):
            perimeter.append(center + 1.1*(start.lerp(end, i/4)-center).normalized())
    shift = direction*92 - max(perimeter, key=lambda p: abs(p.x)).x
    perimeter = [(p.x + shift, p.y) for p in perimeter]
    plate(m, perimeter, bevel=.3)
    mounts(m, ((direction*x, 0) for x in (45, 80)))
