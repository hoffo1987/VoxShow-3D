"""Doppio velluto a pieghe profonde, orlo ribattuto e binario di ottone. Larghezza 100 cm."""

import sys
from pathlib import Path
import math

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    m.rod("MI_Ottone", (-50, 0, 286), (50, 0, 286), 1.65, 24)
    # Sezione a fisarmonica chiusa. Il peso tende a distendere l'onda verso terra.
    rings = []
    for z in (2, 2.55, 3.4, 6, 14, 35, 130, 212, 260, 278, 282):
        edge = []
        for i in range(121):
            t = i/120
            a = t*math.tau*8
            x = (t-.5)*(99-4*z/282) + .64*math.sin(2*a)
            y = (5.5+z*.007)*math.sin(a+.16*math.cos(15*t+z*.015)) - 1.28*math.cos(2*a)
            edge.append((x, y, z + .59*math.sin(a)*math.exp(-z/9)))
        rings.append(edge + [(x, y+1.12, h) for x,y,h in reversed(edge)])
    m.loft("MI_Parete",rings)
    for x in range(-45,46,10):
        m.collar("MI_Ottone", (x,0,285), (1,0,0), 4, 3.3, 1.5)
    m.collision((0,0,143), (100,15,286))
    return m.finish(name, 90000)


if __name__ == "__main__":
    export_static(__file__, build)
