"""06 · Risonanza. Tavola armonica in legno, due fori a goccia e corde di luce."""

import sys
from math import pi, sin, cos, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from volta import (NUT, OAK, GOLD, DARK, OPAL, LIGHT, FELT, CLAY, INK,
                   across, along, span, sweep, contour, shell, ceiling, export_static, finish)


def build(name):
    m = ceiling()
    # Tavola continua che si stringe all'altezza del ponte. Gli strati
    # laterali riprendono lo stesso profilo con spessori e pendenze diverse.
    def board(t):
        belly = 35+109*sin(t*pi)**.75-74*exp(-((t-.53)/.095)**2)
        y = 16*sin(2*pi*t)+7*cos(3*pi*t)
        return across(-443+886*t,y-belly,y+belly,10.7+6*t,19.1-9*t)
    sweep(m,NUT,board,182,2,4.14)
    sweep(m,INK,lambda t:span(board(t),.11,.88,16.9,17.42),173,1.67,4.61)
    for i in range(3):
        v = .019+i*.027
        for sign in (-1,1):
            def binding(t):
                u = .034+t*.932
                s = v if sign<0 else 1-v-.022
                return span(board(u),s,s+.02,20.33+i*.72)
            sweep(m,OAK if i else LIGHT,binding,102,.72,back=8.23)

    # Le doghe trasversali emergono da entrambe le fasce della cassa.
    for k in range(18):
        x = -384+44*k
        q = board((x+443)/886)
        sign = -1 if k<9 else 1
        reach = q[1] if sign<0 else q[3]
        end = 152-15*cos(.92*k)
        for j in range(3):
            def bar(t):
                y = reach*.84*(1-t)+t*end*sign
                u = x+j*11+23*sin(pi*t+.32*k)
                h = 2.71+1.18*sin(pi*t)
                return along(y,u-h,u+h,18.1-9*t+2.6*sin(.93*k))
            sweep(m,OAK if j==1 else FELT,bar,15,.97)

    # Le due bocche hanno il bordo svasato. Solo la parte interna del
    # taglio è in opalina, interrotta da una nervatura continua.
    first = contour(-163,-14,136,51,-13,lambda t:1+.16*cos(t+.13)-.093*cos(3*t-.58))
    shell(m,DARK,first,[(.68,25.3),(.89,25.3),(.98,23.33),(1,20.71),(.965,13),(.67,13)],112,True)
    shell(m,OPAL,first,[(.19,32.87),(.58,32.1),(.74,30.48),(.82,27.28),(.83,23.4),(.75,16)],112)
    shell(m,FELT,first,[(.22,34.27),(.51,33.97),(.552,32.57),(.54,31.17)],108)
    second = contour(268,4,91,67,19,lambda t:1+.16*sin(2*t+.67)+.086*cos(3*t))
    shell(m,CLAY,second,[(.75,28),(.93,26.8),(1,22.64),(.972,13.7)],124)
    shell(m,OPAL,second,[(.27,33.4),(.59,32.54),(.727,30.43),(.76,27.47),(.71,24.21)],124)
    for k in range(-2,3):
        def string(t):
            y = 4+k*7.26+5*sin(pi*t)
            return across(134+236*t,y-1.11,y+1.11,21+13.75*sin(t*pi))
        sweep(m,GOLD if k==0 else NUT,string,64,.58,back=14.9)

    def cut(t):
        h = 4+18*sin(t*pi)
        y = 116-7*sin(2*pi*t)
        return across(-310+250*t,y-h,y+h,31,23)
    sweep(m,FELT,cut,61,1.56)
    for k in range(2):
        sweep(m,OPAL,lambda t:span(cut(.038+.924*t),.17+k*.37,.38+k*.37,32-k*3,30-k*3),
              49,.96,.81,back=21.3)
    return finish(m,name)


if __name__ == "__main__":
    export_static(__file__,build)
