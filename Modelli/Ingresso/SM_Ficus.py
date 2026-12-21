"""088 · Inventario e totali prima della voce singola, fotografie e brief prima della
modellazione. Blender sempre via MCP, qualità da primo piano per tutte le parti.
Unreal e partita soltanto alla fine del foyer su richiesta esplicita.

Ficus del foyer. Quote in centimetri, perno a pavimento, una maglia statica e un UCX.
Vedi docs/arte/088-ficus-foyer.md e Modelli/ficus_foyer_blender.py per i controlli.
"""
import importlib.util
from math import cos, exp, hypot, pi, radians, sin, tau
from pathlib import Path
from random import Random
import sys

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(HERE), str(HERE / "Personaggi")]
from comune import Model, export_static
from chiome import Crown

CLAY, GOLD, WOOD = "MI_Argilla", "MI_Ottone", "MI_Noce"
COLORS = dict(bark="MI_Corteccia", scar="MI_Corteccia", stipule="MI_Sepalo", petiole="MI_Stelo",
              jade="MI_Foglia", forest="MI_Lamina", wine="MI_Lamina", copper="MI_Germoglio",
              reverse="MI_Foglia")


def species():
    # Una copia privata dei costruttori anatomici 076. Nessun cambiamento
    # al modulo, alle mappe o alla pianta degli studi aperta in Blender.
    spec = importlib.util.spec_from_file_location('elastic088', HERE / "ficus.py")
    herb = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(herb)

    # La chioma si divide prima in due palchi opposti, poi in un terzo
    # proteso in avanti. Leggera torsione del tronco verso il portone.
    def axis(k, z):
        if not k:
            t = z-32.8
            return np.array((-2.89*sin(.082*t)+.96*sin(.129*t),
                             .062*t - .97*sin(.113*t), z))
        bottom = (0, 63, 49, 55)[k]
        t = (z-bottom)/(0, 75, 73, 41)[k]
        a = axis(0, bottom)
        dx, dy = ((0, 0), (-17.9, 2.92), (20.36, 1.77), (-1.84, -19.4))[k]
        return a + np.array((dx*(1-exp(-4.3*t)) + 1.36*sin(10*t+k)-1.36*sin(k),
                             dy*(1-exp(-4.6*t)) + .92*sin(12*t), z-bottom))

    herb._axis = axis
    # I palchi spogli in basso conservano gli anelli e le cicatrici.
    bare = (3, 1, 1, 1)
    herb.LEADERS = tuple((stops+nodes[:i], nodes[i:])
                         for (stops,nodes),i in zip(herb.LEADERS,bare))
    herb.BLADES = tuple(row[i:] for row,i in zip(herb.BLADES,bare))
    herb.ROOTS = ((14,11.9,4.7,1.08,-.316),(71,9.3,2.4,.74,.38),(131,12.6,4.5,1.21,-.51),
                  (191,9.7,3.8,.82,.427),(252,13.4,5.6,1.17,-.41),(307,10.,3.2,.93,.188))
    return herb


class Plant(Crown):
    """I nomi dei gusci e dei loro appoggi seguono gli indici nell'FBX."""
    def __init__(self, herb):
        super().__init__(herb)
        self.model = Model()
        self.parts = []

    def end(self, name, *seats):
        self.parts.append((name, len(self.model.vertices), list(seats)))

    def face(self, indices, kind, uvs, smooth=True):
        super().face(indices, kind, uvs, smooth)
        slot = COLORS[kind]
        if kind in ("jade","forest","wine","copper","reverse"):
            if max(abs(u-.5) for u, v in uvs) < .0141:
                slot = "MI_Costa"
        self.model.surface[-1] = (slot, smooth)

    def tube(self, kind, *args, **kwargs):
        super().tube(kind, *args, **kwargs)
        self.end(*self.next_tube)


# Rettifiche dopo il controllo delle distanze fra i palchi. Azimut,
# inclinazione, torsione e lunghezza della singola foglia in cm.
ADJUST = {
    (1,9):(27,0,0,-1.11), (1,1):(-51,10,24,-5), (3,0):(-5,5,0,-.21),
    (0,10):(18,18,0,-.74), (0,8):(24,24,0,-.98), (0,7):(-14,0,0,-.57),
    (0,3):(-20,0,0,-.82), (0,2):(45,-29,-1,-6), (0,0):(0,24,0,-.98),
    (2,1):(8,0,0,-.33), (2,8):(20,-20,0,-.82)
}


def blade(k, i, settings):
    angle,pitch,roll,length,span,sweep,sag = settings
    phi = i*3.1+k*.76
    a,p,r,s = ADJUST.get((k,i), (0,0,0,0))
    return (angle + 4*sin(phi)+a, pitch + 3.2*cos(.6*phi)+p, roll + 7*cos(phi)+r,
            length*(.947+.037*sin(i+k))+s, span*(.962+.048*cos(phi)), sweep, sag)


