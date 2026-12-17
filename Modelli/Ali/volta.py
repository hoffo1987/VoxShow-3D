"""Profili per gli otto soffitti. Misure in cm, d cresce verso il pavimento."""

import sys
from math import cos, sin, tau, hypot
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


NUT, OAK, GOLD, DARK = "MI_Noce", "MI_Legno", "MI_Ottone", "MI_Metallo"
BLACK, OPAL, LIGHT = "MI_Schermo", "MI_Opale", "MI_LED"
FELT, CLAY, INK = "MI_Tela", "MI_Parete", "MI_Risvolto"
GREEN = "MI_Petrolio"


def ceiling():
    m = Model()
    m.strips = []
    # Il telo di fondo chiude anche i giunti fra due campate diverse.
    m.box(INK, (0,0,-1.82), (900,360,2.52))
    return m


def across(x, y0, y1, d0, d1=None):
    return x,y0,x,y1,d0,d0 if d1 is None else d1


def along(y, x0, x1, d0, d1=None):
    return x0,y,x1,y,d0,d0 if d1 is None else d1


def span(rail, lo, hi, d0, d1=None):
    """Una frazione della sezione fra i due binari di una superficie."""
    x,y,u,v,_,_ = rail
    return (x+lo*(u-x), y+lo*(v-y), x+hi*(u-x), y+hi*(v-y),
            d0, d0 if d1 is None else d1)


def sweep(m, slot, path, steps, r=1.2, crown=0., back=2.4):
    """Lamellare a sezione variabile, con due raccordi e faccia a schiena d'asino."""
    rings = []
    for i in range(steps+1):
        a,b,x,y,d,e = path(i/steps)
        width = hypot(x-a,y-b)
        radius = min(width*.42, (min(d,e)-back)*.46, r)
        if radius <= .02:
            raise ValueError(f"Sezione nulla in {slot} al passo {i}")
        k = radius/width

        def point(u, h):
            return a+u*(x-a), b+u*(y-b), -h

        def face(u, trim=0.):
            return point(u,d+(e-d)*u + 4*crown*u*(1-u)-radius*trim)

        ring = [point(0,back), face(0,1), face(.293*k,.293), face(k)]
        if crown:
            ring.extend(face(k+j*(1-2*k)/6) for j in range(1,6))
        ring.extend((face(1-k),face(1-.293*k,.293),face(1,1),point(1,back)))
        rings.append(ring)
    # Il piano della sezione può seguire le normali di un arco o di una
    # spirale. L'ordine si determina dalle due tangenti effettive.
    x,y,_ = rings[0][0]
    a,b,_ = rings[0][-1]
    u,v,_ = rings[1][0]
    if (u-x)*(b-y) < (v-y)*(a-x):
        rings.reverse()
    first = len(m.faces)
    m.loft(slot,rings)
    n = len(rings[0])
    for i in range(steps):
        m.surface[first+(i+1)*n-1] = (slot,False)
    m.strips.append((first,n,steps))


def contour(x, y, a, b, degrees=0, radius=None):
    """Sagoma stellata in coordinate polari, scalabile attorno al fuoco."""
    angle = degrees*tau/360
    def rim(t, scale):
        k = scale*(radius(t) if radius else 1.)
        s,h = a*k*cos(t),b*k*sin(t)
        return x+s*cos(angle)-h*sin(angle),y+s*sin(angle)+h*cos(angle)
    return rim


def shell(m, slot, rim, profile, n=96, hole=False):
    """Il profilo va dall'intradosso al fondo. Una gola chiusa ha foro passante."""
    start = len(m.faces)
    rings = [[(*rim(i*tau/n,scale),-d) for i in range(n)] for scale,d in profile]
    m.loft(slot,rings,closed=hole)
    for k in range(len(profile) if hole else len(profile)-1):
        if profile[k][1] == profile[(k+1)%len(profile)][1]:
            j = start+n*k
            m.surface[j:j+n] = [(slot,False)]*n
    if not hole:
        # Ventagli planari anche sui contorni concavi, senza diagonali sottili.
        for _ in range(2):
            m.faces.pop()
            m.surface.pop()
        center = rim(0,0)
        base = len(m.vertices)-len(profile)*n
        for offset,step in ((0,-1),(len(profile)-1,1)):
            j = base+offset*n
            hub = len(m.vertices)
            m.vertices.append(type(m.vertices[j])((*center,-profile[offset][1])))
            for i in range(n):
                m.face((hub,j+i,j+(i+step)%n),slot)


def finish(m, name):
    obj = m.finish(name,60000)
    uv = obj.data.uv_layers.active
    # Lo sviluppo di ogni lamella comprende i risvolti sui due bordi.
    # Il primo asse segue la lunghezza reale, il secondo corre sulla sezione.
    for start,n,steps in m.strips:
        u = 0.
        for i in range(steps):
            j = start+i*n
            a,b,c,d = [m.vertices[k] for k in obj.data.polygons[j+n//2].vertices]
            end = u + ((d-a).length+(c-b).length)/200
            if i==0:
                origin = (a[0]*.37+a[1]*.19)/100
            v = w = origin
            for face in obj.data.polygons[j:j+n-1]:
                a,b,c,d = [m.vertices[k] for k in face.vertices]
                v1,w1 = v+(b-a).length/100,w+(c-d).length/100
                for loop,co in zip(face.loop_indices,((u,v),(u,v1),(end,w1),(end,w))):
                    uv.data[loop].uv = co
                v,w = v1,w1
            u = end
    return obj
