"""Plafoniera a stella con tre corone di vetro e costole in bronzo. Pivot al soffitto."""

import sys
from math import cos, sin, tau, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


gold, wood, black, lamp = "MI_Ottone", "MI_Noce", "MI_Metallo", "MI_Opale"
velvet, piping = "MI_Petrolio", "MI_Ocra"



def build(name):
    m = Model()
    def p(a,r,z):
        return r*cos(a),r*sin(a),z
    m.rod(wood,(0,0,-8),(0,0,0),213,96)
    m.rod("MI_Parete",(0,0,-10),(0,0,-8),201,96)
    for r in [206,197,158,147,97]:
        m.collar(gold,(0,0,-10),(0,0,1),r+1.6,r-1.6,6,96)
    for i in range(48):
        a = i*tau/48
        tip = 191 if i%2 else 148
        for sign in (-1,1):
            m.rod(gold,p(a+.066*sign,88,-12),p(a,tip,-12),1.2,6)
        if i%2:
            m.rod(lamp,p(a,173,-13),p(a,173,-11),3,10)
        m.rod(gold,p(a,92,-26),p(a,147,-11),1.6,8)
    for r,z,n in [(93,-32,48),(70,-49,36),(43,-63,24)]:
        m.rod(black, (0,0,z-2),(0,0,z+23),r+1,n)
        m.rod(lamp, (0,0,z-3),(0,0,z),r-4,n)
        for i in range(n):
            angle = tau*i/n
            m.rod(lamp,p(angle,r,z),p(angle,r,z+19),4.9,10)
            m.rod(gold,p(angle+pi/n,r+3,z),p(angle+pi/n,r+3,z+19),1,7)
        for h in (z,z+18):
            m.collar(gold, (0,0,h), (0,0,1),r+6,r-5,3.5,n)
    m.tube(gold, [(0,0,-81,1),(0,0,-73,7),(0,0,-70,11),(0,0,-66,21)],32)
    m.collision((0,0,-14),(260,260,25))
    return m.finish(name, 24000)


if __name__ == "__main__":
    export_static(__file__, build)