def bury(rings, factors):
    # Il primo taglio di una radice o di una guaina deve sparire sotto
    # la corteccia anche all'estremità più esterna del profilo.
    for j,factor in enumerate(factors):
        center=np.mean(rings[j],axis=0)
        rings[j]=[center+(p-center)*factor for p in rings[j]]


def plant(c, herb):
    # Le radici del modello anatomico sono espresse nella stessa base
    # del tronco. Ogni contrafforte riceve un nome prima della biforcazione.
    original = herb._loft
    def track_roots(c, rings, labels):
        bury(rings,(.61,.777,.894,.964))
        original(c, rings, labels)
        index = sum(name.startswith("root") for name,_,_ in c.parts)
        c.end(f"root{index}", "stem0", "soil")
        c.next_tube = (f"fork{index}", f"root{index}", "soil")

    herb._loft = track_roots
    herb._collar(c)
    herb._loft = original
    for k,(bare,nodes) in enumerate(herb.LEADERS):
        stem = f"stem{k}"
        def track_branch(c,rings,labels):
            if k:
                bury(rings,(.756,))
            original(c,rings,labels)
        herb._loft = track_branch
        herb._wood(c,k,bare+nodes)
        herb._loft = original
        c.end(stem, "stem0" if k else "soil")
        for i,z in enumerate(bare):
            if k==0 and z in (49,55,63):
                continue  # La cicatrice sul ramo che ha emesso una branca è già la forcella.
            az = radians(76 if k==0 and i==0 else herb.BLADES[k][0][0]-137.5*(len(bare)-i))
            point,axis,tangent = herb._node(k,z,az)
            c.next_tube = (f"scar{k}.{i}",stem)
            c.tube("scar", [tuple(point+r*axis+h*tangent) for r,h in
                            ((-.28,-.24),(.028,-.045),(.115,.055),(.15,.12))],
                   [.39,.382,.314,.182],0,0.,sides=14)
        for i,settings in enumerate(herb.BLADES[k]):
            c.next_tube = (f"bud{k}.{i}",stem)
            herb._leaf(c,k,i,1,blade(k,i,settings))
            c.end(f"leaf{k}.{i}",stem)

        def track_tip(c, rings, labels):
            if c.parts[-1][0] != f"tip{k}":
                bury(rings,(.573,.911))
            original(c,rings,labels)
            if c.parts[-1][0] == f"tip{k}":
                c.end(f"lip{k}",f"tip{k}")
            else:
                c.end(f"tip{k}",stem)

        herb._loft = track_tip
        herb._spire(c,k,nodes[-1]-.12,radians((205,299,58,224)[k]),(16.8,13.3,10.2,12.3)[k])
        herb._loft = original

    # Accordare la quota del colletto al bacino e raccorciare gli internodi
    # della chioma. Lo stesso raccordo vale su tutti i vertici.
    points = np.array(c.model.vertices,dtype=float)
    points[:,2] = 47.32 + .967*(points[:,2]-32.8)
    c.model.vertices[:] = map(Vector,points)

def rings(profile, sides):
    return [[(r*cos(tau*j/sides),r*sin(tau*j/sides),z) for j in range(sides)]
            for z,r in profile]


def turned(c, name, seat, slot, profile, closed=False, sides=160):
    c.model.loft(slot, rings(profile,sides), closed=closed)
    c.end(name, *([seat] if seat else []))


def band(c, name, seat, z, r, h):
    # Lati piani dietro il filo arrotondato. Presa di 0,7 mm per lato.
    half = h/2
    turned(c,name,seat,GOLD,[(z-half,r-.07),(z-half,r+.075),(z-half+.023,r+.13),
                              (z-half+.056,r+.154),(z-half+.089,r+.164),
                              (z+half-.089,r+.164),(z+half-.056,r+.154),(z+half-.023,r+.13),
                              (z+half,r+.075),(z+half,r-.07)],True)


