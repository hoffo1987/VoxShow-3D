"""Divano del ristoro. Due sedute con bordo a cordoncino e schienali capitonné."""

import sys
from math import copysign, cos, radians, sin, tau
from mathutils import Euler, Vector
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def cushion(m, center, width, length, depth, recline=0):
    """Profilo della cucitura integrato nella federa. Rientro centrale a riposo."""
    cloth = "MI_Ocra"
    rot = Euler((radians(recline), 0, 0)).to_matrix()
    # La costa sporge di appena 4 mm dalla fascia laterale.
    profile = [(-1, .77), (-.93, .91), (-.61, .983), (-.22, .998),
               (-.13, 1.0), (-.08, 1.012), (-.015, 1.012), (.04, 1.0),
               (.53, .991), (.8, .956), (.965, .861), (1.03, .668)]
    if recline:
        profile += [(1.08, .39), (1.02, .18), (.85, .075)]
    else:
        profile += [(1.02, .43), (.94, .22)]
    rings = []
    for h, scale in profile:
        ring = []
        # Dal rettangolo morbido del bordo a un avvallamento quasi rotondo.
        exponent = .275 + .55 * (1-scale)**3
        for i in range(28):
            a = i*tau/28
            u, v = cos(a), sin(a)
            x = copysign(abs(u)**exponent, u) * width*scale/2
            y = copysign(abs(v)**exponent, v) * length*scale/2
            z = depth*h/2
            if recline:
                z += .0013*x*x
            else:
                z -= .034*y
            ring.append(Vector(center) + rot @ Vector((x, y, z)))
        rings.append(ring)
    m.loft(cloth, rings)
    if recline:
        p = Vector(center)
        axis = rot @ Vector((0, 0, 1))
        m.tube(cloth, [(*(p + axis*z), r) for z, r in (
            (.42*depth, 1.8), (.474*depth, 1.9), (.5*depth, 1.3))], 12)


def build(name):
    m = Model()
    dark, cloth = "MI_Metallo", "MI_Ocra"
    m.box(dark, (0, 0, 8), (179, 80, 5), 10, 1.9)
    m.box(cloth, (0, 0, 18), (188, 88, 18), 12, 6, 4)
    m.box(cloth, (0, 32, 45), (186, 23, 62), 9, 7, 4)
    for side in (-1, 1):
        for end in (-1, 1):
            m.tube(dark, [(81*side, 33*end, 0, 3.2), (81*side, 33*end, 1.8, 3.5),
                          (79*side, 31*end, 7, 4.65)], 12)
        # Accoglienza del bracciolo più bassa davanti, raccordo alto al dorso.
        start = len(m.vertices)
        m.box(cloth, (83*side, -1.5, 39), (22, 86, 47), 10.75, 9.5, 5)
        for v in m.vertices[start:]:
            t = (v.z-15.5)/47
            v.z += t*(13*((v.y+44.5)/86)**2 - 2)
            v.x += side*t*(1.9 - .017*(v.x-83*side)**2)
        x = 36*side
        cushion(m, (x, -11, 34), 71.2, 68, 20)
        cushion(m, (x, 19, 58), 71.3, 55, 22, 78)
        m.collision((83*side, 0, 53), (22, 84, 21))
    m.collision((0, -1, 21), (185, 85, 42))
    m.collision((0, 25, 63), (144, 32, 42))
    return m.finish(name, 5000)


if __name__ == "__main__":
    export_static(__file__, build)
