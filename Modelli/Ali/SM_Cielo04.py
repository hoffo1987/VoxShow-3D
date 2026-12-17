"""04 · Caffetteria. Piani convessi e gole a spirale ricavate nella radica."""

import sys
from math import pi, sin, cos
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from volta import (NUT, OAK, GOLD, DARK, OPAL, LIGHT, FELT, CLAY, across,
                   span, sweep, contour, shell, ceiling, export_static, finish)


def build(name):
    m = ceiling()
    # Tre grandi lobi raccordati, con i centri spostati rispetto alle luci.
    # Il rilievo si abbassa al centro e lascia filtrare luce lungo il taglio.
    left = contour(-225,-14,202,119,4,lambda t:1+.076*cos(3*t)+.06*sin(t+.3))
    shell(m,NUT,left,[(.18,13.7),(.58,17.1),(.89,15.2),(.984,11.8),(1,9.3),(.993,2.4)],128)
    right = contour(258,14,164,141,-12,lambda t:1+.067*sin(3*t-.13))
    shell(m,CLAY,right,[(.27,16.3),(.64,14.2),(.94,11.8),(1,7.6),(.98,2.53)],136)
    middle = contour(18,-12,105,159,-14,lambda t:1+.071*cos(2*t+.25))
    shell(m,FELT,middle,[(.48,20.18),(.856,17.64),(.946,15.1),(1,11.16),(.987,2.64)],104)
    # La battuta interna e le coste sottosquadro si avvolgono sul fianco.
    for i in range(13):
        def curl(t):
            a = -.37+(3.4+.12*i)*t
            s = .26+.049*i+.084*t
            x,y = middle(a,s)
            u,v = middle(a,s+.034)
            return x,y,u,v,22.58+3.86*cos(4*a+i*.21),22.78+3.86*cos(4*a+i*.21)
        sweep(m,OAK if i in (0,1,7,10) else NUT,curl,101,.86,back=9.76)

    heart = contour(-164,-12,114,71,22,lambda t:1+.141*cos(3*t-1.6)+.057*sin(2*t))
    shell(m,LIGHT,heart,[(.8,19.73),(1,19.73),(1,12),(.78,12)],120,True)
    shell(m,DARK,heart,[(.51,26.34),(.89,26.34),(.924,25.9),(.945,24.73),
                         (.945,19.31),(.918,18.42),(.51,13.63)],120,True)
    shell(m,OPAL,heart,[(.12,35.65),(.49,33.41),(.68,30.74),(.79,27.28),(.8,23.57),
                         (.76,12.42)],120)
    # Il secondo risvolto taglia il vetro in due come la nervatura di una foglia.
    def crease(t):
        y = -80+140*t
        u = 198+98*t
        return across(u,y-1.4,y+1.4,27.7+6.01*sin(pi*t))
    bowl = contour(247,-10,105,84,-10,lambda t:1+.089*cos(4*t+.21))
    shell(m,NUT,bowl,[(.49,26.37),(.68,27.86),(.86,26.34),(.98,23.78),(1,19.55),
                      (.93,8.9)],128)
    shell(m,OPAL,bowl,[(.26,32.62),(.53,31.61),(.665,29.88),(.723,27.21),
                       (.724,25.22)],128)
    sweep(m,DARK,crease,38,.44,back=23)
    for k in range(5):
        def rim(t):
            a = 1.87+k*.018+4.41*t
            u = .805+.039*k
            x,y = bowl(a,u)
            p,q = bowl(a,u+.026)
            return x,y,p,q,27.95-.68*k,27.94-.69*k
        sweep(m,OAK if k!=3 else GOLD,rim,127,.62,back=20)

    # La luce sul bancone gira intorno al bordo interno del primo lobo.
    def lip(t):
        y = 93+21*sin(t*pi)
        h = 2+14*sin(t*pi)
        return across(-303+236*t,y-h,y+h,28.5,20.12)
    sweep(m,NUT,lip,74,1.15)
    sweep(m,OPAL,lambda t:span(lip(.025+.95*t),.21,.88,28.5,22.81),71,1.49,1.68)
    return finish(m,name)


if __name__ == "__main__":
    export_static(__file__,build)
