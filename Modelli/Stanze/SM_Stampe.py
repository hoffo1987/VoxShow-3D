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
        # Cornice tagliata a 45°. Il listello interno sporge davanti
        # al cartoncino, con una gola in ombra fra il filetto e il noce.
        def rail(slot, section):
            rings = [[(x+sx*(33-d), y, sz*(41.5-d)) for d, y in section]
                     for sx, sz in ((1,-1), (1,1), (-1,1), (-1,-1))]
            m.loft(slot, rings, smooth=False, closed=True)

        rail("MI_Ottone", [(2.62,-1.36), (2.62,-2.05), (2.49,-2.19),
                           (2.02,-2.19), (1.84,-2.03), (1.84,-1.36)])
        rail("MI_Metallo", [(1.99,-1.34), (1.99,-1.93), (1.89,-2.02),
                            (.34,-2.02), (.04,-1.91), (.04,-1.34)])
        rail("MI_Noce", [(1.61,-1.73), (1.61,-2.04), (1.35,-2.3),
                         (1.19,-2.33), (.25,-2.33), (.03,-2.09), (.03,-1.34)])
        m.box("MI_Schermo",(x,-1.67,1),(55.5,.16,71.5))
        # Passepartout in cartoncino. Il bisello scende fino al foglio.
        # Il bordo inferiore rimane più ampio della fascia sopra la stampa.
        rings = []
        for sx, sz in ((-1,-1), (-1,1), (1,1), (1,-1)):
            rings.append([(x+sx*w, y, center+sz*h) for w,h,center,y in (
                (27.69,35.69,1,-1.63), (27.69,35.69,1,-1.76),
                (28.06,36.06,1,-1.99), (30.53,39.03,0,-1.99), (30.53,39.03,0,-1.55))])
        m.loft("MI_Avorio", rings[::-1], smooth=False, closed=True)
    obj = m.finish(name,3200)
    # Ogni metà della texture conserva un bordo di abbondanza per i livelli mip.
    mesh = obj.data
    uv = mesh.uv_layers.active
    for polygon in mesh.polygons:
        # Mantieni la proiezione del lato sui bordi, che in XZ non hanno area.
        if mesh.materials[polygon.material_index].name != "MI_Schermo" or abs(polygon.normal.y) <= .99:
            continue
        for index in polygon.loop_indices:
            p = mesh.vertices[mesh.loops[index].vertex_index].co
            side = 1 if p.x>0 else -1
            uv.data[index].uv = (.5+side*.25+(p.x-.4*side)/1.125, .5+(p.z-.01)/.731)
    return obj


if __name__ == "__main__":
    export_static(__file__, build)
