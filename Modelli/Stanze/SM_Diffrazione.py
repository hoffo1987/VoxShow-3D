"""Diffusore in tre essenze con cornice, incastri e perni di fissaggio da 112 × 112 cm."""

import sys
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static



def build(name):
    m = Model()
    m.box("MI_Tela", (0, 0, 56), (112, 3, 112), 1.2, .4)
    for s in (-1, 1):
        m.box("MI_Noce", (s*54.8, -8, 56), (2.4, 19, 112), .32, .16)
        m.box("MI_Noce", (0, -8, 56+s*54.8), (107.2, 19, 2.4), .32, .16)
        m.box("MI_Ottone",(s*54.8,-17.5,56),(.23,.18,103))
        m.box("MI_Ottone",(0,-17.5,56+s*54.8),(103,.18,.23))
        for t in (-1,1):
            x,z = 54.8*s,56+54.8*t
            m.rod("MI_Metallo",(x,-17.42,z),(x,-17.64,z),.8,20)
            m.collar("MI_Ottone",(x,-17.67,z),(0,1,0),.67,.31,.16,8)
    for j in range(15):
        for i in range(15):
            d = 3 + ((i*i+j*j+2*i+6*j) % 17)*.9
            slot = ("MI_Noce","MI_Legno","MI_Camoscio","MI_Legno","MI_Legno")[(i*3+j*7+i*j)%5]
            m.box(slot, ((i-7)*7.1, -1.35-d*.5, 56+(j-7)*7.1), (6.91, d, 6.91), .34, .27, 1)
    m.collision((0, -8.5, 56), (112, 20, 112))
    return m.finish(name, 27000)


if __name__ == "__main__":
    export_static(__file__, build)
