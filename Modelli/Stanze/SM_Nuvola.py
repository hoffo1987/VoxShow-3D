"""Isola sospesa su tiranti, guarnizione in feltro e listelli tagliati a onda."""

import sys
from pathlib import Path
import math

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static



def build(name):
    m = Model()
    m.box("MI_Metallo", (0, 0, -14), (218, 117, 5), 14, 1, 7)
    m.box("MI_LED", (0, 0, -12), (216, 115, 2.8), 13, .6, 7)
    m.box("MI_Legno", (0, 0, -18), (222, 121, 8), 15, 1.3, 7)
    m.box("MI_Noce", (0,0,-18.4), (222.4,121.4,1.14),15.2,.35,7)
    m.box("MI_Tela", (0, 0, -21), (216, 115, 4), 12, 1.5, 7)
    m.box("MI_Petrolio", (0, 0, -23), (213, 112, 7), 11, 2.7, 7)
    for s in (-1,1):
        for t in (-1,1):
            m.rod("MI_Metallo", (87*s, 42*t, -12), (87*s, 42*t, 0), .4)
            m.rod("MI_Metallo", (87*s, 42*t, -3), (87*s, 42*t, 0), 2)
    for i in range(-7,8):
        x = i*13.4
        length = 57+42*math.cos(.55*i)**2
        y = 4*math.sin(.8*i)
        for z, width, slot in ((-26.46,4.26,"MI_Tela"),(-27.06,3.54,"MI_Legno")):
            m.box(slot, (x, y, z), (width,length,1.52),width*.476,.45,4)
        for s in (-1,1):
            m.rod("MI_Ottone",(x,y+s*(length*.5-2),-27.76),(x,y+s*(length*.5-2),-27.95),.71,12)
    return m.finish(name, 11800)


if __name__ == "__main__":
    export_static(__file__, build)
