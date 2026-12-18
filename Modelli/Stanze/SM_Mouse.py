"""Mouse da montaggio senza filo. La presa di ricarica guarda il computer."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import export_model
from puntatore import controls, housing, sole
from terminale import Terminal, generate


def build(name, fabric_folder=None):
    if fabric_folder:
        generate(fabric_folder,"mouse")
    m = Terminal()
    housing(m)
    shell_end = len(m.vertices)
    controls(m)
    sole(m)
    # Si conservano l'origine della presa e il volume fisico del mouse del 014.
    for v in m.vertices:
        v.x += .103
        v.y += .037
    m.collision((.103, .037, 2.03), (6.28, 10.77, 4.06))
    obj = m.complete(name, 330000)
    # Sviluppo continuo delle due palette e del dorso. Una proiezione per
    # faccia cambia bruscamente direzione sulla spalla curva del mouse.
    from regia import TEAL, PAPER
    data = obj.data
    uv = data.uv_layers.active.data
    slots = {data.materials.find(t) for t in (TEAL,PAPER)}
    for poly in data.polygons:
        if poly.material_index not in slots or poly.vertices[0] >= shell_end:
            continue
        for i in poly.loop_indices:
            x,y,z = data.vertices[data.loops[i].vertex_index].co
            scale = 5.85*(1+12.6*(.0422-z))
            uv[i].uv = (.48+(x-.00103)*scale,.55+(y+.011)*scale)
    return obj


if __name__ == "__main__":
    export_model(__file__, build, with_textures=True)
