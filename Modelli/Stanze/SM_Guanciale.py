"""Guanciale a cilindro, 40 × 20 × 20 cm. Asse lungo X, origine sulla seduta."""

import sys
from math import cos, exp, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


TEAL = "MI_Petrolio"
LINEN = "MI_Avorio"
OCHRE = "MI_Ocra"
STEPS = 80


def section(x, radius):
    """Le estremità si arricciano attorno al bottone, fra bordo e fascia c'è una costa."""
    ring = []
    for i in range(STEPS):
        a = i*tau/STEPS
        pinch = cos(16*a+.11*x+.31*sin(3*a))
        end = exp(-((19-abs(x))/2.7)**2)
        q = radius*(1-.028*end*pinch + .007*sin(3*a+x*.34))
        # Pieghe corte dove la fascia stringe l'imbottitura.
        q -= .38*exp(-((abs(x)-9.9)/2.8)**2)*(.5+.5*cos(9*a+.33*x+sin(2*a)))**3
        # L'ordito della fascia disegna una piccola onda sulla circonferenza.
        fold = min(1, radius/4)*end*.23*pinch
        wave = exp(-((13-abs(x))/2.45)**2)*.57*cos(5*a)
        ring.append((x + (fold+wave)*(1 if x >= 0 else -1), q*cos(a), q*sin(a)))
    return ring


def build(name):
    m = Model()
    # La terza colonna colora il tratto fra questo punto e il successivo.
    half = [(0.,10.33,TEAL), (1.,10.33,TEAL), (2.,10.31,TEAL), (3.5,10.27,TEAL),
            (5.,10.22,TEAL), (6.25,10.20,TEAL), (7.5,10.19,TEAL), (8.35,10.14,TEAL),
            (9.3,10.1,TEAL), (10.45,10.11,LINEN), (10.83,10.11,TEAL), (11.5,10.,OCHRE),
            (12.36,9.99,LINEN), (13.94,9.97,TEAL), (14.84,9.9,LINEN), (15.36,9.87,TEAL),
            (16.15,9.85,TEAL), (17.,9.67,TEAL), (17.52,9.52,TEAL), (17.92,9.33,LINEN),
            (18.16,9.67,LINEN), (18.48,9.66,LINEN), (18.73,9.37,TEAL), (18.9,9.22,TEAL),
            (19.15,8.85,TEAL), (19.4,8.17,TEAL), (19.55,7.53,TEAL), (19.73,6.65,TEAL),
            (19.8,5.75,TEAL), (19.68,4.95,TEAL), (19.42,4.1,OCHRE), (19.28,3.8,TEAL),
            (18.91,3.3,TEAL), (18.46,2.7,TEAL), (18.16,1.9,TEAL), (18.01,.68,TEAL)]
    rings = [section(-x,r) for x,r,_ in reversed(half[1:])] + [section(x,r) for x,r,_ in half]
    m.loft(TEAL, rings)
    for i, (_, _, slot) in enumerate(half[:-1]):
        for row in (len(half)-2-i, len(half)-1+i):
            start = row*STEPS
            m.surface[start:start+STEPS] = [(slot, True)]*STEPS
            # Losanghe a due colori tessute nel nastro, fra i due filetti chiari.
            if half[i][0] in (10.83,11.5,12.36,13.94):
                inner = half[i][0] in (11.5,12.36)
                for j in range(STEPS):
                    if j % 8 in ((2,3,4,5) if inner else (3,4)):
                        m.surface[start+j] = (OCHRE if slot == LINEN else LINEN, True)
    # Ribattitura longitudinale e travette di rinforzo ai due capi.
    inset = next(i for i, (x,_,_) in enumerate(half) if x >= 17)
    center = len(half)-1
    seam = [ring[45] for ring in rings[center-inset:center+inset+1]]
    m.tube(TEAL, [(x,y,z,.139) for x,y,z in seam], 8)
    for x,y,z in (seam[0],seam[-1]):
        for dx in (-.18, 0, .18):
            m.tube(OCHRE, [(x+dx,y+dy,z+dz,.071)
                           for dy,dz in ((.18,-.36),(-.11,-.23),(-.19,.12),(-.01,.31))],6)
    for side in (-1, 1):
        m.tube(OCHRE, [(x*side, 0, 0, r) for x,r in
                       ((17.77,1.17),(18.46,1.97),(18.95,2.12),(19.31,1.78),(19.46,.86))], 32)
        m.collar(LINEN, (side*18.95,0,0), (1,0,0), 2.19, 1.99, .22, 32)
        for cross in (-1, 1):
            m.tube(TEAL, [(x*side,y,y*cross,.126) for x,y in
                          ((19.21,-.7),(19.51,-.5),(19.63+.09*cross,0),(19.51,.5),(19.21,.7))], 7)
    # Centra la fascia tra i due terminali. Sul lato inferiore rimane una piccola zona piatta.
    span = max(abs(v.x) for v in m.vertices)
    width = max(abs(v.y) for v in m.vertices)
    height = max(v.z for v in m.vertices)
    for v in m.vertices:
        v.x *= 20/span
        v.y *= 10/width
        v.z = max(0, 9.71+10.29*v.z/height)
    # Appoggio convesso, sezione a 32 lati, errore radiale inferiore a mezzo millimetro.
    hull = Model()
    hull.loft(TEAL, [[(x,10*cos(a),10+10*sin(a)) for a in (i*tau/32 for i in range(32))]
                     for x in (-20, 20)], False)
    hull.finish(f"UCX_{name}_00", 128)
    return m.finish(name, 14000)


if __name__ == "__main__":
    export_static(__file__, build)
