"""Insegna ON AIR da parete. L'uscita rossa mantiene il comando comune agli studi."""

import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

from cassa_spia import base, frame, lens, hinges, sides
from comune import export_model
from lettere_spia import GLASS, letters
from piastra_insegna import LABEL, PLATE, rear
from regia import FINISHES, RED, Rack


COATS = {
    **FINISHES,
    LABEL: ((1.,1.,1.),.401,.41),
    GLASS: ((.972,.896,.687),.27,0.),
    RED: ((1.,.022,.006),.26,0.)
}


def build(name,sections=None):
    m = Rack()
    for key,fn in (('case',base),('frame',frame),('lens',lens),('letters',letters),
                   ('sides',sides),('hinges',hinges),('mount',rear)):
        start = len(m.vertices)
        fn(m)
        if sections is not None:
            sections[key] = range(start,len(m.vertices))
    obj = m.coat(name,COATS,154000)
    mesh = obj.data
    plate,glass,red = [mesh.materials.find(t) for t in (LABEL,GLASS,RED)]
    ox,oz,w,h = PLATE
    uv = mesh.uv_layers.active.data
    for face in mesh.polygons:
        material = face.material_index
        for i in face.loop_indices:
            if material==plate:
                # Quando si guarda il retro la X cresce verso sinistra.
                x,y,z = mesh.vertices[mesh.loops[i].vertex_index].co
                uv[i].uv = (.5+(ox-x*100)/w,.5+(z*100-oz)/h)
            elif material==glass:
                uv[i].uv *= 8.
            elif material!=red:
                uv[i].uv *= 4.65
    return obj


def assemble(name,fabric_folder):
    from banco_ottico import generate
    from finiture_spia import generate as finish
    generate(fabric_folder,False)
    finish(fabric_folder)
    return build(name)


if __name__=="__main__":
    export_model(__file__,assemble,with_textures=True)
