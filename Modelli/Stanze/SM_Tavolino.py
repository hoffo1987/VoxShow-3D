"""Tavolino ovale dello studio, piano a libro in quattro quarti. Quote in centimetri."""

import sys
from math import cos, sin, tau, pi, sqrt, hypot, radians, atan2
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_model, material
from ebanisteria import generate


WOOD, EBONY, MAPLE = "MI_Radica", "MI_Ebano", "MI_Acero"
BRASS, INK, FELT = "MI_Ottone", "MI_Metallo", "MI_Tela"
N = 208


class Cabinet(Model):
    """La vena gira sulla fascia, corre lungo la gamba ed è speculare sui quattro spicchi."""

    def __init__(self):
        super().__init__()
        self.uv = {}
        for slot in (WOOD, EBONY, MAPLE):
            if slot not in bpy.data.materials:
                mat = material("MI_Legno").copy()
                mat.name = slot

    def finish(self, name, limit):
        obj = super().finish(name, limit)
        surface = obj.data.uv_layers.active.data
        for index, coords in self.uv.items():
            for i, pair in zip(obj.data.polygons[index].loop_indices, coords):
                surface[i].uv = pair
        return obj

    def turn(self, rings, slots, *, leg=False, quarters=False):
        first = len(self.faces)
        self.loft(slots[0], rings)
        count = len(rings[0])
        arc = [0.]
        band = max(rings, key=lambda a:a[0][0]-a[count//2][0])
        for a,b in zip(band,band[1:]+band[:1]):
            arc.append(arc[-1]+(Vector(a)-Vector(b)).length)
        height = [0.]
        for lower,upper in zip(rings,rings[1:]):
            height.append(height[-1]+(Vector(upper[0])-Vector(lower[0])).length)
        # Giunzione della striscia di impiallacciatura sul lato corto.
        repeat = max(1, round(arc[-1]/70))
        for k,slot in enumerate(slots):
            for j in range(count):
                f = first+k*count+j
                self.surface[f] = (slot, True)
                if slot in (WOOD,EBONY,MAPLE):
                    a,b = (arc[v]*repeat/arc[-1] for v in (j,j+1))
                    if leg:
                        a,b = arc[j]/70,arc[j+1]/70
                    c,d = .245+height[k]/70,.245+height[k+1]/70
                    points = [(a,c),(b,c),(b,d),(a,d)]
                    self.uv[f] = [(v,u+.32) for u,v in points] if leg else points
        if quarters:
            # Sostituisce il tappo della tornitura con un ventaglio complanare.
            self.faces.pop()
            self.surface.pop()
            start = len(self.vertices)-count
            center = len(self.vertices)
            self.vertices.append(Vector((0,0,rings[-1][0][2])))
            def bookmatch(idx):
                x,y,_ = self.vertices[idx]
                a = radians(32)
                return (.063+(abs(x)*cos(a)+abs(y)*sin(a))/70,
                        .512+(abs(y)*cos(a)-abs(x)*sin(a))/70)
            for i in range(count):
                tri = (center, start+i, start+(i+1)%count)
                self.uv[len(self.faces)] = [bookmatch(j) for j in tri]
                self.face(tri,WOOD)


def rim(a, inset, z):
    # Offset sulla normale dell'ellisse. Anche alle punte il filetto resta largo uguale.
    c,s = cos(a),sin(a)
    length = hypot(28*c,55*s)
    return (55*c-inset*28*c/length,28*s-inset*55*s/length,z)


def rail(m, profile, top=False):
    rings = [[rim(j*tau/N,d,z) for j in range(N)] for z,d,_ in profile]
    m.turn(rings,[slot for _,_,slot in profile[:-1]],quarters=top)


def marquetry(m):
    # Fascia scura tra due fili d'acero. Le foglie chiare si rincorrono a coppie.
    def strip(d,width,z,slot):
        m.loft(slot,[[rim(i*tau/N,k,h) for i in range(N)]
                     for k,h in ((d,41.976),(d,z),(d+width,z),(d+width,41.976))],
               False,closed=True)
    for d,w,z,slot in ((1.38,2.1,42.019,EBONY),(1.41,.091,42.027,MAPLE),
                       (1.59,.061,42.03,BRASS),(3.25,.066,42.03,BRASS),
                       (3.38,.086,42.027,MAPLE),(3.85,.108,42.018,EBONY)):
        strip(d,w,z,slot)
    # Passo costante misurato sull'arco, anche ai capi dell'ovale.
    points = [Vector(rim(i*tau/832,2.45,42.01)) for i in range(833)]
    segments = [(p,q,(q-p).length) for p,q in zip(points,points[1:])]
    step = sum(l for _,_,l in segments)/96
    remain = 0.
    k = 0
    for p,q,length in segments:
        while remain < length and k < 96:
            center = p.lerp(q,remain/length)
            t = (q-p).normalized()
            n = Vector((-t.y,t.x,0))
            def tile(coords,slot,level):
                ring = [center+x*t+y*n for x,y in coords]
                m.loft(slot,[[v+Vector((0,0,h)) for v in ring] for h in (0,level)],False)
            if k%4==0:
                tile([(-1.23,0),(0,-.681),(1.23,0),(0,.681)],BRASS,.027)
                tile([(-.797,0),(0,-.384),(.797,0),(0,.384)],EBONY,.037)
                tile([(-.39,0),(0,-.214),(.39,0),(0,.214)],MAPLE,.047)
            else:
                for s in (-1,1):
                    leaf = [(1.13,.027),(.34,.405),(-.49,.574),(-1.11,.556),
                            (-.51,.254),(.18,.112)]
                    tile([(x,y*s) for x,y in leaf[::s]],MAPLE if k%2 else BRASS,.024)
            remain += step
            k += 1
        remain -= length


def record(m):
    """Sottotazza incassato. Cerchi concentrici, solchi a gruppi e marchio del fonico."""
    x,y = 31.65,5.34
    m.rod(EBONY,(x,y,41.85),(x,y,42.054),8.35,136)
    m.rod(INK,(x,y,41.98),(x,y,42.063),7.92,136)
    def ring(r,w,h,slot,n=120):
        m.collar(slot, (x,y,h-.05), (0,0,1), r,r-w,.1,n)
    for r,w,h,slot in ((8.5,.143,42.065,BRASS),(8.14,.074,42.072,MAPLE),
                       (7.89,.044,42.078,BRASS),(5.38,.042,42.078,BRASS),
                       (3.45,.07,42.094,BRASS),(2.81,2.53,42.088,MAPLE),(.38,.178,42.102,BRASS)):
        ring(r,w,h,slot)
    for i in range(18):
        if i not in (7,13):
            ring(7.708-i*.22,.086,42.076,EBONY,88)
    for i,h in enumerate((.47,.86,1.35,1.09,1.74,.81,.45)):
        m.box(EBONY,(x+(i-3)*.361,y+1.29,42.088),(.16,h*.89,.021),.072,steps=3)
    for i in range(3):
        m.box(BRASS,(x,y-.81-i*.38,42.091),(3.45-1.11*i,.112,.021),.05,steps=3)


def leg(x,y,z,radius):
    return (x*(37-.138*z), y*(16-.083*z), z, radius)


def base(m,sx,sy):
    def at(a,z,r):
        x,y,_,_ = leg(sx,sy,z,r)
        return (x+r*cos(a), y+r*sin(a), z)

    def cut(slot,profile,count=56):
        m.turn([[at(tau*i/count,z,r) for i in range(count)] for z,r in profile],
               [slot]*(len(profile)-1),leg=True)
    cut(FELT,[(0,1.57),(.047,1.67),(.29,1.74),(.36,1.69)])
    cut(WOOD,[(.3,1.51),(1.8,1.688),(5.12,1.97),(5.7,2.056),
              (9.5,2.238),(17.2,2.446),(24.8,2.82),(30.29,3.126),
              (31.22,3.14),(31.69,3.01),(31.9,3.14),(32.4,3.21),(34.7,3.35),(35.86,3.3)])
    # Il puntale avvolge il fusto con dodici lobi smerlati.
    def shell(h,r,scallop=0):
        points = []
        for j in range(120):
            a = tau*j/120
            dz = scallop*sqrt(max(0, .5-.5*cos(12*a)))
            points.append(at(a,h+dz,r+dz*.139))
        return points
    m.loft(BRASS,[shell(*args) for args in
           ((.26,1.68),(.3,1.76),(.38,1.81),(1.05,1.86),(2.57,1.96),(2.63,1.935),
            (3.62,2.005),(3.68,2.037),(4.86,2.073),(5.1,2.081,.472),(5.16,2.039,.472),
            (5.125,1.941,.472))])
    # Zigrinatura a losanghe con quattro faccette per dente.
    for j in range(44):
        for i in range(5):
            a = (j+.5*(i%2))*tau/44
            z = 2.757+.178*i
            def knurl(delta,dz,rise):
                return at(a+delta*tau/44,z+dz,1.944+.071*(z+dz-2.63)+rise)
            points = [knurl(0,-.17,-.017),knurl(.485,0,-.017),knurl(0,.17,-.017),
                      knurl(-.485,0,-.017),knurl(0,0,.026)]
            start = len(m.vertices)
            m.vertices.extend(Vector(p) for p in points)
            for t in range(4):
                m.face((start+t,start+(t+1)%4,start+4),BRASS)
            m.face((start+3,start+2,start+1,start),BRASS)
    # Boccola, rondella di battuta e piastra. La faccia superiore entra nella fascia.
    cut(EBONY,[(31.35,3.018),(31.59,3.18),(31.97,3.21),(32.04,3.13)])
    cut(BRASS,[(31.465,3.115),(31.52,3.218),(31.69,3.22),(31.74,3.14)])
    cut(BRASS,[(32.12,3.18),(32.23,3.335),(32.41,3.376),(34.71,3.512),
               (34.92,3.7),(35.07,3.88),(35.54,3.91)])
    cut(EBONY,[(34.98,3.715),(35.16,4.068),(35.26,4.186),(35.62,4.306),(35.9,4.257)])
    cut(BRASS,[(35.47,4.15),(35.55,4.41),(35.67,4.47),(35.79,4.38)])
    # Due viti a taglio per lato con bordo arrotondato e gola annerita.
    for side in (-1,1):
        a = atan2(sy,sx)+.837*side
        u = Vector((cos(a),sin(a),0))
        v = Vector((-u.y,u.x,0))
        p = Vector(at(a,33.55,3.357))
        m.tube(BRASS,[(*(p+d*u),r) for d,r in
                      ((-.09,.399),(.071,.455),(.15,.43),(.198,.31),(.216,.04))],28)
        m.rod(INK, p+.202*u-.312*v-Vector((0,0,.092*side)),
              p+.202*u+.312*v+Vector((0,0,.092*side)),.047,8)


def oval(m,slot,profile,n):
    m.loft(slot,[[(rx*cos(a),ry*sin(a),z) for a in (i*tau/n for i in range(n))]
                 for z,rx,ry in profile])


def build(name,fabric_folder=None):
    if fabric_folder:
        generate(fabric_folder)
    m = Cabinet()
    # Labbro arrotondato, gola scura, profilo sottosquadro e doppia filettatura.
    rail(m,[(38.4,4.35,WOOD),(38.454,3.98,WOOD),(38.62,3.6,WOOD),
            (39.82,.94,WOOD),(40.02,.63,EBONY),(40.108,.58,EBONY),
            (40.21,.69,BRASS),(40.24,.434,BRASS),(40.32,.314,BRASS),
            (40.451,.29,EBONY),(40.527,.19,EBONY),(40.677,.139,WOOD),
            (40.79,.051,WOOD),(41.09,0,BRASS),(41.22,.003,WOOD),
            (41.44,.05,WOOD),(41.66,.196,WOOD),(41.845,.404,WOOD),
            (41.952,.642,WOOD),(42,.94,WOOD),(42,1.22,WOOD)],True)
    rail(m,[(35.68,5.84,EBONY),(35.75,5.51,EBONY),(35.961,5.3,EBONY),
            (36.21,5.24,EBONY),(36.62,5.24,BRASS),(36.738,5.236,EBONY),
            (37.14,5.3,EBONY),(37.38,5.49,EBONY),(37.52,5.87,WOOD),
            (37.74,5.93,WOOD),(38.08,5.74,WOOD),(38.49,5.45,WOOD)])
    marquetry(m)
    record(m)

    # Un solo convesso sotto tutto il ripiano. Una rivista scivola senza trovare
    # i bordi fra scatole adiacenti e il vano tra i quattro piedi resta aperto.
    top = Model()
    oval(top, WOOD, [(35.68, 45.1, 20.4), (40.8, 55, 28), (42, 54.1, 27.1)], 28)
    top.finish(f"UCX_{name}_00", 200).data.materials.clear()
    index = 1
    for x in (-1, 1):
        for y in (-1, 1):
            base(m,x,y)
            foot = Model()
            foot.loft(WOOD, [[(cx+r*cos(i*tau/10), cy+r*sin(i*tau/10), z) for i in range(10)]
                             for cx,cy,z,r in (leg(x,y,0,1.94), leg(x,y,35.68,3.54))])
            foot.finish(f"UCX_{name}_{index:02}", 48).data.materials.clear()
            index += 1
    return m.finish(name, 120000)


if __name__ == "__main__":
    export_model(__file__, build, with_textures=True)
