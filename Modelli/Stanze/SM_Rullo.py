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

    def turned(profile,n):
        # Profilo unico di tornitura, gola e risalti fanno parte della stessa
        # lamiera. I piani di battuta non ereditano le normali del risvolto.
        start=len(m.faces)
        m.loft(alloy,[[point(r,-side*j*tau/n,y) for j in range(n)]
                      for r,y,_ in profile],closed=True)
        for i,(_,y,slot) in enumerate(profile):
            smooth=y!=profile[(i+1)%len(profile)][1]
            for j in range(n):
                m.surface[start+i*n+j]=slot,smooth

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
            for r,rise in ((8.1,.08),(8.64,.72),(9,1),(18.93,1),(19.8,.72),(20.49,.08)):
                section = []
                for du,dh in ((-1,0),(-.78,.74),(0,1),(.78,.74),(1,0),(.68,-.46),(-.68,-.46)):
                    angle = t + (sign*(.31+.019*(r-8))+du*(.19+.09*rise))/r
                    section.append(point(r,angle,2.726+dh*.255*rise))
                rings.append(section if side>0 else section[::-1])
            m.loft(alloy,rings)
        # Sede di bloccaggio sul mozzo e testa a esagono incassato.
        # Bussola con invito conico e fondo a brugola cavo. Il tratto
        # interno ha sei facce piane ed è chiuso sotto il filo della testa.
        start=len(m.faces)
        socket=[(.59,2.77,alloy),(.59,2.86,alloy),(.52,2.94,alloy),
                (.42,2.94,steel),(.37,2.91,steel),(.32,2.98,steel),
                (.21,2.98,black),(.158,2.92,black),(.158,2.84,black)]
        rings=[]
        for i,(r,h,_) in enumerate(socket):
            c=point(5.36,a,h)
            ring=[c+point(r,a-side*j*tau/12,0)-Vector((0,0,23)) for j in range(12)]
            if i>=7:
                for j in range(1,12,2):
                    ring[j]=.5*(ring[j-1]+ring[(j+1)%12])
            rings.append(ring)
        m.loft(alloy,rings)
        for i,(_,_,slot) in enumerate(socket[:-1]):
            for j in range(12):
                m.surface[start+12*i+j]=slot,i in (0,1,3,4)
        cap=m.faces.pop()
        m.surface.pop()
        center=len(m.vertices)
        m.vertices.append(point(5.36,a,2.84))
        for p,q in zip(cap,cap[1:]+cap[:1]):
            m.face((center,p,q),black)

        # Scala metrica lungo le razze. Marcature a intervalli
        # crescenti per leggere lo sviluppo residuo attraverso le finestre.
        for j,r in enumerate((8.21,10.36,13.07,16.33,20.18)):
            length=.29+.015*j
            if k and j in (1,2,3):
                # Zona piana tra le due nervature stampate.
                m.rod(steel,point(r-.39,t,2.778),point(r+.39,t,2.778),.112,8)
            for sign in (-1,1):
                u=sign*(.79+.019*(r-8))
                m.rod(steel,point(r,t+u/r,2.768),
                      point(r,t+(u+sign*length)/r,2.768),.096,7)

    # Cerchiatura ribattuta, sottosquadro e doppio filetto protetto fra
    # i bordi. La corona è campionata ogni 2,5° anche sui tratti interni.
    turned([(22.51,2.08,alloy),(22.82,2.13,alloy),(22.97,2.27,alloy),
            (23,2.39,alloy),(23,2.65,alloy),(22.93,2.81,alloy),
            (22.81,2.94,alloy),(22.68,2.98,alloy),(22.57,2.98,steel),
            (22.51,2.88,steel),(22.41,2.88,brass),(22.34,2.95,brass),
            (22.21,2.95,steel),(22.14,2.88,steel),(22.01,2.88,alloy),
            (21.9,2.94,alloy),(21.72,2.83,alloy),(21.68,2.72,alloy),
            (21.68,2.18,alloy),(21.91,2.08,alloy)],144)
    # Mozzo svasato, sedi concentriche e anello d'appoggio della leva.
    turned([(6.17,2.12,alloy),(6.22,2.61,alloy),(6.21,2.81,alloy),
            (6.14,2.92,alloy),(6.02,2.93,alloy),(5.97,2.86,alloy),
            (5.91,2.83,alloy),(4.79,2.83,alloy),(4.67,2.92,alloy),
            (4.62,2.99,steel),(4.39,2.99,steel),(4.28,2.87,steel),
            (3.97,2.87,brass),(3.88,2.96,brass),(3.72,2.96,steel),
            (3.69,2.86,steel),(3.44,2.86,steel),(3.44,2.03,alloy)],72)


def build(name):
    m=Model()
    for side in (-1,1):
        flange(m,side)
    m.collar(steel,(0,0,23),(0,1,0),6.02,3.4,4.28,48)
    m.collar(brass,(0,0,23),(0,1,0),3.51,1.7,6,48)
    m.collision((0,0,23),(41,6,41))
    return m.finish(name,31000)


if __name__ == "__main__":
    export_static(__file__,build)
