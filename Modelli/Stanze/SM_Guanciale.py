"""Guanciale a rullo, 40 × 20 × 20 cm. Due rosette a pieghe raccolte da bottoni foderati."""

import sys
from math import cos, exp, sin, tau
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


TEAL = "MI_Petrolio"
LINEN = "MI_Avorio"
OCHRE = "MI_Ocra"
STEPS = 128

# Dal centro verso un'estremità. L'ultima colonna è il tessuto fino alla sezione seguente.
# Il listino di passamaneria è cucito in lieve rilievo rispetto alla manica.
PROFILE = (
    (0.,10.33,TEAL), (1.1,10.32,TEAL), (2.5,10.31,TEAL), (3.9,10.28,TEAL),
    (5.1,10.27,TEAL), (6.2,10.27,TEAL), (7.2,10.23,TEAL), (8.1,10.21,TEAL),
    (8.9,10.18,TEAL), (9.5,10.12,TEAL), (10.1,10.07,TEAL), (10.45,10.01,TEAL),
    (10.6,9.96,OCHRE), (10.82,9.96,TEAL), (11.12,9.93,TEAL), (11.27,9.89,LINEN),
    (11.35,10.02,LINEN), (11.63,10.03,TEAL), (11.77,10.02,TEAL), (12.,10.02,TEAL),
    (12.52,10.01,TEAL), (13.05,10.,TEAL), (13.58,10.,TEAL), (14.1,10.,TEAL),
    (14.33,10.,TEAL), (14.47,10.,LINEN), (14.75,9.99,LINEN), (14.85,9.85,TEAL),
    (15.12,9.86,OCHRE), (15.34,9.88,TEAL), (15.6,9.96,TEAL), (16.,9.99,TEAL),
    (16.6,9.94,TEAL), (17.08,9.83,TEAL), (17.46,9.69,TEAL), (17.8,9.51,TEAL),
    (18.06,9.19,TEAL), (18.27,9.07,TEAL), (18.65,8.85,TEAL), (18.97,8.48,TEAL),
    (19.29,8.06,TEAL), (19.53,7.53,TEAL), (19.67,6.94,TEAL), (19.74,6.26,TEAL),
    (19.75,5.55,TEAL), (19.67,4.87,TEAL), (19.52,4.32,TEAL), (19.37,3.83,TEAL),
    (19.11,3.36,TEAL), (18.81,2.88,TEAL), (18.5,2.49,OCHRE), (18.24,2.22,TEAL),
    (17.89,1.93,TEAL), (17.63,1.59,TEAL), (17.41,1.07,TEAL), (17.36,.42,TEAL))


def section(x, radius):
    ring = []
    side = 1 if x >= 0 else -1
    d = abs(x)
    for i in range(STEPS):
        a = i*tau/STEPS
        # Le piccole grinze partono dal listino e si distendono verso il centro.
        q = radius*(1+.009*sin(3*a+x*.31)+.007*cos(5*a-.18*x))
        folds = (.5+.5*cos(11*a+.38*x+.75*sin(4*a)))**4
        q -= .37*exp(-((d-9.49)/1.69)**2)*folds
        q -= .24*exp(-((d-16.05)/.93)**2)*(.5+.5*cos(12*a-.6*x))**3
        shift = .113*exp(-((d-12.5)/3.4)**2)*sin(3*a+.26*x)
        if d > 16:
            # La stessa piega gira dalla costa alla faccia del guanciale.
            # Il cavo tra due spicchi si stringe e affonda verso il bottone.
            phase = 16*a+side*(.14*radius+.39*sin(4*a)+.24*cos(7*a))
            pleat = .29*cos(phase)-.74*(.5-.5*cos(phase))**3
            q += .28*min(1,radius/3)*exp(-((d-18.33)/1.05)**2)*pleat
            shift += side*min(1,(d-16)/2)*min(1,radius/2.5)*(
                .053*sin(5*a+.3*x)+(.097+.62*exp(-((radius-4.9)/2.69)**2))*pleat)
        ring.append(Vector((x+shift, q*cos(a), q*sin(a))))
    return ring


