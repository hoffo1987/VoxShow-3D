"""Dittico sopra i monitor di regia. Due stampe su carta e cornici incassate."""

import sys
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static



def build(name):
    m = Model()
    for x in (-40,40):
        m.box("MI_Noce",(x,0,0),(66,83,2.82),.43,.21,4,(90,0,0))
        m.box("MI_Avorio",(x,-1.47,0),(62.6,79.7,.34),.16,.11,2,(90,0,0))
        for s in (-1,1):
            m.box("MI_Ottone",(x+31.25*s,-1.68,0),(.38,.37,79.6),.14,.11)
            m.box("MI_Ottone",(x,-1.68,39.7*s),(62.49,.37,.38),.14,.11)
            m.box("MI_Metallo",(x+32.24*s,-1.47,0),(1.48,1.72,82.96),.31,.17)
            m.box("MI_Metallo",(x,-1.47,40.74*s),(63.04,1.72,1.46),.31,.17)
        m.box("MI_Schermo",(x,-1.67,1),(55.5,.16,71.5))
        # Passepartout in cartoncino. Il bisello scende fino al foglio.
        # Il bordo inferiore rimane più ampio della fascia sopra la stampa.
        rings = []
        for sx, sz in ((-1,-1), (-1,1), (1,1), (1,-1)):
            rings.append([(x+sx*w, y, center+sz*h) for w,h,center,y in (
                (27.69,35.69,1,-1.63), (27.69,35.69,1,-1.76),
                (28.06,36.06,1,-1.99), (30.92,39.32,0,-1.99), (30.92,39.32,0,-1.55))])
        m.loft("MI_Avorio", rings[::-1], smooth=False, closed=True)
    obj = m.finish(name,3200)
    # Ogni metà della texture conserva un bordo di abbondanza per i livelli mip.
    mesh = obj.data
    uv = mesh.uv_layers.active
    for polygon in mesh.polygons:
        if mesh.materials[polygon.material_index].name != "MI_Schermo":
            continue
        for index in polygon.loop_indices:
            p = mesh.vertices[mesh.loops[index].vertex_index].co
            side = 1 if p.x>0 else -1
            uv.data[index].uv = (.5+side*.25+(p.x-.4*side)/1.125, .5+(p.z-.01)/.731)
    return obj


if __name__ == "__main__":
    export_static(__file__, build)
