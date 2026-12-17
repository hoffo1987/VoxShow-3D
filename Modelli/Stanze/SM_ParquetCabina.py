"""Spina italiana della cabina. Taglio delle doghe e quota dello sbarco in cm."""
import sys
from pathlib import Path
from math import hypot, sqrt
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static

oak, walnut, brass = "MI_Legno", "MI_Noce", "MI_Ottone"
iron, black, steel = "MI_Metallo", "MI_Tela", "MI_Alluminio"


def crop(points, bounds):
    # Quattro semipiani. Si conservano anche i listelli triangolari di chiusura.
    for i,edge,sign in bounds:
        if not points:
            break
        kept = []
        prev = points[-1]
        for p in points:
            inside = (p[i]-edge)*sign >= 0
            if inside != ((prev[i]-edge)*sign >= 0):
                t = (edge-prev[i])/(p[i]-prev[i])
                kept.append(tuple(a+t*(b-a) for a,b in zip(prev,p)))
            if inside:
                kept.append(p)
            prev = p
        points = kept
    return points


def build(name):
    m = Model()
    rng = Random(3535)
    cuts = {}
    bounds = [(0,-280.19,1),(0,128.22,-1),(1,-328.71,1),(1,328.71,-1)]
    # Il letto scuro rimane appena visibile nei giunti. Il lato del vano
    # termina sotto il parapetto, senza mai coprire il vuoto della scala.
    m.box(black,(-72,0,-.55),(455.95,699.88,1.18))
    c = sqrt(.5)
    def board(u,v,w,h):
        def corner(a,b):
            return (-76.63+(u+a-v-b)*c,(u+a+v+b)*c+2.67)
        ring = crop([corner(.048,.048),corner(w-.048,.048),
                     corner(w-.048,h-.048),corner(.048,h-.048)], bounds)
        if len(ring)<3:
            return
        edges = [(q[0]-p[0],q[1]-p[1]) for p,q in zip(ring,ring[1:]+ring[:1])]
        shortest = min(hypot(a,b) for a,b in edges)
        if shortest < .01:
            return
        # Un bisello segue ogni taglio anche sul perimetro.
        normals = [(-b/hypot(a,b),a/hypot(a,b)) for a,b in edges]
        def level(z,inset):
            points = []
            for k,(x,y) in enumerate(ring):
                a,b = normals[k-1]
                u,v = normals[k]
                d = min(inset,shortest*.17)/(1+a*u+b*v)
                points.append((x+d*(a+u),y+d*(b+v),z))
            return points
        mat = oak if rng.random()<.77 else walnut
        first = len(m.faces)
        m.loft(mat,[level(-.42,0),level(.14,0),level(.237,.076)],False)
        basis = (c,c) if w>h else (-c,c)
        if rng.random()<.5:
            basis = (-basis[0],-basis[1])
        frame = (*basis,rng.random(),rng.random())
        for k in range(first,len(m.faces)):
            cuts[k] = frame
    unit = 13.42
    for i in range(-14,15):
        for j in range(-5,5):
            u,v = (5*j+i)*unit,(5*j-i)*unit
            board(u,v,5*unit,unit)
            board(u+5*unit,v,unit,5*unit)

    def edging(slot,x,y,width,depth,top=.235):
        m.box(slot,(x,y,top-.4),(width,depth,.8),.16,.061,1)
    for x,w in [(-290.12,19.58),(142.18,27.56)]:
        for i in range(6):
            edging(walnut,x,(i-2.5)*116.66,w,116.54)
        for k,slot in ((2,iron),(3.25,brass),(4.5,iron)):
            edging(slot,x+(w/2-k)*(1 if x<0 else -1),0,.87,699.3,.28)
    for sign in (-1,1):
        for i in range(4):
            edging(walnut,-229.13+i*102.1,sign*339.39,102,20.98)
        edging(iron,-76,sign*332.45,408.43,3.54,.268)
        edging(brass,-76,sign*332.45,408.34,.78,.307)
        for i in range(7):
            edging(oak if i%3 else walnut,227.97,sign*(247.89+15.7*i),143.86,15.58)
    # Soglia metallica a strisce per l'accesso dal corridoio.
    edging(iron,-295,0,9.78,109,.34)
    for i in (-1,0,1):
        edging(steel,-295+2.82*i,0,1.2,107,.396)
    # Piastra tecnica del proiettore. Aggancio a pavimento a quattro angoli,
    # viti incassate e due prese per il sollevamento del fondo.
    for mat,w,d,z,r in [(black,139,112,.35,18),(iron,137,110,.48,17),
                        (brass,132,105,.53,15),(black,130.75,103.75,.59,14.4)]:
        m.box(mat,(-13,-10,z-.295),(w,d,.59),r,.08,9)
    for sx in (-1,1):
        for sy in (-1,1):
            x,y = -13+sx*56,-10+sy*42
            m.collar(steel,(x,y,.61),(0,0,1),2.02,1.53,.21,24)
            m.rod(iron,(x,y,.54),(x,y,.74),1.38,16)
            m.rod(black,(x,y,.68),(x,y,.77),.65,6)
        for k in range(-3,4):
            m.box(iron,(-13+sx*58.3+k*.86,-10,.585),(.49,52,.16),.21,.04)
    m.collision((-70,0,-.3),(425,675,.4))
    obj = m.finish(name,45000)
    mesh = obj.data
    uv = mesh.uv_layers.active.data
    for index,(a,b,du,dv) in cuts.items():
        face = mesh.polygons[index]
        if face.normal.z < .25:
            continue
        for loop in face.loop_indices:
            p = mesh.vertices[mesh.loops[loop].vertex_index].co
            uv[loop].uv = (a*p.x+b*p.y+du,a*p.y-b*p.x+dv)
    return obj


if __name__ == "__main__":
    export_static(__file__,build)
