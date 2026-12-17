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
    for i in range(-19,20):
        x=i*1.35
        panel(gun,x,-26,5,.37,70-max(0,abs(i)-16)*2,1.2,.165)
    for i in range(-22,23):
        panel(gun,0,-26.7,5+i*1.48,52-max(0,abs(i)-18),.251,.41,.118)
    for s in (-1,1):
        panel(gold,s*27.5,-24,5,.84,64,3,.32)
        m.rod(gun,(s*31,-1,4),(s*36,-1,4),7,24)
        m.rod(gold,(s*35,-1,4),(s*37,-1,4),4.3,12)
        m.rod(ink,(s*36,-1,4),(s*37.2,-1,4),2.3,6)
    for x in (-17,17):
        panel(gun,x,-23,-35,1.45,6,9,.6)
    panel(gold,0,-26,-35,31,5,3,2)
    panel(ink,0,-28,-35,29,3.7,1.4,1.6)
    for s in (-1,1):
        for z in (-38,38):
            m.rod(gold,(25*s,-20,z),(25*s,-23,z),1,8)
    m.collision((0,-3,0),(65,39,91))
    return m.finish(name,36900)


if __name__ == "__main__":
    export_static(__file__,build)
