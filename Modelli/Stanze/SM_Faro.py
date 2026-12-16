"""Faretto su forcella orientata, riflettore incassato e alette di raffreddamento."""

import sys
from pathlib import Path
import math

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static



def build(name):
    m = Model()
    dark, brass, steel = "MI_Metallo","MI_Ottone","MI_Alluminio"
    m.box(dark,(0,0,-2),(7,12,4),1.5,.6)
    m.rod(brass,(0,0,-7.2),(0,0,-3),1.66,28)
    m.box(dark,(0,0,-7.5),(16.7,3.6,1.4),1.24,.42,4)
    for s in (-1,1):
        m.box(dark,(s*7.7,0,-11.8),(1.32,3.62,9.95),.57,.41,4)
        m.rod(brass,(s*6,0,-15.19),(s*8.9,0,-15.19),1.64,28)
        m.rod(dark,(s*8.83,0,-15.19),(s*9.39,0,-15.19),1.25,8)
    start = len(m.vertices)
    m.tube(dark,[(0,0,z,r) for z,r in [(-24,6.1),(-23.5,6.5),(-11,6.5),(-10,6),(-9,4)]],48)
    for j in range(5):
        m.collar(steel,(0,0,-10.93-j*.56),(0,0,1),6.66,6.31,.17,36)
    for j in range(30):
        a = j*math.tau/30
        m.box("MI_Tela",(6.46*math.cos(a),6.46*math.sin(a),-20.15),(.26,.64,3.95),
              .1,.07,1, (0,0,j*12))
    m.collar(dark,(0,0,-25),(0,0,1),6.45,5.2,3,48)
    m.collar(brass,(0,0,-26.4),(0,0,1),6.49,5.2,.5,48)
    m.collar(steel,(0,0,-25.94),(0,0,1),5.24,4.6,.47,48)
    m.tube("MI_Opale",[(0,0,z,r) for z,r in [(-26.5,1.2),(-26.3,3.6),(-25.8,4.85),(-24,5.3)]],48)
    # Inclina solo la testa attorno ai due perni laterali.
    a = math.radians(21.)
    for v in m.vertices[start:]:
        y,z = v.y,v.z+15.19
        v.y,v.z = y*math.cos(a)-z*math.sin(a),y*math.sin(a)+z*math.cos(a)-15.19
    return m.finish(name, 9600)


if __name__ == "__main__":
    export_static(__file__, build)
