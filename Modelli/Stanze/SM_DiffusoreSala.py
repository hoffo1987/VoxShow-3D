"""Cassa surround in noce, staffa, condotto accordato e griglia a lamelle."""
from math import cos, sin, tau, pi
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static

gold, wood, gun, light = "MI_Ottone", "MI_Noce", "MI_Metallo", "MI_Opale"
baize, ink, enamel = "MI_Parete", "MI_Tela", "MI_Smalto"


def build(name):
    m = Model()

    def panel(mat,x,y,z,w,h,d,r=0):
        m.box(mat,(x,y,z),(w,h,d),r,min(d*.26,r*.42),3,(90,0,0))

    def bezel(z,profile):
        # Anelli raccordati lungo l'asse acustico. L'ultimo labbro si
        # richiude dietro al primo, lasciando passante la luce centrale.
        rings = []
        for w,h,r,y,_ in profile:
            row = []
            for i,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
                for j in range(6):
                    a = (i+j/5)*pi*.5
                    row.append((sx*(w-r)+r*cos(a),y,z+sz*(h-r)+r*sin(a)))
            rings.append(row)
        first = len(m.faces)
        m.loft(gun,rings,closed=True)
        for i,(*_,slot) in enumerate(profile):
            for j in range(24):
                m.surface[first+24*i+j] = slot,True

    # Piastra a muro e forcella. Il retro della cassa resta staccato
    # dal tessuto per ventilare, il braccio raggiunge il supporto rigido.
    panel(gun,0,48,3,33,41,12,3)
    panel(gold,0,42,3,24,30,3,2)
    for s in (-1,1):
        x = 35.6*s
        m.box(gun,(x,13,4),(14,30,2.1),3,.54,3,(0,90,0))
        m.rod(gun,(x,27,4),(s*13,27,4),4.3,20)
        m.rod(gold,(s*10,26,4),(s*10,43,4),3.7,20)
        m.collar(gold,(s*36.7,-1,4),(1,0,0),5.98,4.4,1.3,32)
    m.rod(gun,(-16,27,4),(16,27,4),5.5,20)
    m.tube(ink,[(0,17,-23,1),(0,23,-25,1),(0,33,-26,1),(0,42,-20,1),(0,46,-7,1)],10)
    panel(wood,0,0,0,68,95,34,8)
    panel(gold,0,-16,0,63,90,6,7)
    panel(ink,0,-18,0,60,87,6,6)
    for h,r in [(-7,20.7),(25,9)]:
        # Cono con bordo in gomma a mezza onda, ogiva, tela e flangia.
        m.collar(gold,(0,-21.6,h),(0,-1,0),r+.62,r-.57,1.6,48)
        m.collar(ink,(0,-21.9,h),(0,-1,0),r-.55,r*.87,1.44,48)
        m.tube(baize,[(0,-21.04,h,.17*r),(0,-21.7,h,.42*r),
                      (0,-23.9,h,.72*r),(0,-24.12,h,.8*r)],48)
        m.tube(gun,[(0,-22.01,h,.915*r),(0,-23.5,h,.897*r),(0,-24.41,h,.86*r),
                    (0,-24.68,h,.812*r),(0,-24.46,h,.776*r),(0,-23.74,h,.725*r)],48)
        m.tube(gun,[(0,-21.39,h,.33*r),(0,-23,h,.313*r),(0,-24.7,h,.238*r),
                    (0,-25.1,h,.14*r),(0,-25.26,h,.039*r)],40)
        for k in range(8):
            x,z=.95*r*cos(k*tau/8),h+.95*r*sin(k*tau/8)
            m.rod(gold,(x,-22,z),(x,-22.91,z),.44,10)
    # Telaio estraibile in due battute. Le estremità della rete entrano
    # nel primo gradino, sotto l'orlo ripiegato della guarnizione.
    bezel(5,[(28.3,36.8,7,-20.56,ink),(28.3,36.8,7,-22.17,gun),
             (27.83,36.33,6.53,-23.21,gun),(27.67,36.17,6.37,-25.15,gold),
             (27.52,36.02,6.22,-25.51,gold),(27.02,35.52,5.72,-25.83,ink),
             (26.92,35.42,5.62,-26.91,gun),(26.42,34.92,5.12,-27.58,gun),
             (25.01,33.51,3.71,-27.83,gun),(24.65,33.15,3.35,-27.61,ink),
             (24.47,32.97,3.17,-27.07,ink),(24.47,32.97,3.17,-25.22,ink),
             (25.48,33.98,4.18,-24.99,gun),(25.48,33.98,4.18,-20.56,ink)])
    for i in range(-19,20):
        x=i*1.35
        panel(gun,x,-26,5,.37,69-max(0,abs(i)-15)*1.25,1.2,.165)
    for i in range(-22,23):
        panel(gun,0,-26.7,5+i*1.48,52-max(0,abs(i)-18),.251,.41,.118)
    for s in (-1,1):
        m.rod(gun,(s*31,-1,4),(s*36,-1,4),7,24)
        m.rod(gold,(s*35,-1,4),(s*37,-1,4),4.3,12)
        m.rod(ink,(s*36,-1,4),(s*37.2,-1,4),2.3,6)
        # Cerniera con indice della staffa e tacche di regolazione.
        for i in range(-4,5):
            a = i*pi/15
            u,v = -sin(a),cos(a)
            for inner,outer,mat in [(5.87,6.81,gold),(6.1,6.55,ink)]:
                depth = s*(36.15 if mat==gold else 36.32)
                m.rod(mat,(depth,-1+u*inner,4+v*inner),(depth,-1+u*outer,4+v*outer),
                      .196 if mat==gold else .094,6)
        # Imbottitura del giogo e vite a brugola della cerniera posteriore.
        m.collar(ink,(s*34.23,-1,4),(1,0,0),7.52,6.8,.7,24)
        for d,r,slot,n in ((.42,2.1,gold,16),(.62,.95,ink,6)):
            m.rod(slot,(s*36.46,24,4),(s*(36.52+d),24,4),r,n)
    # Condotto accordato con gola svasata, fondo scuro e diaframmi di rinforzo.
    bezel(-35.92,[(17.9,3.99,3.55,-20.37,gun),(17.9,3.99,3.55,-25.91,gun),
                  (17.59,3.68,3.24,-27.61,gun),(17.16,3.25,2.81,-28.3,gold),
                  (16.56,2.99,2.55,-28.67,gold),(15.73,2.91,2.47,-28.7,gold),
                  (15.25,2.65,2.21,-28.5,ink),(14.6,2.21,1.77,-27.57,ink),
                  (13.97,1.75,1.31,-25.18,ink),(13.97,1.75,1.31,-20.37,ink)])
    for x in (-9,-3,3,9):
        panel(gun,x,-23.89,-35.92,.56,4.66,6.47,.24)
    # Battuta del frontale arretrata rispetto al bordo esterno del noce.
    bezel(0,[(33.46,46.94,7.53,-14.81,wood),(33.46,46.94,7.53,-16.76,wood),
             (33.09,46.57,7.16,-17.42,wood),(32.5,45.98,6.57,-17.59,ink),
             (32.22,45.7,6.29,-17.24,ink),(31.66,45.14,5.73,-17.27,gold),
             (31.46,44.94,5.53,-17.57,gold),(31.27,44.75,5.34,-16.34,wood)])
    for s in (-1,1):
        # Fermi a baionetta sul bordo della rete. Collare di gomma sotto
        # alla brugola per evitare che la piastrina vibri insieme alla cassa.
        for z in (-18,5,28):
            x = 26.65*s
            panel(ink,x,-26.46,z,3.98,5.6,2.77,1.71)
            panel(gun,x,-27.72,z,3.42,4.88,1.19,1.59)
            m.collar(gold,(x,-28.31,z),(0,1,0),1.25,.84,.27,20)
            m.tube(gun,[(x,-28.16,z,.85),(x,-28.48,z,.81),(x,-28.57,z,.67)],16)
            m.rod(ink,(x,-28.49,z),(x,-28.64,z),.41,6)
        for z in (-38,39):
            m.rod(gold,(26.51*s,-20,z),(26.51*s,-23,z),1,12)
            m.rod(ink,(26.51*s,-22.86,z),(26.51*s,-23.13,z),.52,6)
    m.collision((0,-3,0),(65,39,91))
    return m.finish(name,36900)


if __name__ == "__main__":
    export_static(__file__,build)
