"""Secchiello di cartone a righe, mais soffiato e biglietto a matrice."""

import sys
from math import cos, sin, tau, pi
from random import Random
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mathutils import Vector
from comune import Model, export_static


red, paper, butter = "MI_Petrolio", "MI_Avorio", "MI_Ceramica"
gold, ink, toast = "MI_Ottone", "MI_Metallo", "MI_Camoscio"


def bucket(m):
    # La piega superiore del cartone si arrotola verso l'esterno e ritorna all'interno.
    def ring(radius, height):
        return [(radius*cos(i*tau/72), radius*sin(i*tau/72), height) for i in range(72)]

    first = len(m.faces)
    # La sponda è risvoltata sul fondo. Le due nervature di irrigidimento
    # sotto il labbro seguono le strisce del cartone senza sovrapposizioni.
    profile = [(6.87, 0), (7.02, .26), (7.15, .81), (7.29, 1.77),
               (9.39, 14.37), (9.45, 14.59), (9.55, 14.77), (9.56, 14.95),
               (9.53, 15.18), (9.59, 15.43), (9.67, 15.57), (9.68, 15.73),
               (9.65, 15.93), (10, 18), (9.75, 18.03), (9.54, 17.45)]
    m.loft(paper, [ring(r, z) for r, z in profile])
    for j in range(len(profile)-3):
        for i in range(72):
            if i % 6 < 3:
                m.surface[first+j*72+i] = red, True
    m.loft(butter, [ring(10.03+.37*cos(i*tau/8), 18+.37*sin(i*tau/8))
                    for i in range(8)], closed=True)
    for z, h, slot in [(.26, .52, butter), (1.13, .21, gold), (16.55, .22, gold), (17.18, .45, butter)]:
        r = 7+z/6
        m.collar(slot, (0, 0, z), (0, 0, 1), r+.12, r-.16, h, 48)


def kernels(m):
    # Un chicco è un volume unico. Le ali chiare, sfrangiate, si ripiegano sul germe tostato.
    rng = Random(87)
    for i in range(77):
        a = i*2.39996
        r = 8.18*(i/76)**.5
        x, y = r*cos(a), r*sin(a)
        z = 21.02-.031*r*r+rng.uniform(-.48, .48)
        scale = rng.uniform(.87, 1.16)
        phase, tilt = rng.uniform(0, tau), rng.uniform(-.66, .66)
        lobes = rng.choice((3, 3, 4))
        n = lobes*4
        profile = [(rng.uniform(.83, 1.18), rng.uniform(-.18, .18)) for j in range(n)]
        rings = []
        for h, width, fold in [(-1.28, .52, .12), (-.27, 1.23, .25), (.55, 1.2, .37), (.78, .97, .28),
                               (1, .7, .32), (.69, .27, .12)]:
            row = []
            for j, (length, bulge) in enumerate(profile):
                angle = tau*j/n+.13*(1 if width < .3 else h)
                lobe = cos(angle*lobes)
                # Distribuzione del volume attenuata sul piano, mantenendo la quota
                # di scoppio del seme: le pareti sottili non si ripiegano su se stesse.
                amplitude = width*scale*(1+fold*lobe)
                radius = amplitude*(1+.22*(length-1))
                u, v = radius*cos(angle), radius*sin(angle)
                w = scale*(h+bulge+.21*lobe)
                t = u*cos(tilt)-w*sin(tilt)
                row.append((x+t*cos(phase)-v*sin(phase), y+t*sin(phase)+v*cos(phase),
                            z+amplitude*length*cos(angle)*sin(tilt)+w*cos(tilt)))
            rings.append(row)
        first = len(m.faces)
        m.loft(rng.choice((paper, paper, paper, butter)), rings)
        m.surface[-1] = toast, False
        for j in range(n):
            m.surface[first+4*n+j] = (toast if j % 4 == 2 else butter), True


def ticket(m):
    # Estremità dentellate, matrice staccabile e marchio VOX composto a mano.
    first = len(m.vertices)
    def ribbon(slot, x, width, length, z0, z1):
        # Le sezioni intermedie mantengono le scritte in superficie durante la piega.
        m.loft(slot, [[(x+u*width, j*length/12, z) for u, z in
                       [(-.5, z0), (-.5, z1), (.5, z1), (.5, z0)]]
                      for j in range(-6, 7)], False)

    # Un foglio continuo con fustellatura sui lati corti e una linea di strappo
    # realmente perforata. Ogni foro ha le pareti nello spessore del cartoncino.
    xs = [-2.5, -2.18]+[(i-10.5)*.182 for i in range(22)]+[2.18, 2.5]
    ys = [-5.8, -4.8, -3.8, -2.8, -1.8, -.8, .2, 1.2, 2.2, 3.19, 3.33, 4.23, 5, 5.8]
    ids = {}

    def node(i, j, side):
        key = i, j, side
        if key not in ids:
            y = ys[j]
            if j in (0, len(ys)-1) and i % 2 and 1 < i < len(xs)-2:
                y += .246 if y > 0 else -.246
            ids[key] = len(m.vertices)
            m.vertices.append(Vector((xs[i], y, side*.16)))
        return ids[key]

    def solid(i, j):
        if not (0 <= i < len(xs)-1 and 0 <= j < len(ys)-1):
            return False
        return not (j == 9 and i in range(2, 23, 2))

    for i in range(len(xs)-1):
        for j in range(len(ys)-1):
            if not solid(i, j):
                continue
            corners = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]
            top = [node(u, v, 1) for u, v in corners]
            bottom = [node(u, v, 0) for u, v in corners]
            m.face(top, paper, True)
            m.face(reversed(bottom), paper, True)
            for k, (du, dv) in enumerate(((0,-1), (1,0), (0,1), (-1,0))):
                if not solid(i+du, j+dv):
                    n = (k+1) % 4
                    m.face((bottom[k], bottom[n], top[n], top[k]), paper)
    for side in (-1, 1):
        ribbon(red, side*2.18, .14, 10.74, .155, .205)
        for y in (-5.35, 5.35):
            m.box(red, (side*1.09, y, .18), (2.18, .13, .05))
        for y in (-2.85, 2.85):
            m.box(gold, (side*1.09, y, .18), (2.05, .13, .05))
    for j in range(-8, 9):
        m.box(ink, (j*.2, 4.23, .18), (.07+.055*(j % 2), 1.09, .04))
    for y, w in [(-4.68, 2.4), (-4.2, 3.3), (-3.72, 2.4)]:
        m.box(red, (0, y, .18), (w, .18, .04))
    for stroke in [[(1, -2.35), (-1, -1.72), (1, -1.09)],
                   [(-.72, -.58), (.72, -.58), (1, -.28), (1, .28), (.72, .58),
                    (-.72, .58), (-1, .28), (-1, -.28), (-.72, -.58)],
                   [(-1, 1.08), (1, 2.32)], [(-1, 2.32), (1, 1.08)]]:
        m.tube(red, [(-x, y, .17, .125) for x, y in stroke], 6)
    # Davanti al secchiello, al centro del cuscino. La piega compensa le due rotazioni di sala.
    for v in m.vertices[first:]:
        x, y = v[1], -13.1-v[0]
        v[0], v[1] = x, y
        v[2] += -.046*x+.004*x*x-.031


def build(name):
    m = Model()
    bucket(m)
    kernels(m)
    ticket(m)
    m.collision((0, 0, 10), (16, 16, 20))
    return m.finish(name, 20300)


if __name__ == "__main__":
    export_static(__file__, build)
