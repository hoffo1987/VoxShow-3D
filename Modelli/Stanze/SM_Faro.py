"""Faro da binario. Il centro della presa è l'origine. Asse della testa a 21°."""

from math import atan2, cos, sin
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

from binario_faro import (adapter, cable, inclined, yoke, BRASS, INK, ALLOY, FELT,
                          CORD, DIAL, MARK, PAINT, PIVOT, TILT)
from comune import export_model
from regia import FINISHES, Rack
from testa_faro import LIGHT, MIRROR, mantle, radiator, reflector, shield


COATS = {
    **FINISHES,
    BRASS: ((.53,.245,.069),.39,.64),
    INK: ((.065,.065,.073),.39,.78),
    ALLOY: ((.51,.52,.55),.32,.94),
    FELT: ((.038,.037,.042),.852,0.),
    LIGHT: ((1.,.594,.29),.249,0.),
    PAINT: ((.012,.107,.116),.335,.29),
    MIRROR: ((.834,.825,.81),.129,.975),
    CORD: ((1.,1.,1.),.512,0.),
    MARK: ((1.,1.,1.),.412,.348),
    DIAL: ((1.,1.,1.),.445,.164)
}


def complete(m,name):
    obj = m.coat(name,COATS,106000)
    mesh = obj.data
    uv = mesh.uv_layers.active.data
    plate,dial,cord = [mesh.materials.find(t) for t in (MARK,DIAL,CORD)]
    for f in mesh.polygons:
        side = 1 if f.center.y>0 else -1
        for i in f.loop_indices:
            if f.material_index==plate:
                # Si riporta il cilindro in verticale, poi si misura l'angolo
                # sulla circonferenza. Due stampe distinte sui fianchi opposti.
                x,y,z = mesh.vertices[mesh.loops[i].vertex_index].co*100.
                y,z = y*cos(TILT)+(z-PIVOT)*sin(TILT),PIVOT+(z-PIVOT)*cos(TILT)-y*sin(TILT)
                angle = atan2(-x*side,y*side)
                u = (734+angle*6.561*168)/2048
                v = ((767 if side>0 else 262)+(z+16.169)*168)/1024
                uv[i].uv = (u,v)
            elif f.material_index==dial:
                x,y,z = mesh.vertices[mesh.loops[i].vertex_index].co*100.
                uv[i].uv = ((1756+(3.623-x)*176)/2048,(512+(y-.246)*176)/1024)
            elif f.material_index!=cord:
                uv[i].uv *= 4.65
    for first,lengths in m.weave:
        for j in range(len(lengths)-1):
            for i in range(14):
                face = mesh.polygons[first+j*14+i]
                for k,loop in enumerate(face.loop_indices):
                    uv[loop].uv = ((i+int(k in (1,2)))/14,lengths[j+int(k>1)]/1.528)
    return obj


class Lamp(Rack):
    def __init__(self):
        super().__init__()
        self.weave = []

    def tube(self,slot,path,sides=10,*,smooth=True):
        if slot==CORD:
            from math import dist
            lengths = [0.]
            for a,b in zip(path,path[1:]):
                lengths.append(lengths[-1]+dist(a[:3],b[:3]))
            self.weave.append((len(self.faces),lengths))
        super().tube(slot,path,sides,smooth=smooth)


def build(name,sections=None):
    m = Lamp()
    for key,fn in (('adapter',adapter),('yoke',yoke),('wire',cable),
                   ('radiator',radiator),('mantle',mantle),('glass',reflector),('shield',shield)):
        start = len(m.vertices)
        fn(m)
        section = range(start,len(m.vertices))
        if fn in (radiator,mantle,reflector,shield):
            for i in section:
                m.vertices[i] = inclined(m.vertices[i])
        if sections is not None:
            sections[key] = section
    return complete(m,name)


def assemble(name,fabric_folder):
    from banco_ottico import generate
    from finiture_faro import generate as finish
    generate(fabric_folder,False)
    finish(fabric_folder)
    return build(name)


if __name__=="__main__":
    export_model(__file__,assemble,with_textures=True)
