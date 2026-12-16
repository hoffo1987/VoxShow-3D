"""Secchiello a righe con mais scoppiato, cartiglio a stella e biglietto di ingresso."""

import sys
from math import cos, sin, tau
from random import Random
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


gold, wood, black, lamp = "MI_Ottone", "MI_Noce", "MI_Metallo", "MI_Opale"
velvet, piping = "MI_Petrolio", "MI_Ocra"



def build(name):
    m = Model()
    rng = Random(87)
    first = len(m.faces)
    m.tube("MI_Avorio",[(0,0,0,7),(0,0,18,10)],48)
    for i in range(48):
        if i%4 < 2:
            m.surface[first+i] = (velvet, True)
    for z,r in [(.4,7.3),(17.2,10.05),(18.1,10.4)]:
        m.collar("MI_Ceramica",(0,0,z),(0,0,1),r,r-.52,.67,48)
    m.rod(gold,(0,-8,9),(0,-9,9.17),5.2,32)
    m.rod(black,(0,-8.8,9.17),(0,-9.2,9.24),4.6,32)
    for i in range(5):
        a = i*tau/5
        m.rod("MI_Avorio",(0,-9.3,9.24),(sin(a)*3.9,-9.3-cos(a)*.65,9.24+cos(a)*3.9),.48,6)
    for i in range(103):
        a = 2.4*i
        r = 9.2*(i/103)**.5
        x,y,z = cos(a)*r,sin(a)*r,21-.031*r*r+rng.uniform(-.6,.6)
        for k in range(3):
            c = a+tau*k/3
            u,v = x+cos(c)*.67,y+sin(c)*.67
            h = z+rng.uniform(-.6,.6)
            m.tube(rng.choice(["MI_Avorio","MI_Ceramica","MI_Avorio","MI_Camoscio"]),
                   [(u,v,h-.82,.4),(u,v,h,.99),(u+.12,v,h+.77,.45)],6)
    m.box("MI_Avorio",(12,0,.1),(5,12,.16),.32)
    for x in (10,14):
        m.box(velvet,(x,0,.19),(.17,11,.05))
    for j in range(11):
        m.box(black,(11+j*.19,2,.19),(.06+.06*(j%2),4,.04))
    for j in range(3):
        m.box(velvet,(12,-1-j*.6,.19),(3,.23,.04))
    m.collision((0,0,10),(16,16,20))
    return m.finish(name, 12000)


if __name__ == "__main__":
    export_static(__file__, build)
