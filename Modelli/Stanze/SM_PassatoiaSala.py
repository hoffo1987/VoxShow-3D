"""Bordi tessili, giunti e griglie a filo delle due corsie trasversali del cinema.
Origine sul centro della ribalta. Il cammino resta sulle solette di VoxAuditorium.
"""
from pathlib import Path
import sys
from math import cos, sin
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static

rug, piping, shadow = "MI_Petrolio","MI_Ocra","MI_Tela"
metal, rim, walnut = "MI_Metallo","MI_Alluminio","MI_Noce"


def build(name):
    m = Model()
    # Tre intarsi seguono la curvatura della ribalta. Tessuto sul giunto
    # interno, bordino metallico fra le due cimose. Le estremità sono libere
    # davanti ai portali d'uscita.
    def arc(material,gap,width,height):
        rings = []
        for i in range(145):
            t = -1.383+2.766*i/144
            s,c = sin(t),cos(t)
            q = ((s*265)**2+(c*915)**2)**.5
            rings.append([((265+915*d/q)*c,(915+265*d/q)*s,z) for d,z in
                          [(gap,-.51),(gap,.09),(gap+.28,height),(gap+width-.28,height),
                           (gap+width,.09),(gap+width,-.51)]])
        m.loft(material,rings)
    arc(shadow,17,15,.115)
    arc(piping,18.3,12.4,.175)
    arc(rim,23.91,1.24,.224)
    arc(rug,33,26,.169)

    # Giunti di raccordo fra i teli in corrispondenza dell'ultima alzata.
    for x,z,w in ((447,0,206.2),(2802,476,189.5)):
        for j in range(12):
            y=(j-5.5)*163.4
            m.box(rug,(x,y,z-.43),(w,163.33,1.14),.65,.13)
            for s in (-1,1):
                edge = x+s*(w/2-9)
                m.box(piping,(edge,y,z+.089),(8.2,163.31,.27),.25,.069)
                m.box(walnut,(edge+4.83*s,y,z+.08),(1.17,163.28,.29),.23,.068)
                m.box(rim,(edge+4.86*s,y,z+.202),(.41,163.24,.089),.14,.026)
        # Interrompi la bordura di tessuto verso le tre rampe con inserti
        # continui. Le luci rimangono esclusivamente nei segnapasso.
        d = 1 if x<500 else -1
        for y,w0 in ((0,173),(-920,116),(920,116)):
            at = x+d*(w*.5-11.7)
            m.box(rug,(at,y,z+.18),(22,w0,.27),1.75,.11)
            for k in (-1,0,1):
                m.box(shadow,(at+k*4,y,z+.306),(.91,w0-5.1,.11),.34,.04)
        for side in (-1,1):
            for y in (232,503,737):
                # Cassetta di ripresa a bordo smussato, con rete interna
                # e lamelle inclinate a passo costante.
                a,b = x+d*(w/2-34),y*side
                m.box(shadow,(a,b,z+.114),(23.1,84.6,.41),3,.14)
                m.box(metal,(a,b,z+.27),(22.3,83.8,.34),2.72,.13)
                m.box(shadow,(a,b,z+.374),(18.3,78.1,.21),1.37,.063)
                for k in range(-13,14):
                    m.box(metal,(a,b+2.76*k,z+.47),(17,1.28,.31),.44,0,1,(9,0,0))
                for k in (-1,1):
                    for h in (-1,1):
                        m.rod(rim,(a+9*k,b+39*h,z+.29),(a+9*k,b+39*h,z+.52),.76,10)
                        m.rod(shadow,(a+9*k,b+39*h,z+.49),(a+9*k,b+39*h,z+.554),.33,6)
    m.collision((435,0,-.31),(225,1860,.48))
    return m.finish(name,66000)


if __name__ == "__main__":
    export_static(__file__,build)
