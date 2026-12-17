"""07 · Intreccio. Due nastri fluidi si alternano in primo piano e tornano nella lana."""

import sys
from math import pi, tau, sin, cos
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from volta import (NUT, OAK, GOLD, DARK, OPAL, LIGHT, FELT, CLAY, GREEN,
                   across, along, span, sweep, ceiling, export_static, finish)


def build(name):
    m = ceiling()

    def loop(t, sign):
        y = 81*sign*sin(t*tau-.83)
        w = 17+46*sin(pi*t)**.72+6*sin(3*pi*t)
        rise = 19+7.13*sign*cos(t*tau-.83)
        return across(-429+858*t,y-w,y+w,rise-3*sign,rise+3*sign)
    for sign in (-1,1):
        def ribbon(t):
            return loop(t,sign)
        sweep(m,CLAY if sign<0 else FELT,ribbon,176,2.1,2.52)
        # La luce indiretta rimane nell'incavo, sotto la bordatura.
        for k in range(3):
            def lip(t):
                p = ribbon(.024+.952*t)
                v = .021+k*.056 if sign>0 else .82+k*.056
                d = p[4]+(p[5]-p[4])*v
                return span(p,v,v+.043,d+1.72+(k!=1)*1.32)
            sweep(m,LIGHT if k==1 else NUT,lip,127,1.08,back=7.1)

    # Due pettini di legno seguono le insenature ai margini dell'intreccio.
    for i in range(11):
        def flute(t):
            y = -107+i*8.6-46*sin(pi*t*.73)
            x = -417+314*t+2.6*i
            return across(x,y-3.57,y+3.57,10.36+3.1*cos(i*.61))
        sweep(m,OAK if i%4==0 else NUT,flute,35,.92)
    for i in range(12):
        def reed(t):
            x = 141+i*20.8-26*sin(t*pi)
            return along(-154+302*t,x-5,x+6,10.16+4.72*sin(t*pi+i*.2))
        sweep(m,NUT if i%3 else OAK,reed,30,1.25)

    # La luce sul percorso si avvita da un lato all'altro del primo intreccio.
    def luminous_fold(t):
        y = -38+82*t+6*cos(t*tau)
        w = 2+15*sin(t*pi)
        return across(-277+246*t,y-w,y+w,30.23+2*t,32.96-3*t)
    sweep(m,DARK,luminous_fold,88,1.73,2.23)
    sweep(m,OPAL,lambda t:span(luminous_fold(.024+.951*t),.148,.863,34.4,33.73),
          87,1.43,2.28,back=27.1)

    def buckle(t):
        y = -95+184*t
        x = 237-32*sin(t*tau+.48)
        w = 5+16*sin(pi*t)
        return along(y,x-w,x+w,31,33)
    sweep(m,GREEN,buckle,84,1.97)
    sweep(m,OPAL,lambda t:span(buckle(.024+.95*t),.24,.94,32.48,33.8),
          86,1.19,2.47,back=25.2)
    sweep(m,GOLD,lambda t:span(buckle(.03+.94*t),.101,.156,31.66),
          76,.45,back=29)

    # Sulla parete interna una piega prosegue oltre l'incrocio.
    def wall(t):
        y = 110-12*cos(t*pi)
        return across(-321+272*t,y-17,y+14,37,29)
    sweep(m,NUT,wall,56,1.82)
    sweep(m,LIGHT,lambda t:span(wall(.034+.932*t),.42,.84,35.63,31.77),
          54,1.09,1.33,back=27.42)
    return finish(m,name)


if __name__ == "__main__":
    export_static(__file__,build)
