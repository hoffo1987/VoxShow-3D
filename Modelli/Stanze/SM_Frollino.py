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
    for r,z in ((2.24,0), (2.54,.12), (2.71,.42), (2.69,.99), (2.5,1.28),
                (2.38,1.36), (2.28,1.26), (2.17,1.39), (2.05,1.43), (.96,1.5)):
        ring = []
        for i in range(80):
            a = tau*i/80
            radius = r + .089*sin(16*a) + .051*cos(5*a) + .045*sin(3*a)
            # La pressione dello stampo scava sedici tacche tra le creste dorate.
            scallop = .082*(1-sin(16*a)) if 2.38 <= r <= 2.5 and z > 1 else 0
            ring.append((radius*cos(a), radius*sin(a), z + (.036*cos(7*a) if z else 0)-scallop))
        rings.append(ring)
    m.loft(HONEY, rings)
    for i in range(80):
        m.surface[i] = (TOAST, True)
        m.surface[5*80+i] = (TOAST, True)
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
    # La pasta si screpola dal bordo verso il centro durante la cottura.
    for j in (1,5,8,11,15):
        a = j*tau/16+.07*sin(8*j)
        m.tube(TOAST, [(r*cos(a+t),r*sin(a+t),h+.036*cos(7*(a+t)),w)
                       for r,h,t,w in ((2.18,1.32,.04,.031), (2.,1.43,.05,.058),
                                       (1.76,1.45,-.04,.036),(1.54,1.44,.02,.012))], 6)
    body = Model()
    body.loft(HONEY, [[(r*cos(t),r*sin(t),z) for t in (tau*i/16 for i in range(16))]
                      for r,z in ((2.5,0),(2.78,.76),(2.34,1.43),(1.72,1.62))])
    body.finish(f"UCX_{name}_00", 130).data.materials.clear()
    return m.finish(name, 3000)


if __name__ == "__main__":
    export_static(__file__, build)
