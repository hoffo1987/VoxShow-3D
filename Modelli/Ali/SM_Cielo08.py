"""08 · Controluce. Dall'apertura a iride alle quinte del cinema."""

import sys
from math import pi, tau, sin, cos
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from volta import (NUT, OAK, GOLD, DARK, OPAL, LIGHT, FELT, CLAY, INK,
                   across, along, span, sweep, contour, shell, ceiling, export_static, finish)


def build(name):
    m = ceiling()
    # I petali in lana ruotano con raggi diversi. Il margine interno di
    # ogni pala scompare sotto il risvolto del pozzo luminoso.
    aperture = contour(-145,-13,102,69,-6)
    shell(m,FELT,aperture,[(.61,19.5),(.86,18.3),(1.54,10.4),(2.14,6.21),(2.148,2.4)],128)
    for k in range(19):
        phi = tau*k/19
        mat = (NUT if k%4==1 else CLAY) if k<10 else (OAK if k in (14,17) else INK)
        def vane(t):
            a = phi+.64*t+.15*sin(t*pi)
            scale = .68+1.24*t
            x,y = aperture(a,scale)
            u,v = aperture(a+.36,scale)
            return x,y,u,v,26-18*t,21-16*t
        sweep(m,mat,vane,29,1.66,1.38)
        def border(t):
            p = vane(.07+.87*t)
            return span(p,.076,.149,p[4]+1.27)
        sweep(m,GOLD if k in (1,9) else NUT,border,17,.52,back=6.01)
    shell(m,DARK,aperture,[(.61,28.76),(.819,28.76),(.868,26.61),(.877,23.1),
                           (.87,16.42),(.6,16.42)],112,True)
    shell(m,OPAL,aperture,[(.117,36.98),(.32,36.21),(.49,34.55),(.636,31.72),
                           (.689,28.21),(.659,19.05)],128)
    shell(m,GOLD,aperture,[(.735,29.24),(.773,29.24),(.779,28.47),(.734,28.47)],112,True)

    # Dall'ultima porta alla cabina i fianchi si allargano come i due
    # lembi di un sipario, senza attraversare la luce del vano.
    for sign in (-1,1):
        for i in range(11):
            def drape(t):
                x = 33+401*t
                y = 21+i*8.46+(.74*i+43)*t+15*sin(pi*t*1.76+i*.053)
                d = 14.14+8.8*sin(t*pi)+4.8*cos(.75*i)
                return across(x,sign*y,sign*(y+11.5),d,d-3.1)
            sweep(m,NUT if i==3 else CLAY if i in (0,1,6) else INK,drape,33,1.14,2.63)
        def inner(t):
            x = 55+347*t
            y = 16+51*t+15*sin(pi*t*1.76)
            return across(x,sign*y,sign*(y+3.68),24+3*sin(pi*t))
        sweep(m,LIGHT,inner,64,.86)

    # Il vetro si allarga nella prospettiva dell'arrivo.
    def beam(t):
        h = 3+41*t+4.3*sin(pi*t)
        return across(117+237*t,-h,h,29.1-3.42*t)
    sweep(m,DARK,beam,67,1.6,2.14)
    sweep(m,OPAL,lambda t:span(beam(.035+.941*t),.071,.929,31,29.8),
          66,1.76,3.8,back=24)
    for k in range(7):
        x = 280+9.34*k
        def fin(t):
            h = 33+1.59*k
            return along((2*t-1)*h,x-.95,x+.95,35.6-4.1*(2*t-1)**2)
        sweep(m,DARK,fin,18,.48,back=24)
    # La luce sulla locandina riprende la curvatura dell'iride.
    def marquee(t):
        y = 101+17*sin(t*pi)
        h = 5+9*sin(t*pi)
        return across(-318+266*t,y-h,y+h,28,21)
    sweep(m,DARK,marquee,66,2.11)
    sweep(m,OPAL,lambda t:span(marquee(.056+.888*t),.34,.83,27.54,23.72),
          53,.93,.84,back=19)
    return finish(m,name)


if __name__ == "__main__":
    export_static(__file__,build)
