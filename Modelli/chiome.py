"""Chiome degli studi. Un atlante PBR per specie e vasi comuni o dedicati."""
from importlib import import_module
from math import cos, sin, tau
from numbers import Real
from pathlib import Path
import sys

import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comune import Model
from Stanze.SM_Pianta import GREEN, flex_uv
from superfici import field, write
from vaso import IVORY, pot, pot_uv

SIZE = 2048
PAD = 10
SPECIES = ("Sansevieria", "Monstera", "Ficus", "Palma")
OWN_POTS = {"Ficus", "Sansevieria", "Monstera"}


def atlas(folder, name, species):
    pixels = np.zeros((5, SIZE, SIZE), dtype=np.float32)
    used = np.zeros((SIZE,SIZE), dtype=bool)
    for i, (kind, (x,y,w,h)) in enumerate(species.FIELDS.items()):
        if min(x,y)<0 or min(w,h)<=2*PAD or x+w>SIZE or y+h>SIZE or used[y:y+h,x:x+w].any():
            raise ValueError(f"{name}, rettangolo non valido per {kind}")
        used[y:y+h,x:x+w] = True
        u,v,noise = field(w,h,7500+100*SPECIES.index(name)+i)
        u = np.clip((u*w-PAD)/(w-2*PAD),0,1)
        v = np.clip((v*h-PAD)/(h-2*PAD),0,1)
        rgb,height,rough = species.paint(kind,u,v,noise)
        for layer, channel in zip(pixels, (*rgb,height,128/255+(rough-.48)/.55)):
            if not np.all(np.isfinite(channel)):
                raise ValueError(f"{name}, valori non finiti per {kind}")
            layer[y:y+h,x:x+w] = channel
    write(folder,name,pixels[:3],pixels[3],pixels[4],wrap=False)


class Crown:
    def __init__(self, species):
        self.model = Model()
        self.regions = species.FIELDS
        self.roots = []
        self.flex = []
        self.uvs = []

    def root(self, x, y, radius):
        if x*x+y*y > 15**2 or radius <= 0:
            raise ValueError(f"Colletto fuori dal vaso a {x}, {y}")
        self.roots.append((x,y,radius))

    def vertex(self, point, group, weight, t=0., side=0.):
        p = Vector(point)
        if not (0 <= group <= 18 and 0 <= weight <= 1.00001):
            raise ValueError(f"Getto {group}, peso {weight}")
        self.model.vertices.append(p)
        self.flex.append((group,weight if p.z>36 and group else 0.,t,side))
        return len(self.flex)-1

    def face(self, indices, kind, uvs, smooth=True):
        indices = tuple(indices)
        x,y,w,h = self.regions[kind]
        coords = [((x+PAD+(w-2*PAD)*u)/SIZE,(y+PAD+(h-2*PAD)*v)/SIZE) for u,v in uvs]
        if len(indices)!=len(coords) or len(set(indices))!=len(indices):
            raise ValueError(f"Angoli incoerenti per {kind}")
        self.uvs.extend(coords)
        self.model.face(indices,GREEN,smooth)

    def tube(self, kind, points, radii, group, weights, sides=10):
        """Trasporto parallelo del profilo lungo il fusto. UV con taglio longitudinale."""
        path = [Vector(p) for p in points]
        n = len(path)
        if isinstance(radii,Real):
            radii = [radii]*n
        if isinstance(weights,Real):
            weights = [weights]*n
        rings = []
        for j,p in enumerate(path):
            z = (path[min(n-1,j+1)]-path[max(0,j-1)]).normalized()
            if j==0:
                x = z.orthogonal().normalized()
            else:
                x = (x-z*z.dot(x)).normalized()
            y = z.cross(x)
            v = j/(n-1)
            ring = [self.vertex(p+(x*cos(i*tau/sides)+y*sin(i*tau/sides))*radii[j],
                                group,weights[j],v) for i in range(sides)]
            if j:
                last = rings[-1]
                for i in range(sides):
                    k = (i+1)%sides
                    u,a,b = i/sides,(i+1)/sides,(j-1)/(n-1)
                    self.face((last[i],last[k],ring[k],ring[i]),kind,((u,b),(a,b),(a,v),(u,v)))
            rings.append(ring)
        for j,cap in enumerate((rings[0][::-1],rings[-1])):
            self.face(cap,kind,[(.5+.14*cos(i*tau/sides),.1+.8*j+.06*sin(i*tau/sides))
                                for i in range(sides)],False)


def build(name, fabric_folder=None, *, materials=None):
    key = name.removeprefix("SM_Pianta")
    if key not in SPECIES:
        raise ValueError(name)
    species = import_module(key.lower())
    planter = import_module("vaso_"+key.lower()) if key in OWN_POTS else None
    if fabric_folder is not None:
        atlas(fabric_folder,key,species)
        if planter:
            planter.glaze_atlas(fabric_folder)
    c = Crown(species)
    species.grow(c)
    m = c.model
    count = sum(len(f)-2 for f in m.faces)
    if not c.roots or {i for i,w,_,_ in c.flex if w>.28} != set(range(1,19)):
        raise ValueError(f"{name}, mancano radici o gruppi mobili")
    # Il letto di terra segue le basi dei singoli fusti. Gres, terriccio e
    # detriti restano fuori dai gruppi di flessione della vegetazione.
    rings = (planter.pot if planter else pot)(m,c.roots)
    regions = [slot for slot,_ in m.surface]
    # In una scena MCP aperta i segnaposto possono essere usati da altri
    # arredi. Usare fin dall'inizio le due istanze locali alla nuova pianta.
    green, ivory = [mat.name for mat in materials] if materials else (GREEN, IVORY)
    m.surface = [(green if slot==GREEN else ivory,smooth) for slot,smooth in m.surface]
    obj = m.finish(name,310000)
    data = obj.data
    if not materials:
        data.materials[GREEN].name = "MI_"+key
        data.materials[IVORY].name = "MI_Gres"+key if planter else "MI_Gres"
    layer = data.uv_layers.active.data
    coords = np.empty(len(layer)*2,dtype=np.float32)
    layer.foreach_get("uv",coords)
    coords[:2*len(c.uvs)] = np.asarray(c.uvs,dtype=np.float32).ravel()
    layer.foreach_set("uv",coords)
    pot_uv(data,rings,regions)
    flex_uv(data,c.flex)
    data.transform(Matrix.Diagonal((1,-1,1,1)))
    data.flip_normals()
    data.update()
    print(f"{name}: {count} triangoli della chioma, {len(data.loop_triangles)} totali, {len(c.roots)} colletti")
    return obj
