"""05 · Interfono. Due ventagli acustici convergono fra la postazione e la porta."""

import sys
from math import pi, sin, cos
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from volta import (NUT, OAK, DARK, OPAL, LIGHT, FELT, CLAY, INK, GREEN,
                   along, span, sweep, ceiling, export_static, finish)


def build(name):
    m = ceiling()
    # I fuochi sono oltre le pareti. Si accende il bordo dei settori di
    # raggio intermedio, all'altezza del passaggio, sempre dentro la sagoma.
    def front(angle, lo, hi, depth, rise):
        a,b = sin(angle),cos(angle)
        return (-144+lo*a,-223+lo*b,-144+hi*a,-223+hi*b,depth,depth+rise)

    # La svasatura dell'ingresso raccoglie i primi raggi in una conchiglia.
    def flare(t):
        edge = -415+128*t-28*sin(2*pi*t)
        return along(-161+314*t,edge,edge+97+96*sin(pi*t),6.2,9.12)
    sweep(m,FELT,flare,84,1.66,1.37)
    for k in range(4):
        def rail(t):
            u = .025+.94*t
            return span(flare(u),.068*k+.017,.068*k+.057,10.1+1.24*k)
        sweep(m,LIGHT if k==1 else NUT,rail,72,.72,back=4.2)

    sweep(m,FELT,lambda t:front((t-.5)*1.48,92,335,9,12.42),114,2.1,2.37)
    for k in range(13):
        def stave(t):
            r = 104+k*7.65
            phase = (t-.45)*(.98+.039*k)
            return front(phase,r,r+5.7,12.2+5.5*t+1.23*(k%4),.84)
        sweep(m,OAK if k in (3,5,11) else NUT,stave,61,1.48,back=7.8)
    for i in range(3):
        spread = (1.29,.89,.54)[i]
        r = 208+18*i
        def arc(t):
            a = (t-.5)*spread+.044*i
            h = 2.5+5.4*sin(t*pi)
            return front(a,r-h,r+h,28.6+1.15*i,1.3)
        sweep(m,DARK,arc,65,.93)
        def lamp(t):
            return span(arc(.018+t*.964),.16,.85,30.34+1.15*i,31.54+1.15*i)
        sweep(m,OPAL,lamp,66,1.21,1.31,back=26.49)
    for i in range(6):
        def outer(t):
            r = 266+10.1*i
            return front(.74-1.42*t+.021*i,r,r+7.82,24.4+.42*i,-.78)
        sweep(m,GREEN if i%2 else NUT,outer,75,1.2,back=11.4)

    # La seconda conca è piegata nel senso contrario. Il naso luminoso si
    # restringe in una fessura sul fianco della galleria.
    def rear(t, v, w, d):
        a = (t-.51)*1.31
        return (235+v*sin(a),219-v*cos(a),235+w*sin(a),219-w*cos(a),d,d-3.42)
    sweep(m,INK,lambda t:rear(t,84,334,14.4),86,2.16,4.27)
    sweep(m,CLAY,lambda t:rear(t,92,169,18.3),83,1.62,3.8)
    for k in range(8):
        def finger(t):
            r = 251+10.16*k
            return rear(.074+(.84-.034*k)*t,r,r+7.12,24-k*.53)
        sweep(m,NUT if k%3 else OAK,finger,58,1.43,back=9.8)
    def reed(t):
        h = 5+22*sin(t*pi)**1.35
        return rear(.11+.83*t,210-h,210+h,30.88)
    sweep(m,DARK,reed,78,2.13)
    sweep(m,OPAL,lambda t:span(reed(.026+.948*t),.12,.93,32,28.87),74,1.66,4.8,back=24)

    def sill(t):
        a = -.455+.682*t
        return front(a,324,352,32,-11)
    sweep(m,NUT,sill,54,1.89)
    sweep(m,LIGHT,lambda t:span(sill(.04+.92*t),.22,.81,32,25),54,.96,1.1,back=20)
    return finish(m,name)


if __name__ == "__main__":
    export_static(__file__,build)
