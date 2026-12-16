"""Cuscino da lancio, 40 × 18 × 38 cm. L'apice della cucitura tocca il piano Z = 0."""

import sys
from math import cos, exp, sin, sqrt, tau
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


TEAL = "MI_Petrolio"
LINEN = "MI_Avorio"
OCHRE = "MI_Ocra"
STEPS = 96


def panel(r, side):
    """Dal bottone al bordo. L'imbottitura si assottiglia sulle punte e si increspa ai lati."""
    points = []
    for i in range(STEPS):
        a = i*tau/STEPS
        x, z = cos(a), sin(a)
        p = 2 + 11*r**3
        k = r/(abs(x)**p + abs(z)**p)**(1/p)
        u, v = k*x, k*z
        edge = r*r
        # La fodera tende il centro dei lati. I quattro angoli prendono più stoffa.
        dx = 20*u*(1-.073*edge*(1-v*v)) + edge*.18*sin(5*a)
        dz = 19*v*(1-.082*edge*(1-u*u)) + edge*.25*sin(3*a+.6)
        pinch = 2.45*exp(-(r/.166)**2)
        pinch += .63*min(1,r*7)*exp(-(r/.323)**2)*cos(4*a+side*.37)
        crease = (.5+.5*cos(17*a+side*5*r+1.6*sin(5*a)))**3
        pinch += (.46 + .74*abs(u*v))*exp(-((r-.78)/.148)**2)*crease
        # L'imbottitura si raccoglie lungo due diagonali ai lati del bottone.
        pinch += .68*exp(-((r-.19)/.126)**2)*(.5+.5*sin(4*a+2.6*r+.25*side))**5
        loft = (9-pinch)*sqrt(1-r**3)*(1-.59*(u*v)**2)
        points.append(Vector((dx, edge*1.1*sin(2*a+.35) - side*loft, dz)))
    return points


def welt(m, edge):
    """Cordoncino continuo nella giuntura delle due metà."""
    rings = []
    for i, p in enumerate(edge):
        tangent = (edge[(i+1) % STEPS] - edge[i-1]).normalized()
        out = tangent.cross(Vector((0,-1,0))).normalized()
        across = out.cross(tangent)
        rings.append([p+.34*(cos(a)*across+sin(a)*out) for a in (j*tau/10 for j in range(10))])
    m.loft(LINEN, rings, closed=True)


def button(m, side):
    """Bottone foderato con asola spessa, impunturato a croce sui due lati."""
    m.tube(OCHRE, [(0, -side*y, 0, r) for y,r in
                   ((5.9,.8), (6.6,1.34), (7.14,1.49), (7.36,1.29), (7.44,.55))], 24)
    m.collar(LINEN, (0,-side*7.12,0), (0,1,0), 1.52, 1.34, .15, 24)
    for cross in (-1, 1):
        m.tube(TEAL, [(x,-side*y,cross*x,.10) for x,y in
                      ((-.51,7.23),(-.39,7.48),(0,7.54+.074*cross),(.39,7.48),(.51,7.23))], 7)


def build(name):
    m = Model()
    radii = (.025,.055,.087,.11,.14,.17,.205,.239,.267,.30,.335,.359,.384,.41,.432,.47,.515,
             .545,.58,.62,.66,.70,.74,.78,.82,.862,.875,.90,.925,.95,.972,.988,.995,.999)
    # La giuntura appartiene a entrambe le facce, senza calotte piane sul retro.
    edge = panel(1, 0)
    rings = [panel(r,-1) for r in radii] + [edge] + [panel(r,1) for r in reversed(radii)]
    m.loft(TEAL, rings)
    for side in (-1, 1):
        button(m, side)
        # I punti rientrano nella fodera alle estremità. Seguono la stessa
        # fila di vertici del tessuto anche dove l'imbottitura si increspa.
        seam = panel(.862,side)
        seam.append(seam[0])
        lengths = [0.]
        for a,b in zip(seam,seam[1:]):
            lengths.append(lengths[-1]+(b-a).length)
        # Passo costante anche girando l'angolo, con una travetta colorata
        # ogni quarto di giro. La distanza è misurata sul tessuto in 3D.
        index = 0
        for stitch in range(48):
            thread = []
            accent = stitch % 12 == 6
            for t,dy,w in ((.07,-.19,.06),(.17,.064,.092),(.63,.064,.092),(.73,-.19,.06)):
                distance = lengths[-1]*(stitch+t)/48
                while distance > lengths[index+1]:
                    index += 1
                u = (distance-lengths[index])/(lengths[index+1]-lengths[index])
                pt = seam[index].lerp(seam[index+1],u)
                thread.append((pt.x,pt.y-side*dy,pt.z,w*(1.3 if accent else 1)))
            m.tube(OCHRE if accent else LINEN,thread,5)
        # Gli echi del tappeto sono intessuti direttamente nei pannelli.
        for j, r in enumerate(radii):
            row = j if side < 0 else len(rings)-2-j
            for i in range(STEPS):
                slot = None
                if side > 0 and r in (.267,.335,.41) and 7 <= i < 41:
                    slot = OCHRE if r == .267 else LINEN
                if side < 0 and r == .545 and 60 <= i < 84:
                    slot = OCHRE
                if slot:
                    m.surface[row*STEPS+i] = (slot, True)
    welt(m, edge)

    # La stessa scatola orientata accompagna il cuscino in aria e a riposo.
    for axis, span in enumerate((40,18,38)):
        lo = min(v[axis] for v in m.vertices)
        hi = max(v[axis] for v in m.vertices)
        for v in m.vertices:
            v[axis] = span * ((v[axis]-lo)/(hi-lo) - (0 if axis == 2 else .5))
    # Il bordo cede di 5 mm sotto il peso dell'imbottitura.
    m.collision((0,0,19), (38,16,37))
    return m.finish(name, 20000)


if __name__ == "__main__":
    export_static(__file__, build)
