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
    boundary = [(21.85,0),(21.85,11),(21.85,18),(21.85,22),(21.85,26),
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
        # Le due coste imbutite si allargano verso il bordo. I raccordi
        # rientrano nella lamiera prima della nervatura periferica.
        for sign in (-1,1):
            rings = []
            for r,k in ((8.1,.08),(8.64,.72),(9,1),(18.93,1),(19.8,.72),(20.49,.08)):
                section = []
                for du,dh in ((-1,0),(-.78,.74),(0,1),(.78,.74),(1,0),(.68,-.46),(-.68,-.46)):
                    angle = t + (sign*(.31+.019*(r-8))+du*(.19+.09*k))/r
                    section.append(point(r,angle,2.726+dh*.255*k))
                rings.append(section if side>0 else section[::-1])
            m.loft(alloy,rings)
        # Sede di bloccaggio sul mozzo e testa a esagono incassato.
        m.collar(alloy,point(5.36,a,2.85),(0,1,0),.55,.29,.19,12)
        m.rod(steel,point(5.36,a,2.66),point(5.36,a,2.98),.31,12)
        m.rod(black,point(5.36,a,2.95),point(5.36,a,3.0),.145,6)
    # Bordo arrotolato. Il risvolto interno lascia scorrere la pellicola
    # senza spigoli vivi e la gola esterna accoglie il filetto di riferimento.
    rim = [(22.61,2.08),(22.91,2.16),(23,2.36),(23,2.6),
           (22.81,2.88),(21.91,2.86),(21.68,2.74),
           (21.68,2.19),(21.91,2.08)]
    m.loft(alloy,[[point(r,-side*i*tau/96,y) for i in range(96)] for r,y in rim],closed=True)
    for metal,r1,r2,z,d in ((steel,22.64,22.14,2.89,.1),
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