def diamonds(c):
    # Sagome a vertici raccordati. Gli spigoli rimangono concentrici
    # alla pancia del vaso anche fra una punta e l'altra.
    for i in range(24):
        theta = i*tau/24
        for sign in (-1,1):
            slot = "MI_Ceramica" if i%3 or sign<0 else "MI_Smalto"
            rows = []
            for r,scale in ((24.59,.961),(24.75,.986),(24.82,.979),(24.882,.963),
                            (24.914,.947),(24.934,.896),(24.962,.72),(24.982,.43),(24.988,.16)):
                corners = [(-2.992,1.079),(0,-2.158),(2.992,1.079)]
                if sign < 0:
                    corners.reverse()
                ring = []
                for j,(u,v) in enumerate(corners):
                    left, right = corners[j-1],corners[(j+1)%3]
                    for s in (0.,.25,.5,.75,1.):
                        x,y = [(1-.075*((1-s)**2+s*s))*center+.075*((1-s)**2*a+s*s*b)
                               for a,b,center in zip(left,right,(u,v))]
                        t = theta+x*scale/24.7
                        z = 29.45 + sign*(2.371+y*scale)
                        ring.append((r*cos(t),r*sin(t),z))
                    # Suddividere anche i lati per evitare corde che
                    # attraversino la terracotta.
                    for s in (.224,.349,.5,.651,.776):
                        x,y = [a+s*(b-a) for a,b in zip((u,v),right)]
                        t = theta+x*scale/24.7
                        z = 29.45 + sign*(2.371+y*scale)
                        ring.append((r*cos(t),r*sin(t),z))
                rows.append(ring)
            c.model.loft(slot,rows)
            c.end(f"tile{i:02d}{'a' if sign>0 else 'b'}","jar")


def vessel(c):
    turned(c,"felt",None,"MI_Tela",
           [(0,15.4),(0,17.4),(.022,17.48),(.056,17.5),(.18,17.5),
            (.21,17.45),(.21,15.38),(.188,15.32),(.042,15.32)],True)
    # Sotto il piede di noce una lieve concavità centrale.
    turned(c,"plinth","felt",WOOD,[
        (.48,13.55),(.476,13.71),(.442,13.84),(.298,14.07),(.234,14.24),(.21,14.47),
        (.21,18.19),(.24,18.33),(.33,18.53),(.44,18.67),(.49,18.68),(.568,18.5),(.64,18.54),
        (.73,18.87),(.98,19.36),(1.17,19.55),(1.36,19.65),(1.47,19.69),(2.6,19.69),
        (2.68,19.66),(2.87,19.55),(3.10,19.13),(3.29,18.52),(3.42,18.39),
        (3.57,18.39),(3.68,18.47),(3.81,18.76),(3.98,18.81),(4.15,18.74),
        (4.39,18.14),(4.54,17.89),(4.68,17.83),(4.88,17.8),(4.97,17.76),
        (5.04,17.61),(5.08,17.43)])
    band(c,"inlay","plinth",2.02,19.69,.99)
    # Sezione continua dalla battuta inferiore al fondo interno. Parete
    # reale sotto il risvolto. Le due cerchiature delimitano gli smalti.
    turned(c,"jar","plinth",CLAY,[
        (5.08,16.58),(5.115,16.78),(5.22,16.92),(5.36,17.01),(5.53,17.06),
        (5.72,17.08),(5.91,17.18),(6.03,17.35),(6.21,17.76),(6.56,18.35),
        (6.87,18.76),(7.5,19.47),(8.44,20.18),(9.7,20.93),(11.3,21.73),
        (13,22.42),(15.1,23.01),(18,23.69),(20.3,24.11),(22.5,24.46),
        (23.97,24.62),(24.42,24.64),(24.53,24.59),(24.6,24.52),(24.68,24.59),
        (24.77,24.68),(25.07,24.7),(33.87,24.7),(34.08,24.68),(34.19,24.61),
        (34.26,24.52),(34.34,24.58),(34.47,24.65),(35.38,24.59),
        (37.21,24.31),(38.84,23.88),(40.2,23.36),(41.1,22.93),(42.2,22.29),
        (43,21.64),(43.73,20.84),(44.46,19.81),(44.96,19.03),(45.22,18.76),
        (45.54,18.54),(45.78,18.43),(45.94,18.42),(46.11,18.47),
        (46.24,18.58),(46.56,19.16),(46.79,19.47),(47.01,19.63),(47.34,19.73),
        (47.63,19.75),(48.36,19.75),(48.57,19.71),(48.74,19.62),
        (48.89,19.45),(48.97,19.24),(49,19.04),(49,18.11),(48.97,17.89),
        (48.88,17.68),(48.69,17.47),(48.41,17.29),(48.07,17.21),
        (47.72,17.2),(45.61,17.2),(44.71,17.58),(44.13,18.09),(42.2,20.36),
        (40.19,21.69),(37.01,22.88),(34,23.18),(25,23.18),(22.95,23.01),
        (19.8,22.55),(17.36,22.03),(14.05,21.21),(11.94,20.41),
        (10.03,19.23),(8.99,18.17),(8.36,17.35),(8.14,16.54),(8.09,15.91)])
    band(c,"lower","jar",25.5,24.7,.405)
    band(c,"upper","jar",33.4,24.7,.405)
    band(c,"rim","jar",48.,19.75,.498)
    diamonds(c)

