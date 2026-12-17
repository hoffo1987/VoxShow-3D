"""Portale del foyer. Origine a pavimento, asse locale Y di attraversamento."""
import sys
from math import cos, sin, pi, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    # I due montanti e la curva hanno un'unica fibra senza stacco in chiave.
    path = [(-211., 0, -pi/2)]
    for sign in (-1, 1):
        for i in range(25):
            a = (i/24-(sign<0))*pi/2
            path.append((211.*sign,215.,a))
    path.append((211., 0, pi/2))
    def trim(mat, r, depth, width, thickness, bevel):
        profile = [(r+u, depth+v) for u, v in
                   ((bevel,0),(width-bevel,0),(width,bevel),(width,thickness-bevel),
                    (width-bevel,thickness),(bevel,thickness),(0,thickness-bevel),(0,bevel))]
        rings = [[(x+u*sin(a), v, z+u*cos(a)) for u,v in profile] for x,z,a in path]
        # Le sezioni procedono lungo la tangente da sinistra a destra.
        m.loft(mat, [list(reversed(ring)) for ring in rings], False)

    trim("MI_Noce",38,-10.7,11,21.4,.72)
    # Il tamponamento dietro al coprifilo segue la curva interna e torna
    # squadrato contro la muratura. Il vano libero è largo 498 cm.
    m.box("MI_Noce",(0,0,265),(424,20.32,6))
    for s in (-1,1):
        infill = []
        for i in range(25):
            a = (i/24-(s<0))*pi/2
            outer = 52/max(abs(sin(a)),cos(a))
            infill.append([(211*s+r*sin(a),d,215+r*cos(a))
                           for r,d in ((47,-10.18),(47,10.18),(outer,10.18),(outer,-10.18))])
        m.loft("MI_Noce",infill,False)
        def band(mat, r, width, depth, thick, bevel):
            trim(mat,r,depth if s==1 else -depth-thick,width,thick,bevel)
        band("MI_Legno",38,20,10.6,3,.61)
        band("MI_Ottone",38.7,1.9,13.55,.89,.24)
        band("MI_Ottone",54,1.,13.54,.48,.12)
        band("MI_Metallo",43,6.8,13.56,.62,.18)
        band("MI_Opale",45.1,2.6,14.14,.42,.18)
        for z,h in ((8.5,17),(19.2,1.4)):
            m.box("MI_Ottone",(s*259,0,z),(21.,30.,h),1.2,.26,4)
    return m.finish(name,11000)


if __name__ == "__main__":
    export_static(__file__, build)
