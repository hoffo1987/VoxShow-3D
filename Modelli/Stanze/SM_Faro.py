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
    # Paraluce a imbuto. La superficie inclinata espone il riflettore
    # quando si guarda il faretto dal basso, anche da fuori asse.
    m.collar(dark,(0,0,-25),(0,0,1),6.45,5.2,3,48)
    m.collar(brass,(0,0,-26.4),(0,0,1),6.49,5.2,.5,48)
    m.loft(steel, [[(r*math.cos(a),r*math.sin(a),z) for a in (i*math.tau/48 for i in range(48))]
                   for z,r in ((-26.53,5.16), (-26.44,5.28), (-24.29,5.27),
                               (-24.25,3.46), (-24.69,3.49), (-25.45,3.98),
                               (-26.19,4.82))], closed=True)
    m.tube("MI_Opale",[(0,0,z,r) for z,r in [(-25.94,.97),(-25.66,2.4),(-25.21,3.51),(-24,3.73)]],48)
    # Lamelle concentriche antiriflesso davanti alla lente e tre staffette
    # saldate sul bordo interno del paraluce.
    for radius in (2.43,3.8):
        m.collar(dark,(0,0,-26.44),(0,0,1),radius,radius-.115,.48,32)
    for i in range(3):
        phi = i*math.tau/3
        m.rod(dark,(2.3*math.cos(phi),2.3*math.sin(phi),-26.49),
              (5.36*math.cos(phi),5.36*math.sin(phi),-26.49),.092,6)
    # Inclina solo la testa attorno ai due perni laterali.
    a = math.radians(21.)
    for v in m.vertices[start:]:
        y,z = v.y,v.z+15.19
        v.y,v.z = y*math.cos(a)-z*math.sin(a),y*math.sin(a)+z*math.cos(a)-15.19
    # Il cavo ha abbastanza gioco per l'inclinazione. I due pressacavi
    # si attestano sul portalampada e sotto la presa del binario.
    m.tube(dark, [(0, y, z, .29) for y, z in (
        (-4.65, -3.76), (-4.65, -5.76), (-4.91, -6.27), (-5.58, -6.62),
        (-6.73, -6.71), (-7.29, -7.09), (-7.43, -7.65), (-7.31, -8.29),
        (-6.82, -8.71), (-6.12, -8.82), (-5.37, -8.77), (-5.12, -9.04),
        (-4.66, -10.59))], 10)
    m.rod(brass, (0, -4.65, -3.81), (0, -4.65, -4.76), .68, 6)
    m.rod(dark, (0, -4.65, -4.69), (0, -4.65, -5.54), .53, 14)
    m.rod(brass, (0, -4.62, -10.55), (0, -4.94, -9.6), .64, 6)
    return m.finish(name, 9600)


if __name__ == "__main__":
    export_static(__file__, build)