def braid(m, rings, sign):
    """Una spina di grano a rilievo per ogni piega. I capi del filo entrano sotto il nastro."""
    center = len(PROFILE)-1
    for start in range(0,STEPS,8):
        for direction in (-1,1):
            points = []
            for i, index in enumerate((19,20,21,22,23)):
                p = rings[center+sign*index][(start+direction*i) % STEPS]
                normal = Vector((0,p.y,p.z)).normalized()
                radius = (.046,.098,.124,.103,.049)[i]
                offset = (-.093,.025,.052,.025,-.093)[i]
                points.append((*(p+normal*offset),radius))
            m.tube(OCHRE if direction > 0 else LINEN,points,6)

    # La costa copre la cucitura fra lo spicchio raccolto e la manica.
    edge = rings[center+sign*36]
    welt = []
    for i, p in enumerate(edge):
        tangent = (edge[(i+1) % STEPS]-edge[i-1]).normalized()
        radial = tangent.cross(Vector((1,0,0))).normalized()
        axial = tangent.cross(radial)
        welt.append([p+.26*(cos(a)*radial+sin(a)*axial) for a in (j*tau/8 for j in range(8))])
    m.loft(LINEN,welt,closed=True)
    # Punti d'arresto lungo il bordo, seguendo la geometria di ogni increspatura.
    rim = rings[center+sign*34]
    for i in range(0,STEPS,3):
        path = []
        p,q,r = (rim[(i+k) % STEPS] for k in range(3))
        for point, h in ((p,-.09), (p.lerp(q,.35),.055), (q,.055), (q.lerp(r,.43),-.09)):
            n = Vector((0,point.y,point.z)).normalized()
            path.append((*(point+n*h),.057))
        m.tube(OCHRE,path,4)


def fastener(m, sign):
    """Bottone a cupola, bordino chiaro e filo in doppia croce."""
    m.tube(OCHRE, [(x*sign,0,0,r) for x,r in (
        (17.12,.9),(17.65,1.36),(18.23,1.8),(18.59,1.96),(18.77,1.97),
        (18.93,1.88),(19.08,1.66),(19.21,1.33),(19.29,.94),(19.32,.56))], 32)
    m.collar(LINEN,(sign*18.74,0,0),(1,0,0),2.01,1.87,.15,32)
    for cross in (-1,1):
        for offset in (-.062,.062):
            m.tube(TEAL, [(x*sign,y,y*cross+offset,.069) for x,y in (
                (19.14,-.59),(19.37,-.43),(19.46+.085*cross,0),(19.37,.43),(19.14,.59))],6)


def build(name):
    m = Model()
    half = PROFILE
    center = len(half)-1
    rings = [section(-x,r) for x,r,_ in reversed(half[1:])]+[section(x,r) for x,r,_ in half]
    m.loft(TEAL,rings)
    for i, (_,_,slot) in enumerate(half[:-1]):
        for row in (center-1-i,center+i):
            start = row*STEPS
            m.surface[start:start+STEPS] = [(slot,True)]*STEPS

    for side in (-1,1):
        braid(m,rings,side)
        fastener(m,side)
    # Giunzione longitudinale sul lato inferiore, con tre travette alle estremità.
    seam = [ring[80] for ring in rings[center-34:center+35]]
    m.tube(TEAL,[(*p,.118) for p in seam],8)
    for p in (seam[0],seam[-1]):
        for dx in (-.18,0,.18):
            m.tube(OCHRE, [(p.x+dx,p.y+dy,p.z+dz,.063)
                           for dy,dz in ((.33,-.19),(.17,-.37),(-.37,.17),(-.19,.33))],5)

    # Mantiene le misure anche dove il tessuto si appiattisce a contatto con la seduta.
    span = max(abs(v.x) for v in m.vertices)
    width = max(abs(v.y) for v in m.vertices)
    height = max(v.z for v in m.vertices)
    for v in m.vertices:
        v.x *= 20/span
        v.y *= 10/width
        v.z = max(0,9.71+10.29*v.z/height)
    hull = Model()
    hull.loft(TEAL, [[(x,10*cos(a),10+10*sin(a)) for a in (i*tau/32 for i in range(32))]
                     for x in (-20, 20)], False)
    hull.finish(f"UCX_{name}_00", 128)
    obj = m.finish(name,56000)

    # Sviluppo del cilindro fino al cordone. La trama della rosetta è tagliata a disco.
    data = obj.data
    uv = data.uv_layers.active.data
    for row in range(center-36,center+36):
        xa = rings[row][0].x
        xb = rings[row+1][0].x
        for i in range(STEPS):
            face = data.polygons[row*STEPS+i]
            for j, (x,k) in zip(face.loop_indices,((xa,i),(xa,i+1),(xb,i+1),(xb,i))):
                uv[j].uv = (x/24,10*tau*k/(24*STEPS))
    for row in (*range(center-36),*range(center+36,2*center)):
        for i in range(STEPS):
            face = data.polygons[row*STEPS+i]
            for j in face.loop_indices:
                p = m.vertices[data.loops[j].vertex_index]
                uv[j].uv = (p.y/24,p.z/24)
    return obj


if __name__ == "__main__":
    export_static(__file__, build)
