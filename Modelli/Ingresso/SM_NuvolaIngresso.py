"""Nuvola luminosa del foyer. Appesa al soffitto nel punto di origine."""
import sys
from math import cos, sin, pi, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m=Model()
    def pad(mat, z, w, h, depth, radius, roll):
        m.box(mat,(0,0,-z),(w,h,depth),radius,roll,14)
    pad("MI_Metallo",1.3,338,243,2.6,66,.42)
    pad("MI_Opale",3.9,334,239,2.65,64,.55)
    pad("MI_Noce",7.8,340,245,6,67,.66)
    pad("MI_Ottone",11.05,337,242,.85,65,.2)
    pad("MI_Petrolio",12,333,238,1.66,64,.48)
    pad("MI_Noce",13,293,198,2.8,56,.56)
    pad("MI_Ottone",14.75,290,195,1.1,55,.34)
    pad("MI_Opale",15.6,285,190,1.6,53,.48)
    # Listelli a sfumare come quelli dei pannelli in regia.
    for i in range(-9,10):
        width=68+64*(.5+.5*cos(i*.76)) + 23*cos(i*pi/18)
        m.box("MI_Legno",(i*12.,0,-17.35),(3.8,width,2.3),1.87,.48,5)
    for x in (-105,105):
        for y in (-107,107):
            m.rod("MI_Ottone",(x,y,-12.55),(x,y,-13.6),2.72,24)
            m.rod("MI_Metallo",(x,y,-13.4),(x,y,-13.68),1.2,18)
    return m.finish(name,14500)


if __name__ == "__main__":
    export_static(__file__, build)
