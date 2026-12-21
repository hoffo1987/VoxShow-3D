"""Poltroncina girevole della regia. Origine al suolo, seduta a 48 cm."""

import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import export_model
from regia import FINISHES, WOOD, Rack
from basamento_sedia import base, mechanism
from braccioli_sedia import arms
from schienale import bridge, slats
from selleria import seat, back, LEATHER, TRIM, THREAD

COATS = {
    **FINISHES,
    LEATHER: ((.009,.088,.103),.431,0.),
    TRIM: ((.008,.046,.054),.39,0.),
    THREAD: ((.665,.424,.185),.654,0.)
}


def complete(m,name):
    obj = m.coat(name,COATS,672000)
    data = obj.data
    uv = data.uv_layers.active.data
    wood,skin,border,thread = [data.materials.find(t) for t in (WOOD,LEATHER,TRIM,THREAD)]
    for face in data.polygons:
        slot = face.material_index
        if slot not in (wood,skin,border):
            for i in face.loop_indices:
                uv[i].uv *= 8.67 if slot==thread else 4.65
            continue
        cx,cy,cz = face.center
        for i in face.loop_indices:
            x,y,z = data.vertices[data.loops[i].vertex_index].co
            if slot==wood:
                # Vena longitudinale sui braccioli e verticale sui dorsi.
                if abs(cx)>.245 and cz>.58:
                    u,v = .51+(y-.011)/.383,.5+(abs(x)-.28+.524*(z-.63))/.167
                elif cz>.5:
                    u,v = (z-.492)/.446,.5+x/.471
                else:
                    u,v = .5+x/.562,.496+(y+.615*(z-.409))/.555
            elif abs(cx)>.246 and cz>.58:
                u,v = y*5.73,(abs(x)+(.653-z)*(abs(x)-.28)*17)*5.73
            elif cz>.5:
                u,v = x*5.73,(z+.161*y)*5.73
            else:
                # Sviluppare il risvolto insieme al piano evitando una cesura
                # di grana fra la parte piatta e il raggio esterno.
                d = max(.473-z,0)
                u,v = x*(1+3.066*d)*5.73,y*(1+3.066*d)*5.73
            uv[i].uv = (u,v)
    return obj


def build(name,sections=None):
    m = Rack()
    for part in (base,mechanism,seat,back,slats,bridge,arms):
        first = len(m.vertices)
        part(m)
        if sections is not None:
            sections[part.__name__] = range(first,len(m.vertices))
    m.collision((0,0,24),(50,49,48))
    m.collision((0,21,69),(48,9,42))
    return complete(m,name)


def assemble(name,fabric_folder):
    from banco_ottico import generate
    from pelle_sedia import grain
    generate(fabric_folder,False)
    grain(fabric_folder)
    return build(name)


if __name__=="__main__":
    export_model(__file__,assemble,with_textures=True)
