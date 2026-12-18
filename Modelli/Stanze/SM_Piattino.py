"""Piattino smaltato con tesa decorata, piede tornito e punzone sul fondo."""

import sys
from math import cos, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static
from ceramica import AMBER, CREAM, GOLD, TEAL, glaze, glazes, seal, sunset


def build(name):
    glazes()
    m = Model()
    # La fascia centrale resta piana fino a 6,12 cm. Sotto il piatto il rilievo
    # delle coste svanisce appena prima del bordo dorato.
    profile = [
        (4.11,.36,CREAM), (4.26,.352,CREAM), (4.369,.313,CREAM), (4.44,.242,CREAM),
        (4.519,.063,CREAM), (4.578,.013,CREAM), (4.634,0,CREAM), (4.906,0,CREAM),
        (4.951,.018,CREAM), (5.008,.074,TEAL), (5.048,.154,GOLD), (5.075,.217,TEAL),
        (5.106,.327,CREAM), (5.16,.479,CREAM), (5.24,.576,CREAM), (5.37,.64,CREAM),
        (5.58,.694,CREAM,.012), (5.95,.772,CREAM,.052), (6.34,.836,CREAM,.073),
        (6.87,.932,CREAM,.083), (7.21,1.012,CREAM,.069), (7.5,1.095,CREAM,.046),
        (7.658,1.159,CREAM,.011), (7.74,1.19,TEAL), (7.876,1.271,TEAL),
        (7.942,1.335,GOLD), (7.966,1.382,TEAL), (7.993,1.461,TEAL),
        (8,1.539,GOLD), (7.99,1.613,GOLD), (7.95,1.681,GOLD), (7.898,1.735,GOLD),
        (7.83,1.771,CREAM), (7.761,1.789,CREAM), (7.708,1.795,TEAL),
        (7.581,1.794,CREAM), (7.516,1.789,GOLD), (7.455,1.786,TEAL),
        (7.306,1.779,CREAM), (7.222,1.775,TEAL), (6.71,1.75,CREAM),
        (6.626,1.746,TEAL), (6.45,1.736,GOLD), (6.377,1.732,CREAM),
        (6.28,1.723,TEAL), (6.22,1.713,CREAM), (6.12,1.7,CREAM)]
    rings = []
    n = 192
    for r,z,color,*flute in profile:
        ring = []
        for j in range(n):
            a = tau*j/n
            radius, height = r, z
            if flute:
                height += flute[0]*(.5+.5*cos(24*a))**1.65
            if z > 1.74 and 6.62 < r < 7.31:
                wave = .111*sin(12*a)
                radius += wave
                height += wave*.049
            ring.append((radius*cos(a),radius*sin(a),height))
        rings.append(ring)
    glaze(m, rings, [p[2] for p in profile])
    # Ventiquattro pennellate sotto smalto sulla corona esterna, lontane dai biscotti.
    for i in range(24):
        a = tau*i/24
        petal = [(r*cos(a+b),r*sin(a+b),1.76+.049*(r-6.92))
                 for r,b in ((6.78,0),(6.96,-.037),(7.15,0),(6.96,.037))]
        m.loft(GOLD if i%2 else AMBER, [[(x,y,z+h) for x,y,z in petal]
                                        for h in (-.026,.018)], False)
    sunset(m, 0, 1.7, 1.92)
    seal(m, 0, .36, 1.36)
    body = Model()
    body.loft(CREAM, [[(r*cos(t),r*sin(t),z) for t in (tau*i/24 for i in range(24))]
                      for r,z in ((4.9,0),(7.94,1.24),(7.94,1.7))])
    body.finish(f"UCX_{name}_00", 150).data.materials.clear()
    return m.finish(name, 24500)


if __name__ == "__main__":
    export_static(__file__, build)
