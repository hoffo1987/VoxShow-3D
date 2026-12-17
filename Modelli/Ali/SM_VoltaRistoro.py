"""01 · Convocazioni. Un'ansa di noce si apre in due rive, come il lago del film."""

import sys
from math import pi, tau, sin, cos
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from volta import (NUT, OAK, GOLD, DARK, OPAL, LIGHT, FELT, CLAY, across,
                   span, sweep, contour, shell, ceiling, export_static, finish)


def build(name):
    m = ceiling()

    def river(t):
        x = -446+892*t
        center = 55*sin(t*tau*1.35-1.11)
        width = 8+74*sin(pi*t)**.65+14*sin(3*pi*t)**2
        return across(x,center-width,center+width,9+8*sin(pi*t),8+4*sin(t*tau*1.4)**2)

    sweep(m,FELT,river,175,2.1,3)
    sweep(m,NUT,lambda t: span(river(t),.012,.27,20.1,13.2),131,1.3,1.41)
    sweep(m,LIGHT,lambda t: span(river(t),.017,.041,20.67),135,.59)
    for k in range(8):
        def lath(t):
            u = .09+.79*t+.007*k
            v = .054+k*.026
            return span(river(u),v,v+.016,21.3-k*.32+2.7*sin(t*pi))
        sweep(m,OAK if k in (1,5,6) else NUT,lath,110,.55,back=11.4)

    # La sponda sul muro delle porte si alza verso la mezzeria.
    def bank(t):
        return across(-440+593*t,-163+36*t,-154+34*t+113*sin(t*pi)**1.4,10,16)
    sweep(m,CLAY,bank,96,2,2.8)
    for k in range(7):
        def veneer(t):
            u = .19+t*.44+.024*k
            return span(bank(u),.12+.099*k,.187+.099*k,16+1.12*k)
        sweep(m,NUT if k%3 else OAK,veneer,67,1.06,back=9.6)

    # Ovale lenticolare decentrato con una gola sotto il labbro di legno.
    lens = contour(-151,-4,102,61,-9,lambda t:1+.105*cos(3*t-.6))
    shell(m,NUT,lens,[(.76,27),(.95,26.8),(1,23.2),(1,15),(.92,2.8)])
    shell(m,LIGHT,lens,[(.73,28.7),(.94,28.27),(.94,26.18),(.71,26.18)],hole=True)
    shell(m,DARK,lens,[(.58,31),(.84,31),(.872,29.61),(.872,27.17),(.58,26)],hole=True)
    shell(m,OPAL,lens,[(.18,36.4),(.42,35.6),(.55,34.4),(.63,32.56),(.65,29.4),(.61,26.24)])
    shell(m,GOLD,lens,[(.634,32.15),(.656,32.15),(.664,31.72),(.664,30.85),(.631,30.85)],hole=True)

    # La seconda luce emerge dal lato opposto e si assottiglia sul fondo.
    def stream(t):
        h = 2+23*sin(pi*t)**.86
        return across(67+315*t,69-100*t-h+22*sin(t*tau),69-100*t+h+22*sin(t*tau),26,28)
    sweep(m,DARK,stream,87,1.1,2.17)
    sweep(m,OPAL,lambda t:span(stream(.022+.956*t),.11,.86,29.4,30.2),80,1.64,3.54)

    def sill(t):
        y = 116-13*sin(t*pi)
        return across(-322+274*t,y-13,y+20,29,18)
    sweep(m,NUT,sill,49,1.4)
    sweep(m,OPAL,lambda t:span(sill(.04+.92*t),.24,.61,28,24),47,.87,.74,back=16)
    return finish(m,name)


if __name__ == "__main__":
    export_static(__file__,build)
