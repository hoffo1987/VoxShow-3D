"""Boiserie in rovere oliato con biselli, fresatura e due correnti applicati."""

import sys
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static



def build(name):
    m = Model()
    m.box("MI_Tela", (0, 0, 135), (91.98, 3, 270), .45, .2)
    for i in range(16):
        x = (i-7.5)*5.75
        # Il profilo lascia due gole d'ombra sul lato del listello.
        section = [(-1.88,-1.34),(-1.88,-3.15),(-1.64,-3.38),(-1.64,-3.7),
                   (-1.88,-3.89),(-1.88,-4.49),(-1.54,-4.91),(1.54,-4.91),
                   (1.88,-4.49),(1.88,-3.89),(1.64,-3.7),(1.64,-3.38),(1.88,-3.15),(1.88,-1.34)]
        # Rientro del bordo superiore e inferiore, con la costa viva solo sul retro.
        # Le coppie di profili esterni incorniciano il campo di rovere.
        # Il salto di profondità fa leggere una pausa fra moduli affiancati.
        edge = min(i, 15-i)
        depth = (.62, .8, .91, 1)[min(edge, 3)] - .027*(i%3)
        m.loft("MI_Noce" if edge < 2 else "MI_Legno",
               [[(x+u*scale, -1.34+(v+1.34)*scale*depth, z) for u,v in section]
                for z, scale in ((.1,.89), (.52,1), (269.48,1), (269.9,.89))],False)
        # Inserto di feltro affiorante fra due listelli, fissato nei correnti.
        if i < 15:
            m.box("MI_Tela",(x+2.875,-1.87,135),(1.47,1.27,265),.54,steps=2)
    for z in (4, 266):
        m.box("MI_Noce", (0, -5, z), (91.94, .94, 2.28), .28, .12)
        m.box("MI_Ottone", (0, -5.48, z), (91.94, .33, .47), .14, .09, 1)
        for x in (-43.125,43.125):
            m.rod("MI_Metallo",(x,-5.43,z),(x,-5.79,z),.73,16)
            m.rod("MI_Ottone",(x,-5.72,z),(x,-5.88,z),.42,8)
    m.collision((0,-1.7,135), (92, 6.5, 270))
    return m.finish(name, 3500)


if __name__ == "__main__":
    export_static(__file__, build)
