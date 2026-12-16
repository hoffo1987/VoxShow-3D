"""Ceramica coordinata alla tazza, con due filetti e un piede ad anello."""

import sys
from math import cos, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


IVORY = "MI_Avorio"
TEAL = "MI_Petrolio"
HONEY = "MI_Ocra"


def spin(model, profile, n):
    model.loft(IVORY, [[(r*cos(t),r*sin(t),z) for t in (tau*i/n for i in range(n))]
                       for r,z in profile])


def build(name):
    m = Model()
    # Il bordo si alza appena. Così anche due frollini liberi poggiano sul piano
    # a quota 1,70 senza una corona di piccole collisioni sul bordo.
    spin(m, [(4.25,.36), (4.39,.31), (4.51,.06), (4.62,0), (4.93,0), (5.04,.18),
             (5.17,.54), (5.61,.71), (6.64,.86), (7.55,1.08), (7.9,1.25), (8,1.46),
             (7.94,1.65), (7.76,1.76), (7.37,1.78), (6.21,1.7)], 80)
    for slot, r, w, z in ((TEAL,7.63,.32,1.778), (TEAL,6.56,.10,1.722), (HONEY,7.1,.19,1.76),
                          (TEAL,7.99,.16,1.50), (TEAL,2.1,.17,.34)):
        m.collar(slot, (0,0,z), (0,0,1), r, r-w, .061, 80)
    for j in range(32):
        a = tau*j/32
        m.rod(TEAL, (6.83*cos(a),6.83*sin(a),1.69), (6.83*cos(a),6.83*sin(a),1.77), .087, 10)
    for k in (-1,0,1):
        m.box(TEAL, (k*.46,0,.341), (.23,2.35-abs(k),.093), .1)
    # Lo stesso tramonto sul mare della copertina, dipinto sul fondo.
    m.rod(HONEY, (0,1.77,1.665), (0,1.77,1.729), 1.43, 40)
    for y,width in ((0,3.76),(-.58,2.96),(-1.16,2.09),(-1.74,1.10)):
        strips = []
        for i in range(-9,10):
            t = i/9
            h = .051+.055*(1-t**4)
            strips.append([(width*t, y+.13*sin(5*t+y)+d, 1.70+dz)
                           for d,dz in ((-h,-.025),(h,-.025),(h,.026),(-h,.026))])
        m.loft(TEAL, strips, False)
    # Petali a pennellata larga. Restano visibili anche con entrambi i biscotti.
    for i in range(16):
        a = tau*i/16
        points = [(r*cos(a+t), r*sin(a+t)) for r,t in
                  ((4.85,0),(5.89,-.067),(6.24,0),(5.89,.067))]
        m.loft(HONEY if i%2 else TEAL,
               [[(x,y,h) for x,y in points] for h in (1.675,1.733)], False)
    body = Model()
    spin(body, [(4.9,0), (7.94,1.24), (7.94,1.7)], 24)
    body.finish(f"UCX_{name}_00", 150).data.materials.clear()
    return m.finish(name, 8000)


if __name__ == "__main__":
    export_static(__file__, build)
