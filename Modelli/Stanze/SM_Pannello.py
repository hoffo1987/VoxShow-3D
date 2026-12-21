"""Assorbitore della regia. Fronte verso −Y. Origine al centro del bordo inferiore."""

import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

from cassetta_acustica import (FABRIC, FELT, WOOD, INK, BRASS, LIGHT, TWILL, THREAD,
                               CORE, MARK, chassis, rear, core, plate)
from comune import export_model
from profilo_acustico import slats, head, rail, lens, wiring
from regia import FINISHES, Rack
from trapuntatura import skin, sewing


COATS = {
    **FINISHES,
    FABRIC: ((.062,.124,.154),.87,0.),
    WOOD: ((.268,.109,.051),.59,0.),
    BRASS: ((.53,.245,.069),.39,.64),
    FELT: ((.038,.037,.042),.875,0.),
    LIGHT: ((1.,.94,.828),.287,0.),
    INK: ((.046,.058,.068),.439,.771),
    CORE: ((.677,.566,.435),.913,0.),
    TWILL: ((.029,.056,.069),.84,0.),
    THREAD: ((.573,.311,.114),.682,0.),
    MARK: ((1.,1.,1.),.67,0.),
}
PARTS = (chassis,rear,core,skin,sewing,slats,head,rail,lens,wiring)


class Panel(Rack):
    def __init__(self):
        super().__init__()
        self.staves = []
        self.labels = []

    def label(self,x,y,z,w,h,reverse):
        start = len(self.vertices)
        plate(self,MARK,x,y,z,w,h,.064,.136,.021)
        self.labels.append((range(start,len(self.vertices)),x,z,w,h,reverse))

    def mapped(self,name):
        obj = self.coat(name,COATS,142000)
        mesh = obj.data
        uv = mesh.uv_layers.active.data
        first,us,vs = self.cover
        width = len(us)-1
        for f in mesh.polygons:
            slot = mesh.materials[f.material_index].name
            if slot==FABRIC and f.index<first+width*(len(vs)-1):
                # La V è in frazioni di 24 cm, compensata dalla tinta di regia.
                row,col = divmod(f.index-first,width)
                for k,loop in enumerate(f.loop_indices):
                    uv[loop].uv = (us[col+int(k in (1,2))],vs[row+int(k>1)])
                continue
            axis = max(range(3),key=lambda k:abs(f.normal[k]))
            for loop in f.loop_indices:
                idx = mesh.loops[loop].vertex_index
                x,y,z = [100*t for t in mesh.vertices[idx].co]
                if slot==MARK:
                    for region,cx,cz,w,h,reverse in self.labels:
                        if idx in region:
                            u = .5+(x-cx)*(-1 if reverse else 1)/w
                            v = .25+.5*reverse+.5*(z-cz)/h
                            uv[loop].uv = u,v
                            break
                elif slot==WOOD:
                    # La fibra del noce segue il bordo delle doghe.
                    # Il traverso ha una vena orizzontale separata.
                    for region,cx,offset,horizontal in self.staves:
                        if idx not in region:
                            continue
                        if horizontal:
                            u,v = (x if axis!=0 else y)/149.,(z if axis!=2 else y)/74.
                        else:
                            u,v = (z if axis!=2 else y)/100.,(x-cx if axis!=0 else y)/100.
                        uv[loop].uv = u+offset,v+offset
                        break
                elif slot in (CORE,TWILL,THREAD):
                    uv[loop].uv *= 7.151 if slot==CORE else 16.9
                elif slot not in (LIGHT,BRASS,FABRIC,FELT,INK):
                    uv[loop].uv *= 4.65
        return obj


def build(name,sections=None):
    m = Panel()
    for part in PARTS:
        start = len(m.vertices)
        part(m)
        if sections is not None:
            sections[part.__name__] = range(start,len(m.vertices))
    return m.mapped(name)


def assemble(name,fabric_folder):
    from banco_ottico import generate
    from finiture_pannello import finish
    generate(fabric_folder,False)
    finish(fabric_folder)
    return build(name)


if __name__=="__main__":
    export_model(__file__,assemble,with_textures=True)
