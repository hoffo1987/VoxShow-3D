"""Bobina mobile della regia. Asse Y a quota 16 cm, origine al suolo."""

import sys
from math import atan2, pi, tau
from pathlib import Path

import bpy
from mathutils import Matrix

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import export_model
from regia import FINISHES, Rack
from avvolgimento import winding, TAPE, LEADER
from flange import core, flange, ticket, ALLOY, CARD

COATS = {
    **FINISHES,
    ALLOY: ((1.,1.,1.),.348,.79),
    TAPE: ((1.,1.,1.),.432,.027),
    LEADER: ((1.,1.,1.),.486,0.),
    CARD: ((1.,1.,1.),.719,0.)
}


def complete(m,name):
    obj = m.coat(name,COATS,234000)
    data = obj.data
    uv = data.uv_layers.active.data
    metal,pack,paper,guide = [data.materials.find(t) for t in (ALLOY,TAPE,CARD,LEADER)]
    for face in data.polygons:
        slot = face.material_index
        if slot not in (metal,pack,paper,guide):
            for i in face.loop_indices:
                uv[i].uv *= 4.65
            continue
        cx,cy,cz = face.center
        side = 1 if cy<0 else -1
        for i in face.loop_indices:
            x,y,z = data.vertices[data.loops[i].vertex_index].co
            z -= .16
            if slot==metal:
                # La stampa si trova solo sul lato esterno. Fra le flange
                # resta l'alluminio nudo, prelevato al centro dell'atlante.
                width = .328 if side*face.normal.y<-.3 and abs(cy)>.014 else 1.064
                u,v = .5+side*x/width,.5+z/width
            elif slot==paper:
                u = .5+((side*x-.09966)-side*.0388)/.17
                v = .5+(.02059+z)/.085
            elif slot==guide:
                u,v = .5+(atan2(x,z)*.13504-.011)/.17,.5+(y-.0188)/.085
            elif abs(face.normal.y)>.52:
                u,v = .5+x/.28,.5+z/.28
            else:
                # La faccia larga del nastro usa la zona al centro dell'atlante
                # che rimane libera sotto il mozzo. La giunta è in basso.
                a = atan2(x,z)
                if cz<.16 and x*cx<0:
                    a += tau if cx>0 else -tau
                u,v = .5+.241*a/tau,.5+y*5.2
            uv[i].uv = (u,v)
    bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=.16,depth=.041)
    collider = bpy.context.object
    collider.name = f"UCX_{name}_00"
    collider.data.transform(Matrix.Translation((0,0,.16)) @ Matrix.Rotation(pi/2,4,'X'))
    return obj


def build(name,sections=None):
    m = Rack()
    for key,fn in (('core',core),('tape',winding),
                   ('front',lambda m:flange(m,1)),('back',lambda m:flange(m,-1)),
                   ('face',lambda m:ticket(m,1)),('reverse',lambda m:ticket(m,-1))):
        first = len(m.vertices)
        fn(m)
        if sections is not None:
            sections[key] = range(first,len(m.vertices))
    return complete(m,name)


def assemble(name,fabric_folder):
    from banco_ottico import generate
    from finiture_bobina import generate as finish
    generate(fabric_folder,False)
    finish(fabric_folder)
    return build(name)


if __name__=="__main__":
    export_model(__file__,assemble,with_textures=True)