def soil(c):
    rng = Random(8807)
    m = c.model
    length = len(m.faces)
    root_mesh = BVHTree.FromPolygons(m.vertices,m.faces)
    # Parete in presa con il bordo interno per 0,7 mm. Terriccio
    # a cuvetta, più alto al centro. Anche il fondo ha un appoggio.
    sides = 112
    courses = rings([(8.09,15.77),(8.44,16.56),(44.,17.25),(45.64,17.27)],sides)
    for k in range(41,-1,-1):
        radius = .201+k*(17.27-.201)/41
        row = []
        for j in range(sides):
            theta = tau*j/sides
            d = min(1.,k/6)
            r = radius + (d*rng.uniform(-.083,.083) if k<41 else 0)
            x,y = r*cos(theta),r*sin(theta)
            h = 47.31 - .616*(r/17.27)**2
            h += d*(.097*sin(1.7*x-.32*y)+.084*sin(1.54*y+x)+rng.uniform(-.094,.094))
            row.append((x,y,h))
        courses.append(row)
    m.loft("MI_Terra",courses)
    # La diagonale di ogni zolla è anche quella triangolata per l'FBX.
    # Appoggiare le scaglie sulla stessa superficie esatta.
    quads=m.faces[length:-2]
    caps=m.faces[-2:]
    m.faces[length:]=[t for a,b,u,v in quads for t in ((a,b,u),(a,u,v))]+caps
    m.surface[length:]=[("MI_Terra",True)]*(2*len(quads))+[("MI_Terra",False)]*2
    ground = BVHTree.FromPolygons(m.vertices,m.faces[length:])
    c.end("soil","jar")

    # Il raggio di esclusione circoscrive l'intero frammento. Si parte
    # dalle scaglie grandi per riempire poi gli interstizi di torba fine.
    chips = []
    for slot,count,low,high,taper,height in (
            ("MI_FibraSecca",108,.432,.954,.56,.297),
            ("MI_Torba",229,.243,.54,.8,.58),
            ("MI_Avorio",117,.137,.318,.807,.61),
            ("MI_Torba",950,.072,.237,.84,.661)):
        made = 0
        for trial in range(14000):
            if made >= count:
                break
            a = tau*rng.random()
            r = (16.98-high)*rng.random()**.5
            x,y = r*cos(a),r*sin(a)
            size = rng.uniform(low,high)
            radius = size*1.065
            if any((u-x)**2+(v-y)**2 < (radius+q)**2 for u,v,q in chips):
                continue
            p = ground.ray_cast((x,y,49.8),(0,0,-1))[0]
            if root_mesh.find_nearest(p, radius*1.23+.067)[0] is not None:
                continue
            phi = rng.uniform(0,tau)
            base = rng.uniform(.234,.463)*size*height
            normal = Vector((0,0,1))
            long = Vector((cos(phi),sin(phi),0))
            short = normal.cross(long)
            n = 8 if slot=="MI_FibraSecca" else 7
            rim = []
            for i in range(n):
                theta = tau*(i+rng.uniform(-.172,.172))/n
                rim.append(size*rng.uniform(.661,1.059)*(long*cos(theta)+short*taper*sin(theta)))
            shape = []
            for t,depth in ((.73,-1.2),(1.,.049),(.66,1.)):
                shape.append([p+v*t*rng.uniform(.822,1.)+normal*(base+size*height*depth*rng.uniform(.762,1.28))
                              for v in rim])
            start = len(m.faces)
            m.loft(slot,shape,False)
            # Scaglie striate sul fianco e più scure sotto.
            if slot=="MI_FibraSecca":
                for i in (0,1,7,10,11,12):
                    m.surface[start+i] = ("MI_Torba" if i<8 else "MI_Terra",False)
            c.end(f"chip{len(chips):04d}","soil")
            chips.append((x,y,radius))
            made += 1
        assert made==count,(slot,made)


def build(name, parts=None):
    herb = species()
    c = Plant(herb)
    plant(c,herb)
    soil(c)
    vessel(c)
    if parts is not None:
        parts.extend(c.parts)
    hull = Model()
    hull.loft(CLAY,rings([(0,19.5),(19,24),(25,24.8),(34,24.8),(41,23),(49,19.6)],18))
    hull.finish(f"UCX_{name}_00",236).data.materials.clear()
    obj = c.model.finish(name,335000)
    coords = np.empty(2*len(obj.data.loops),dtype=np.float32)
    uv = obj.data.uv_layers.active
    uv.data.foreach_get("uv",coords)
    coords[:2*len(c.uvs)] = np.asarray(c.uvs,np.float32).reshape(-1)
    uv.data.foreach_set("uv",coords)
    return obj


if __name__ == "__main__":
    export_static(__file__,build)
    # Anche una ricostruzione dalla sola sorgente deve disporre dell'atlante
    # della voce 088. Le mappe di questa specie negli studi hanno altri colori.
    import runpy
    runpy.run_path(str(HERE / "ficus_foyer_blender.py"))["maps"]()
