"""Libreria di regia con ripiani per bobine, custodie e fascicoli di copioni."""

import sys
from pathlib import Path
import math
import random

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    rng = random.Random(147)
    wood, dark = "MI_Legno", "MI_Metallo"
    for side in (-1, 1):
        m.box(wood, (side*67,0,96), (4,38,190), .72, .4)
    m.box("MI_Noce", (0,17,96), (134,2,188), .68, .3)
    for j in range(6):
        z = 6+37*j
        m.box(wood, (0,0,z), (138,38,3), .66, .32)
        if j:
            m.box("MI_Opale", (0,-11,z-1.69), (127,1.3,.46), .24)
    for s in (-1,1):
        m.box(wood, (s*32.5,-18,24.5), (64.25,2.4,33.6), .6,.32)
        m.rod("MI_Ottone",(s*7,-19,34),(s*7,-21.5,34),1.2)
    colors = ("MI_Petrolio","MI_Ocra","MI_Noce","MI_Camoscio","MI_Tela","MI_Avorio")
    front = (90, 0, 0)
    for j, start, end in ((1,-62,61),(2,-62,-6),(3,-15,56),(4,16,63)):
        x = start
        while x < end-6:
            w, h = rng.uniform(2,6), rng.uniform(23,31)
            z, y = 7.52+37*j, rng.uniform(-5,-1)
            m.box(rng.choice(colors), (x+w/2,y,z+h/2), (w,24,h), .56,.15,1)
            for t in (h-3,h-4,2):
                m.box("MI_Ottone", (x+w/2,y-12,z+t), (w-.56,.1,.25))
            # Etichette d'archivio e occhielli sui dorsi dei faldoni.
            if w > 3.4:
                cx, cy = x+w/2, y-12
                m.box("MI_Avorio", (cx,cy-.05,z+h-9.2), (w-.91,6.85,.13), .22, rotation=front)
                m.box("MI_Petrolio", (cx,cy-.13,z+h-6.7), (w-1.29,.82,.055))
                for k, width in enumerate((.59, .43, .52, .31)):
                    m.box(dark,(cx,cy-.13,z+h-8-k*.69), (w*width,.065,.17))
                m.collar("MI_Ottone", (cx,cy-.08,z+5.1), (0,1,0), .88,.64,.19,20)
                m.rod(dark,(cx,cy,z+5.1),(cx,cy-.13,z+5.1),.665,20)
            x += w+.34
    for x,j in ((25,2),(-39,3),(-20,4)):
        z = 23.65+37*j
        for y in (-10,-7):
            m.collar("MI_Alluminio", (x,y,z), (0,1,0), 16, 13, .52, 48)
            for i in range(6):
                a = i*math.tau/6
                m.box("MI_Alluminio", (x+8*math.cos(a),y,z+8*math.sin(a)),
                      (11, .46, 3.9), rotation=(0,-60*i,0))
            m.collar("MI_Alluminio",(x,y,z),(0,1,0),4,1,.6,28)
        m.collar("MI_Noce",(x,-8.5,z),(0,1,0),13.5,1,2.45,48)
        # Avvolgimento, mozzo e fissaggi sulla flangia rivolta verso il vetro.
        for r in (6.,7.1,8.5,9.3,11.1,12.5):
            m.collar(dark,(x,-9.73,z),(0,1,0),r,r-.105,.055,64)
        m.collar("MI_Ottone",(x,-10.31,z),(0,1,0),3.25,1.3,.28,32)
        m.collar(dark,(x,-10.27,z),(0,1,0),15.39,15.19,.08,64)
        for i in range(6):
            a = i*math.tau/6
            u, v = x+14.15*math.cos(a), z+14.15*math.sin(a)
            m.rod(dark,(u,-10.2,v),(u,-10.32,v),.47,12)
            m.rod("MI_Ottone",(u,-10.31,v),(u,-10.4,v),.29,12)
        m.box("MI_Avorio",(x+8.54,-10.28,z),(7.41,2.52,.13),.38,rotation=front)
        for i in range(j+1):
            m.box(dark,(x+6.85+i*.83,-10.36,z),(.39,.055,1.23))
    m.collision((0,0,96),(138,38,192))
    return m.finish(name, 90000)


if __name__ == "__main__":
    export_static(__file__, build)
