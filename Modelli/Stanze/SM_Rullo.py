"""Bobina smontabile da 46 cm. Il bordo inferiore poggia a terra, l'asse è a 23 cm."""
from math import cos, sin, tau, radians
from pathlib import Path
import sys
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static

alloy, steel, brass, black = "MI_Alluminio", "MI_Metallo", "MI_Ottone", "MI_Tela"


def flange(m, side):
    # Sei finestre raccordate, con nervatura ribattuta lungo il taglio.
    # Per settore si costruiscono le due superfici ed il risvolto passante.
    def point(r,a,y):
        return Vector((r*cos(a),side*y,23+r*sin(a)))

    arc = [(20.9,0),(20.9,12),(20.9,19),(20.74,21.3),(20.32,23.1),
           (19.69,24.38),(18.81,24.86),(17.92,24.79),(12,22.17),
           (8.3,18.14),(7.92,16.33),(7.56,13.18),(7.31,8.16),(7.19,3.8),(7.18,0)]
    boundary = [(21.85,0),(21.85,6),(21.85,12),(21.85,18),(21.85,24),
                (21.85,30),(19,30),(16,30),(12,30),(9,30),(6.1,30),
                (6.1,22.5),(6.1,15),(6.1,7.5),(6.1,0)]
    # I bordi comuni tra settori adiacenti hanno lo stesso indice.
    seam={}
    for k in range(6):
        a = tau*k/6
        for sign in (-1,1):
            def ring(coords,h):
                indices=[]
                for r,t in coords:
                    vertex=point(r,a+sign*radians(t),h)
                    key=tuple(round(p,4) for p in vertex)
                    if key not in seam:
                        seam[key]=len(m.vertices)
                        m.vertices.append(vertex)
                    indices.append(seam[key])
                return indices

            def link(outer,inner,slot,smooth):
                for i in range(len(outer)-1):
                    face=(outer[i],outer[i+1],inner[i+1],inner[i])
                    m.face(face[::-1] if side*sign>0 else face,slot,smooth)

            bevel = [(r+.22*(r-14)/7,t*1.027) for r,t in arc]
            lip = [(r+.48*(r-14)/7,t*1.05) for r,t in arc]
            rim=top=ring(boundary,2.77)
            for coords,h,slot,smooth in ((lip,2.77,alloy,False),(bevel,2.91,alloy,True),
                                         (arc,2.78,alloy,True),(arc,2.17,steel,True),
                                         (bevel,2.13,alloy,True),(boundary,2.13,alloy,False)):
                current=ring(coords,h)
                link(top,current,slot,smooth)
                top=current
            link(top[:6],rim[:6],alloy,True)
            link(top[10:],rim[10:],alloy,True)
        # Identificatore di orientamento, tre teste fresate e nervature dei raggi.
        t=a+tau/12
        if not k:
            m.rod(brass,point(10,t,2.75),point(18,t,2.75),.18,10)
        for offset in (-.023,.023):
            m.rod(alloy,point(8.7,t+offset,2.69),point(19.8,t+offset,2.69),.184,10)
        m.rod(steel,point(5.36,a,2.66),point(5.36,a,2.98),.31,12)
        m.rod(black,point(5.36,a,2.95),point(5.36,a,3.0),.145,6)
    for metal,r1,r2,z,d in ((alloy,23,21.68,2.49,.78),(steel,22.64,22.14,2.89,.1),
                              (brass,22.47,22.28,2.96,.08),(alloy,6.17,3.47,2.42,.83),
                              (steel,4.52,2.1,2.88,.21)):
        m.collar(metal,(0,z*side,23),(0,1,0),r1,r2,d,96 if r1>20 else 48)


def build(name):
    m=Model()
    for side in (-1,1):
        flange(m,side)
    m.collar(steel,(0,0,23),(0,1,0),6.02,3.4,4.28,48)
    m.collar(brass,(0,0,23),(0,1,0),3.51,1.7,6,48)
    m.collision((0,0,23),(41,6,41))
    return m.finish(name,24500)


if __name__ == "__main__":
    export_static(__file__,build)
