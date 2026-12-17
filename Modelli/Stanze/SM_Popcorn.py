"""Secchiello di cartone a righe, mais soffiato e biglietto a matrice."""

import sys
from math import cos, sin, tau, pi
from random import Random
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


red, paper, butter = "MI_Petrolio", "MI_Avorio", "MI_Ceramica"
gold, ink, toast = "MI_Ottone", "MI_Metallo", "MI_Camoscio"


def bucket(m):
    # La piega superiore del cartone si arrotola verso l'esterno e ritorna all'interno.
    def ring(radius, height):
        return [(radius*cos(i*tau/72), radius*sin(i*tau/72), height) for i in range(72)]

    first = len(m.faces)
    m.loft(paper, [ring(r, z) for r, z in
                   [(7, 0), (10, 18), (9.75, 18.03), (9.54, 17.45)]])
    for i in range(72):
        if i % 6 < 3:
            m.surface[first+i] = red, True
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
        for h, width, fold in [(-1.28, .52, .12), (-.27, 1.23, .25), (.55, 1.2, .37),
                               (1, .7, .32), (.69, .27, .12)]:
            row = []
            for j, (length, bulge) in enumerate(profile):
                angle = tau*j/n+h*.13
                lobe = cos(angle*lobes)
                radius = width*scale*length*(1+fold*lobe)
                u, v = radius*cos(angle), radius*sin(angle)
                w = scale*(h+bulge+.21*lobe)
                t = u*cos(tilt)-w*sin(tilt)
                row.append((x+t*cos(phase)-v*sin(phase), y+t*sin(phase)+v*cos(phase),
                            z+u*sin(tilt)+w*cos(tilt)))
            rings.append(row)
        first = len(m.faces)
        m.loft(rng.choice((paper, paper, paper, butter)), rings)
        m.surface[-1] = toast, False
        for j in range(n):
            m.surface[first+3*n+j] = (toast if j % 4 == 2 else butter), True


def ticket(m):
    # Estremità dentellate, matrice staccabile e marchio VOX composto a mano.
    first = len(m.vertices)
    def ribbon(slot, x, width, length, z0, z1):
        # Le sezioni intermedie mantengono le scritte in superficie durante la piega.
        m.loft(slot, [[(x+u*width, j*length/12, z) for u, z in
                       [(-.5, z0), (-.5, z1), (.5, z1), (.5, z0)]]
                      for j in range(-6, 7)], False)

    ribbon(paper, 0, 5, 11.6, 0, .16)
    for side in (-1, 1):
        for j in range(-4, 5):
            m.box(paper, (j*.49, side*5.82, .075), (.32, .32, .15), rotation=(0, 0, 45))
        ribbon(red, side*2.18, .14, 10.74, .155, .205)
        for y in (-5.35, 5.35):
            m.box(red, (side*1.09, y, .18), (2.18, .13, .05))
        for y in (-2.85, 2.85):
            m.box(gold, (side*1.09, y, .18), (2.05, .13, .05))
    for j in range(-5, 6):
        m.box(ink, (j*.36, 3.26, .18), (.17, .08, .045))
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
    return m.finish(name, 16000)


if __name__ == "__main__":
    export_static(__file__, build)
