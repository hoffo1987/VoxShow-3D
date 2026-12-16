"""Passatoia della scalinata. Motivo a ventagli, profili antiusura e luci di cortesia."""

import sys
from math import cos, sin, tau, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


gold, wood, black, lamp = "MI_Ottone", "MI_Noce", "MI_Metallo", "MI_Opale"
velvet, piping = "MI_Petrolio", "MI_Ocra"



def build(name):
    m = Model()
    # Larghezza di 176 cm e pedata di 77 cm. Le due fasce si leggono anche in fondo sala.
    m.box(velvet,(0,0,-1.45),(176,77,2.9))
    for side in (-1,1):
        for x,w in [(64,.9),(67,.8),(77,2.1),(83,.7)]:
            m.box(piping,(side*x,0,.08),(w,76.8,.12))
        for y in range(-30,33,15):
            m.box(piping,(side*72,y,.11),(4.1,4.1,.12),rotation=(0,0,45))
        m.box(black,(side*74,-35,.22),(27,5,.43),2,.15,3)
        m.box(lamp,(side*74,-35,.48),(20,2,.21),.8,.08,3)
    for j in range(3):
        x = (j-1)*39
        y = 17 if j%2 else -18
        for sign in (-1,1):
            m.tube(piping, [(x+sign*u,y+v,.07,.45) for u,v in
                            [(0,-14),(13,1),(13,5),(8,9),(5,8),(0,15)]],5)
            m.rod(piping,(x,y-11,.09),(x+sign*7,y+6,.09),.4,5)
        m.rod(piping,(x,y-14,.09),(x,y+15,.09),.5,5)
    m.box(gold,(0,-38,-1.6),(176,1.3,2.8),.48,.31,2)
    m.collision((0,0,-1.5),(176,77,3))
    return m.finish(name, 3500)


if __name__ == "__main__":
    export_static(__file__, build)
