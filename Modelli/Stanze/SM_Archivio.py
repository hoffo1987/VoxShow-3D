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
        m.box("MI_Ottone",(s*32.5,-19.58,29),(18,6.45,.92),.78,.26,3,(90,0,0))
        m.box("MI_Avorio",(s*32.5,-20.07,29),(14,4.7,.16),.32,rotation=(90,0,0))
        # Cartellini «VOCI» e «RULLI». Le lettere seguono la griglia 3 × 5
        # della tastiera, con l'origine in basso a sinistra.
        inscription = "VOCI" if s < 0 else "RULLI"
        strokes = {"V": "c1e", "O": "ce20c", "C": "ec02", "I": "d1",
                   "R": "0ce86 72", "U": "c02e", "L": "c02"}
        for i, letter in enumerate(inscription):
            cx = s*32.5+(i-(len(inscription)-1)/2)*2.46
            for path in strokes[letter].split():
                for a, b in zip(path, path[1:]):
                    points = []
                    for point in (a, b):
                        row, col = divmod(int(point, 16), 3)
                        points.append((cx+(col-1)*.71, -20.17, 29+(row-2)*.69))
                    m.rod(dark, *points, .14, 6)
        m.collar(dark,(s*7,-19.29,34),(0,1,0),1.93,1.08,.42,24)
        m.collar("MI_Ottone",(s*7,-19.46,34),(0,1,0),1.77,1.54,.18,24)
        for t in (-1,1):
            x = s*32.5+8*t
            m.rod(dark,(x,-19.97,29),(x,-20.14,29),.43,12)
        # Griglia di ventilazione nell'anta inferiore.
        for i in range(4):
            m.box("MI_Noce",(s*32.5,-19.21,13.2+i*1.63),(38,.84,.13),.38,rotation=(90,0,0))
    for level in range(1,5):
        for s in (-1,1):
            for h in (1.97,32.58):
                m.rod("MI_Alluminio",(65.4*s,-14,7.5+37*level+h),(64.68*s,-14,7.5+37*level+h),.48)
    colors = ("MI_Petrolio","MI_Ocra","MI_Noce","MI_Camoscio","MI_Tela","MI_Avorio")
    front = (90, 0, 0)
    file_id = 0
    for j, start, end in ((1,-62,61),(2,-62,-6),(3,-15,56),(4,16,63)):
        x = start
        while x < end-6:
            w, h = rng.uniform(2,6), rng.uniform(21,32)
            z, y = 7.52+37*j, rng.uniform(-5,-1)
            m.box(rng.choice(colors), (x+w/2,y,z+h/2), (w,24,h), .56,.15,1)
            m.box("MI_Avorio",(x+w/2,y+.46,z+h+.032),(w-.74,21.7,.13),.24)
            for t in (h-3,h-4,2):
                m.box("MI_Ottone", (x+w/2,y-12,z+t), (w-.56,.1,.25))
            # Etichette d'archivio e occhielli sui dorsi dei faldoni.
            if w > 3.4:
                cx, cy = x+w/2, y-12
                m.box("MI_Avorio", (cx,cy-.05,z+h-9.2), (w-.91,6.85,.13), .22, rotation=front)
                file_id += 1
                m.box("MI_Petrolio", (cx,cy-.13,z+h-6.39), (w-1.29,.78,.055), rotation=front)
                # Numerazione dei copioni. Il timbro precede le due righe
                # del titolo e la fascetta è incollata sul piano della carta.
                for col, digit in enumerate(f"{file_id:02}"):
                    mask = (0x3f,0x06,0x5b,0x4f,0x66,0x6d,0x7d,0x07,0x7f,0x6f)[int(digit)]
                    for k,(dx,dz) in enumerate(((0,2),(1,1),(1,-1),(0,-2),(-1,-1),(-1,1),(0,0))):
                        if mask & (1 << k):
                            m.box(dark,(cx+(col-.5)*1.09+dx*.351,cy-.134,z+h-8.51+dz*.541),
                                  (.17,.059,.99) if dx else (.628,.059,.17))
                for k, width in enumerate((.59, .36+.062*(file_id%4))):
                    m.box(dark,(cx,cy-.13,z+h-10.63-k*.82), (w*width,.065,.17))
                m.collar("MI_Ottone", (cx,cy-.08,z+5.1), (0,1,0), .88,.64,.19,20)
                m.rod(dark,(cx,cy,z+5.1),(cx,cy-.13,z+5.1),.665,20)
            x += w+.34
    for x,j in ((25,2),(-39,3),(-20,4)):
        z = 23.65+37*j
        # Fermi in sughero sotto ciascuna bobina.
        for s in (-1,1):
            m.box("MI_Camoscio",(x+7.61*s,-8.6,z-15.31),(3.36,8.35,1.52),.48,.29)
    # Battuta impiallacciata e portacartellini in ottone a lato di ciascun ripiano.
    for level in range(1,5):
        z = 6+37*level
        m.box("MI_Noce", (0,-19.025,z), (135.75,2.52,.23), .39, steps=4, rotation=front)
        m.box("MI_Ottone", (0,-19.152,z+.74), (134.98,.183,.092), rotation=front)
        for side in (-1,1):
            x = side*59
            m.box("MI_Ottone",(x,-19.21,z),(12.3,2.48,.46),.52,.19,4,front)
            m.box(dark,(x,-19.44,z),(10,1.98,.137),.26,rotation=front)
            for tick in range(level):
                m.box("MI_Avorio", (x+(tick-(level-1)/2)*1.41,-19.514,z),
                      (.56,1.29,.09),.13,rotation=front)
    # Vani liberi tra i dorsi. Una scatola unica intrappolerebbe le bobine.
    m.collision((0,0,22.25),(138,38,44.5))
    m.collision((0,17,118),(130,2,147))
    for side in (-1,1):
        m.collision((side*67,0,118),(4,38,147))
    for j in range(2,6):
        m.collision((0,0,6+37*j),(130,38,3))
    for j, left, right in ((1,-62,61),(2,-62,-6),(3,-15,56),(4,16,63)):
        m.collision(((left+right)/2,-3,21+37*j),(right-left,25,27))
    return m.finish(name, 90000)


if __name__ == "__main__":
    export_static(__file__, build)
