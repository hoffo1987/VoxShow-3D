"""Frollino con bordo smerlato, fondo tostato e gocce di cioccolato."""

import sys
from math import cos, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


HONEY = "MI_Ocra"
TOAST = "MI_Camoscio"
COCOA = "MI_Capelli"


def build(name):
    m = Model()
    rings = []
    for r,z in ((2.24,0), (2.54,.12), (2.71,.42), (2.69,.99), (2.5,1.28), (2.05,1.43), (.96,1.5)):
        ring = []
        for i in range(80):
            a = tau*i/80
            radius = r + .089*sin(16*a) + .051*cos(5*a) + .045*sin(3*a)
            ring.append((radius*cos(a), radius*sin(a), z + (.036*cos(7*a) if z else 0)))
        rings.append(ring)
    m.loft(HONEY, rings)
    for i in range(80):
        m.surface[i] = (TOAST, True)
    m.surface[-2] = (TOAST, False)
    # Spirale irregolare sul dorso e qualche frammento affiorante sul fondo.
    for j in range(13):
        a = 2.4*j+.13*cos(j*2.7)
        x,y = .606*j**.5*cos(a), .606*j**.5*sin(a)
        z = 1.49-.008*j
        r = .203+.068*cos(3*j)
        m.tube(COCOA, [(x+d,y,z+h,k*r) for d,h,k in (
            (0,-.23,1.17), (0,.034,1), (.02,.104,.71), (.06,.147,.38))], 8)
        if j%3 == 0:
            m.rod(COCOA, (-x,y,-.008), (-x,y,.04), r*.69, 8)
    body = Model()
    body.loft(HONEY, [[(r*cos(t),r*sin(t),z) for t in (tau*i/16 for i in range(16))]
                      for r,z in ((2.5,0),(2.78,.76),(2.34,1.43),(1.72,1.62))])
    body.finish(f"UCX_{name}_00", 130).data.materials.clear()
    return m.finish(name, 2500)


if __name__ == "__main__":
    export_static(__file__, build)
