"""03 · Guardaroba. Pieghe sartoriali di feltro e nervature in rovere curvato."""

import sys
from math import pi, tau, sin, cos
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from volta import (NUT, OAK, DARK, OPAL, FELT, CLAY, INK, across, along,
                   span, sweep, ceiling, export_static, finish)


def build(name):
    m = ceiling()
    # Tenda diagonale. Le pieghe hanno un bordo in ombra e uno a vista,
    # più profondo, con una sottile cucitura di noce fra due colori.
    for k in range(27):
        offset = -388+k*29.12
        h = 8.67+5.33*cos(.57*k)+4.27*sin(k*.35)
        mat = CLAY if k in (3,4,5,21,22) else FELT if k%9<6 else INK
        def pleat(t):
            y = -154+302*t
            x = offset+39*sin(4*t+k*.144)-6*cos(9*t)
            return along(y,x,x+35,7.36,13+h*.41+4.38*sin(pi*t+k*.3))
        sweep(m,mat,pleat,43,1.6,4.35)
        if k%3!=1:
            def rib(t):
                u = .014+.966*t
                d = pleat(u)[5]
                return span(pleat(u),.81,.94,d+4.39)
            sweep(m,OAK if k in (6,11,12,17,26) else NUT,rib,44,.84,back=5.1)

    # Due pieghe si aprono a fuso. La prima si sdoppia in due tagli.
    for k in (-1,1):
        def dart(t):
            half = 1.86+13.54*sin(t*pi)**.7
            x = -152+43*sin(t*pi-.53)+k*(5.68+20*sin(t*pi))
            return along(-117+184*t,x-half,x+half,30-2*k)
        sweep(m,DARK,dart,51,1.26)
        sweep(m,OPAL,lambda t:span(dart(.019+.962*t),.086,.904,31.41-2*k),
              53,1.04,2.16,back=24)

    def dart_edge(t):
        x = 262+43*cos(t*pi)-12*sin(t*tau)
        b = 3.42+27.3*sin(t*pi)
        return along(-122+258*t,x-b,x+b,26,31)
    sweep(m,NUT,dart_edge,73,1.92,1.53)
    sweep(m,OPAL,lambda t:span(dart_edge(.045+.91*t),.185,.854,29.2,32.2),
          72,2.14,3.14,back=23.8)

    # Taglio in sbieco sopra le grucce.
    def wash(t):
        y = 116-12*sin(pi*t)+11*t
        return across(-324+278*t,y-9.4,y+11.46,32,23)
    sweep(m,NUT,wash,47,1.42)
    sweep(m,OPAL,lambda t:span(wash(.043+.914*t),.38,.88,30,25.89),
          45,1.33,1.71,back=20)
    return finish(m,name)


if __name__ == "__main__":
    export_static(__file__,build)
