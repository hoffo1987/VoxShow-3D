"""Finiture e sviluppo delle superfici del rack. Quote geometriche in cm."""

from math import dist, tau

import bpy
from comune import Model, material
from leggio import SURFACES

STEEL, DARK, RUBBER = "MI_Cromo", "MI_Ghisa", "MI_Gomma"
WOOD, GOLD, PAPER = "MI_NoceLeggio", "MI_Tornito", "MI_Tampografia"
TEAL, COPPER = "MI_SmaltoPetrolio", "MI_LaccaRame"
BLUE, AMBER, RED = "MI_LED", "MI_Opale", "MI_InOnda"
CORD_BLACK, CORD_TEAL, CORD_OCHRE = "MI_CavoGrafite", "MI_CavoVerde", "MI_CavoOcra"
PRINT, GAUGE = "MI_Serigrafia", "MI_Quadrante"
FRONT = (90,0,0)

FINISHES = {
    **SURFACES,
    CORD_BLACK: ((.019,.022,.025),.56,0.),
    CORD_TEAL: ((.014,.193,.18),.51,0.),
    CORD_OCHRE: ((.795,.266,.047),.51,0.),
    PRINT: ((1.,1.,1.),.368,.265),
    GAUGE: ((1.,1.,1.),.505,.015)
}


class Rack(Model):
    def __init__(self):
        super().__init__()
        self.looms = []

    def tube(self, slot, path, sides=10, *, smooth=True):
        if slot in (CORD_BLACK,CORD_TEAL,CORD_OCHRE):
            path=list(path)
            lengths=[0.]
            for a,b in zip(path,path[1:]):
                lengths.append(lengths[-1]+dist(a[:3],b[:3])/(tau*.5*(a[3]+b[3])))
            self.looms.append((len(self.faces),sides,lengths))
        super().tube(slot,path,sides,smooth=smooth)

    def coat(self,name,finishes,limit):
        for slot in set(s for s,_ in self.surface):
            if slot in finishes and slot not in bpy.data.materials:
                tint,rough,metal = finishes[slot]
                mat = material("MI_Avorio").copy()
                mat.name = slot
                mat.diffuse_color,mat.roughness,mat.metallic = (*tint,1.),rough,metal
                bs = mat.node_tree.nodes.get("Principled BSDF")
                for key,val in (('Base Color',mat.diffuse_color),('Roughness',rough),('Metallic',metal)):
                    bs.inputs[key].default_value=val
        return self.finish(name,limit)

    def complete(self,name):
        obj=self.coat(name,FINISHES,925000)
        data=obj.data
        uv=data.uv_layers.active.data
        wood,ink,dial=[data.materials.find(t) for t in (WOOD,PRINT,GAUGE)]
        for face in data.polygons:
            slot=face.material_index
            if slot not in (wood,ink,dial):
                for i in face.loop_indices:
                    uv[i].uv *= 4.65
                continue
            # Fianchi a vena verticale. Sui raccordi si sviluppa una parte
            # della costa per non stirare le fibre sugli spigoli.
            cx,cy,cz=face.center
            for i in face.loop_indices:
                x,y,z=data.vertices[data.loops[i].vertex_index].co
                if slot==wood:
                    if .10<cz<1.16 and abs(cx)>.258:
                        u,v=(z-.018)/1.246,.5+(y-.02+.78*(abs(x)-.306))/.69
                        if x<0:
                            u,v=1-u,.998-v
                    else:
                        u=.495+(x+.19*(z%1.10-.09))/.707
                        v=.51+(y-.02+.55*((z-1.20) if z>1 else (z-.1)))/.631
                        if z<1:
                            u=1-u
                elif slot==ink:
                    u,v=.5+x/.512,(z-.09)/1.08
                elif cy>0:
                    u,v=.5-(x-.126)/.138,1-(827-(z-.19)*4583)/1024
                else:
                    ox=.06034 if cx>0 else -.06034
                    oz=.4957 if cz>.42 else .3557
                    u,v=.5+(x-ox)/.1024,1-(333-(z-oz)*10000)/1024
                uv[i].uv=(u,v)
        self.map_looms(data,uv)
        return obj

    def map_looms(self,data,uv):
        for start,count,length in self.looms:
            for j,(a,b) in enumerate(zip(length,length[1:])):
                for k in range(count):
                    poly=data.polygons[start+j*count+k]
                    for i,p in zip(poly.loop_indices,((k/count,a),((k+1)/count,a),((k+1)/count,b),(k/count,b))):
                        uv[i].uv=p
