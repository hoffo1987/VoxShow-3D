"""Poltrona della platea. Sette coste, legno curvato e medaglione sullo schienale."""

import sys
from math import exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


gold, wood, black, lamp = "MI_Ottone", "MI_Noce", "MI_Metallo", "MI_Opale"
velvet, piping = "MI_Petrolio", "MI_Ocra"



def build(name):
    m = Model()
    m.box(black, (0, 3, 1.8), (52, 48, 3.6), 6, 1, 2)
    for x in (-19, 19):
        m.tube(black, [(x, 6, 3, 11), (x, 9, 8, 7), (x, 7, 25, 5), (x, 2, 34, 8)])
        m.rod(gold, (x, 6, 6), (x, 6, 8), 8)
    m.box(wood, (0, -6, 34), (51, 54, 7), 8, 3, 2)
    start = len(m.vertices)
    m.box(velvet, (0, -8, 42), (53, 56, 14), 9, 6.7, 4)
    for v in m.vertices[start:]:
        v.z += -.062*(v.y+8) + .0021*v.x**2
    m.tube(piping, [(x, -36.1+.024*max(abs(x)-18, 0)**2, 44+.0021*x*x, .23)
                    for x in range(-23, 24, 2)], 6)

    # La scocca a campana e le costolature interne condividono la curvatura.
    def back(x, z):
        return 21+.173*(z-60)-.0068*x*x
    for slot, y, thick, width, top in [(wood, 1, 5, 56, 108), (gold, -1.6, 1, 56, 108.4),
                                       (velvet, -6.1, 11, 57, 110)]:
        start = len(m.vertices)
        m.box(slot, (0, y, (top+32)/2), (width, top-32, thick), 12, thick*.42, 4, (90, 0, 0))
        for v in m.vertices[start:]:
            v.z -= .006*v.x**2
            v.y += back(v.x, v.z)
    for i in range(-3,4):
        x = i*7.52
        start = len(m.vertices)
        m.box(velvet, (x, -11, 76-i*i*.28), (7.72, 65-i*i*.57, 8.5), 3.8, 3.52, 3, (90, 0, 0))
        for v in m.vertices[start:]:
            v.x *= 1+.0017*(v.z-75)
            v.y += back(v.x, v.z) - 3.3*exp(-((v.z-60)/9)**2)
    # Filetti della spalliera, seguono la curvatura anche agli angoli.
    for sign in (-1, 1):
        m.tube(piping, [(x, back(x,z)-10.6, z, .32) for u, z in
                        [(26,46),(26,88),(25,98),(23,102),(19,105),(12,107),(0,108)]
                        for x in [sign*u]], 7)
        m.tube(gold, [(x, back(x,z)+3.55, z, .38) for u, z in
                      [(22,56),(22,83),(21,92),(18,97),(14,99),(9,100),(0,101)]
                      for x in [sign*u]], 6)
        for i in range(3):
            a, b = sign*(2+3*i), sign*(5+6*i)
            m.tube(gold, [(a,back(a,77)+3.5,77,.26), (b,back(b,92-3*i)+3.5,92-3*i,.47)], 6)
        x = 30.9*sign
        m.box(wood, (x, 1, 38), (46, 45, 8.4), 10, 2, 3, (90,0,90))
        m.box(black, (x, -1, 60), (10.4, 56, 5.2), 5, 2, 3)
        m.box(gold, (x, -1, 62.3), (10.6, 56, 1), 5, .42, 3)
        m.box(velvet, (x, 5, 65), (10.9, 41, 5.8), 5, 2.8, 4)
        m.collar(gold, (x,-22.3,63.4), (0,0,1), 5.13, 4.12, 1.45)
        m.rod(black, (x,-22.3,62.9), (x,-22.3,63.15), 4.4, 20)
        m.rod(gold, (x,3,38), (sign*35.6,3,38), 8, 18)
        m.rod(black, (sign*35.6,3,38), (sign*36,3,38), 6, 18)
        m.rod(gold, (sign*36,3,38), (sign*36.2,3,38), 1.5, 12)
        for d in (-1,1):
            m.rod(gold, (sign*35.14,3+d*8,38),(sign*35.14,3+d*18,38),.53,6)
        m.collision((x,0,54), (10,54,22))
    # Cartiglio in ottone con smalto scuro per il numero, applicato in Unreal.
    m.box(gold, (0, 27.1, 73), (16, 8.5, 1.8), 4, .55, 4, (80,0,0))
    m.box(black, (0, 28.1, 73), (14.5, 7.1, .6), 3.5, .22, 4, (80,0,0))
    m.collision((0,-6,24), (69,59,48))
    m.collision((0,20,78), (55,25,61))
    return m.finish(name, 10000)


if __name__ == "__main__":
    export_static(__file__, build)
