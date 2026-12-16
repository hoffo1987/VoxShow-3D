"""Velluto foderato con pieghe vive, bordo ribattuto, anelli su binario e passanti cuciti."""

import sys
from pathlib import Path
import math

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static



def build(name):
    m = Model()
    brass, velvet = "MI_Ottone", "MI_Parete"
    m.rod(brass, (-50, 0, 286), (50, 0, 286), 1.65, 32)
    for s in (-1, 1):
        m.rod("MI_Metallo",(46*s,0,286),(46*s,0,297),1.2,20)
        m.rod(brass,(48*s,0,286),(50*s,0,286),2.26,32)

    def point(t, z):
        h = z/280
        # Otto pieghe in testa. Il peso dà ampiezza alla gonna in basso.
        a = t*math.tau*8
        wave = a + .24*math.sin(11*t+3*h) + .27*math.cos(17*t-5*h) + .38*(1-h)*math.sin(22*t)
        hem = math.exp(-z/16)
        x = (t-.5)*(99-6*h) + 1.14*math.sin(4*h+3*t)*(1-h) + .33*math.sin(2*a)
        y = (4.9+1.23*h+.89*math.sin(14*t+6*h))*math.sin(wave) - 1.44*math.cos(2*wave)
        y += 1.71*math.sin(16*t+4*h)+1.2*hem*math.cos(wave+1)
        return x, y, z + (.64*math.sin(wave)+.91*math.cos(11*t))*hem

    rings = []
    levels = [2.4,2.77,3.8,6,9,13,19,26,38,*range(54,256,18),266,273,277,280,281]
    for z in levels:
        edge = [point(i/160,z) for i in range(161)]
        rings.append(edge + [(x, y+.88, h) for x,y,h in reversed(edge)])
    m.loft(velvet,rings)
    for z in (4.2, 8.3, 269, 277):
        m.tube("MI_Tela",[(x,y-.08,h,.135) for x,y,h in (point(i/160,z) for i in range(161))],6)
    for t in (0,1):
        m.tube(velvet,[(*point(t,z),.42) for z in levels],10)
    for i in range(9):
        x,y,_ = point(i/8,280)
        m.collar(brass, (x,0,285.5), (1,0,0), 3.84, 3.13, 1.15,32)
        m.tube(velvet,[(x,y,276,.96),(x,y,280,.95),(x,0,282.7,.77)],10)
    m.collision((0,0,143), (100,15,286))
    return m.finish(name, 29000)


if __name__ == "__main__":
    export_static(__file__, build)
