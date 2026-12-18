"""Isola acustica della regia. Origine sul piano di sospensione, quote in cm."""

from math import dist
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

from comune import export_model
from onda_acustica import cushion, seam, slats, surround, infill
from regia import FINISHES, Rack
from sospensione_nuvola import (INK, BRASS, FABRIC, LIGHT, FELT, WOOD, WALNUT,
                               LABEL, LINING, PIPING, LOOM, chassis, diffuser, feed, hangers)


COATS = {
    **FINISHES,
    WOOD: ((.248,.091,.046),.51,0.),
    WALNUT: ((.146,.059,.029),.58,0.),
    BRASS: ((.53,.245,.069),.39,.64),
    INK: ((.041,.051,.056),.428,.74),
    FELT: ((.038,.037,.042),.916,0.),
    FABRIC: ((.044,.078,.091),.871,0.),
    LIGHT: ((1.,.945,.84),.32,0.),
    LINING: ((.167,.139,.108),.868,0.),
    PIPING: ((.501,.229,.064),.651,0.),
    LOOM: ((1.,1.,1.),.49,0.),
    LABEL: ((1.,1.,1.),.58,0.),
}
PARTS = (chassis,hangers,diffuser,feed,surround,infill,cushion,seam,slats)


class Cloud(Rack):
    def __init__(self):
        super().__init__()
        self.staves = []
        self.labels = []
        self.mouldings = []

    def label(self,x,y,z,width,height,down):
        start = len(self.vertices)
        self.box(LABEL,(x,y,z),(width,height,.088),.204,.038,4)
        self.labels.append((range(start,len(self.vertices)),x,y,width,height,down))

    def tube(self,slot,path,sides=10,*,smooth=True):
        if slot==LOOM:
            lengths = [0.]
            for a,b in zip(path,path[1:]):
                lengths.append(lengths[-1]+dist(a[:3],b[:3]))
            self.cord = (len(self.faces),sides,lengths)
        super().tube(slot,path,sides,smooth=smooth)

    def complete_cloud(self,name):
        obj = self.coat(name,COATS,136000)
        mesh = obj.data
        uv = mesh.uv_layers.active.data
        for face in mesh.polygons:
            slot = mesh.materials[face.material_index].name
            if slot in (FABRIC,LIGHT,LOOM,BRASS,INK):
                continue
            axis = max(range(3),key=lambda j:abs(face.normal[j]))
            for loop in face.loop_indices:
                idx = mesh.loops[loop].vertex_index
                x,y,z = [100*v for v in mesh.vertices[idx].co]
                if slot==LABEL:
                    for region,cx,cy,w,h,down in self.labels:
                        if idx in region:
                            u = .5+(x-cx)/w
                            v = .25+(.5 if not down else 0)+(.5 if not down else -.5)*(y-cy)/h
                            uv[loop].uv = u,v
                            break
                elif slot in (WOOD,WALNUT):
                    for region,cx,offset in self.staves:
                        if idx in region:
                            # Le doghe corrono lungo Y. Ogni tavola ha la sua vena.
                            uv[loop].uv = ((y if axis!=1 else z)/100+offset,
                                           (x-cx if axis!=0 else z)/100+.491*offset)
                            break
                elif slot==FELT:
                    uv[loop].uv *= 1.24
                elif slot in (PIPING,LINING):
                    uv[loop].uv *= 7.663
                else:
                    uv[loop].uv *= 4.65
        for first,us,profile in self.mouldings:
            width = len(us)-1
            vs = [0.]
            for p,q in zip(profile,profile[1:]+profile[:1]):
                vs.append(vs[-1]+dist(p,q)/100.)
            for row in range(len(profile)):
                for col in range(width):
                    poly = mesh.polygons[first+row*width+col]
                    for k,loop in enumerate(poly.loop_indices):
                        uv[loop].uv = us[col+int(k in (1,2))],vs[row+int(k>1)]+.114
        first,n,vs = self.cord
        for row in range(len(vs)-1):
            for col in range(n):
                poly = mesh.polygons[first+row*n+col]
                for k,loop in enumerate(poly.loop_indices):
                    uv[loop].uv = (col+int(k in (1,2)))/n,vs[row+int(k>1)]/2.224
        return obj


def build(name,sections=None):
    m = Cloud()
    for part in PARTS:
        start = len(m.vertices)
        part(m)
        if sections is not None:
            sections[part.__name__] = range(start,len(m.vertices))
    return m.complete_cloud(name)


def assemble(name,fabric_folder):
    from banco_ottico import generate
    from finiture_nuvola import finish
    generate(fabric_folder,False)
    finish(fabric_folder)
    return build(name)


if __name__=="__main__":
    export_model(__file__,assemble,with_textures=True)
