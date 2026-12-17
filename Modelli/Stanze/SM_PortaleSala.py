"""Portale della sala di proiezione. Feltro, assorbitori in tessuto e profili in noce."""

import sys
from math import cos, sin, pi, dist
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mathutils import Vector
from comune import Model, export_static


wood, felt, fabric, diffuser = "MI_Noce", "MI_Tela", "MI_Parete", "MI_Opale"
floor = -48/1.055
front = (90, 0, 0)


def reveal(m, uv_map):
    """Profilo continuo attorno alle tende con un'unica gola dietro il risvolto del noce."""
    def course(offset):
        # Raggio di raccordo di 42 cm, tangente al montante e alla traversa.
        leg = [(-788-offset, floor)]
        for i in range(25):
            a = i*pi/48
            leg.append((-746-(42+offset)*cos(a), 636+(42+offset)*sin(a)))
        return leg+[(-x, z) for x, z in reversed(leg)]

    def sweep(slot, profile):
        paths = [course(r) for r, _ in profile]
        sections = [[(x, y, z) for (x, z), (_, y) in zip(row, profile)] for row in zip(*paths)]
        if slot == wood:
            # La vena del noce segue il raccordo senza passare a una proiezione ortogonale.
            u, v = [0.], [0.]
            for a, b in zip(sections, sections[1:]):
                u.append(u[-1]+dist(a[0], b[0])/100)
            for a, b in zip(profile, profile[1:]+profile[:1]):
                v.append(v[-1]+dist(a, b)/100)
            uv_map.append((len(m.faces), u, v))
        m.loft(slot, sections)

    # Spalla in feltro con due battute sfalsate. Il noce si richiude sul lato
    # interno del vano, il labbro esterno scherma la sorgente dalle prime file.
    sweep(felt, [(0, -15), (26, -15), (26, -30), (0, -30)])
    sweep(felt, [(0, -29), (10.4, -29), (10.4, -48.7), (9.94, -49.71),
                 (8.8, -50.2), (1.87, -50.2), (.77, -49.77), (.17, -48.68),
                 (0, -46.4)])
    sweep(wood, [(1.48, -49.8), (9.28, -49.8), (9.28, -51.32),
                 (9.04, -51.87), (8.41, -52.28), (7.52, -52.42),
                 (7.18, -52.1), (6.91, -51.99), (6.61, -52.15),
                 (6.26, -52.71), (5.66, -53), (3.77, -53),
                 (2.68, -52.81), (1.91, -52.36), (1.48, -51.49)])
    # Gola orientata sul risvolto anziché verso la platea.
    sweep(diffuser, [(10.25, -30), (16.9, -30), (16.9, -34.04),
                     (16.45, -35.35), (15.8, -35.81), (10.25, -39.7)])
    sweep(felt, [(16, -29), (26, -29), (26, -43.8), (25.77, -44.86),
                 (25, -45.79), (23.9, -46.29), (17.7, -46.6),
                 (16.7, -46.4), (16.15, -45.7), (16, -44.8)])
    sweep(wood, [(17.18, -46.08), (20.88, -46.08), (20.88, -47.59),
                 (20.57, -48.21), (19.9, -48.51), (17.18, -48.51)])
    sweep(felt, [(17.04, -47.9), (19.66, -47.9), (19.66, -49.38),
                 (19.38, -49.82), (18.9, -49.98), (17.04, -49.98)])


def vent(m, x, z):
    """Cassonetto di servizio arretrato, con lamelle piegate e un rompitratta centrale."""
    m.box(felt, (x, -44.28, z), (88, 38, 4.7), 2.8, .91, 4, front)
    for sign in (-1, 1):
        m.box(fabric, (x+sign*41.4, -48.6, z), (4.4, 36, 5.2), .75, .37, 3, front)
        m.box(fabric, (x, -48.3, z+sign*17.65), (78.6, 1.94, 5), .55, .28, 3, front)
        for h in (-14, 14):
            u = x+sign*41.4
            m.tube(felt, [(u, -51, z+h, .86), (u, -51.4, z+h, .85),
                          (u, -51.52, z+h, .69)], 12)
            m.box(fabric, (u, -51.49, z+h), (.89, .14, .12), rotation=front)
    m.box(felt, (x, -47.52, z), (1.17, 3.26, 34.21), .35)
    # Pieni e vuoti hanno spessore anche osservando la griglia di sbieco.
    profile = [(-51.77, -1.02), (-47.82, .29), (-47.1, .63), (-47.07, .93),
               (-47.31, 1.11), (-51.78, -.33), (-52.08, -.54), (-52.1, -.83)]
    for i in range(-5, 6):
        m.loft(fabric, [[(x+u, y, z+2.9*i+h) for y, h in profile]
                        for u in (-39.66, 39.66)])


def absorber(m, x, z, width, height, face, inset):
    """Pannello di lana rivestito con spalla convessa e bordino perimetrale rientrato."""
    radius = 6.6

    def ring(d, y):
        path = []
        for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for j in range(6):
                a = (i+j/5)*pi/2
                path.append((x+sx*(width/2-radius)+(radius-d)*cos(a), y,
                             z+sz*(height/2-radius)+(radius-d)*sin(a)))
            if i % 2:
                path.append((x+sx*(width/2-d), y-.36, z))
            else:
                path.append((x, y-.21, z+sz*(height/2-d)))
        return path

    m.loft(fabric, [ring(d, y) for d, y in
                    [(1.4, -38.5), (0, -40.71), (0, face+3.12),
                     (.49, face+1.57), (1.5, face+.63), (2.97, face+.18), (5.45, face)]])
    # La bombatura è continua al centro e raccordata sui quattro angoli.
    caps = m.faces[-2:]
    del m.faces[-2:], m.surface[-2:]
    for y, rim in zip((-38.5, face-1.42), caps):
        center = len(m.vertices)
        m.vertices.append(Vector((x, y, z)))
        for i, v in enumerate(rim):
            m.face((rim[i-1], v, center), fabric, True)
    if inset:
        m.loft(felt, [ring(d, y) for d, y in [(1.92, face+.68), (1.91, face+.33),
                                               (2.25, face+.19), (2.29, face+.66)]], closed=True)


def absorbers(m, side):
    # Campi assorbenti a tutta altezza, arretrati alle estremità.
    top = 702
    height = top-floor
    m.box(felt, (side*926, -25, floor+height*.5), (226, 31, height), 3.2, 1.15)
    for i in range(4):
        center = floor+(i+.5)*height/4
        absorber(m, side*861.1, center, 91.8, height/4-1.08, -48.6, True)
        # Giunzione intermedia con tratto accessibile in corrispondenza della presa.
        x = side*973
        half = height/8-.67
        if i == 1:
            vent(m, x, center)
            for s in (-1, 1):
                absorber(m, x, center+s*(half+19.4)*.5, 112, half-19.4, -47.96, False)
        else:
            absorber(m, x, center, 112, 2*half, -47.96, False)
        # Clip nere a scatto sulla guida di servizio. Il profilo rimane opaco.
        for h in (-63, 63):
            m.box(felt, (side*912, -46, center+h), (6.2, 10.6, 6), .79, .37, 1, front)
            m.box(fabric, (side*912, -49, center+h), (2.7, 2.1, .7), .48, 0, 2, front)
    for x in (908.5, 915.5, 1031, 1037):
        m.box(felt, (side*x, -44, floor+height*.5), (1.87, 9.1, height), .55, .23)
    m.box(wood, (side*926, -45, floor+5), (221, 10, 10), 1.28, .52, 4)


def build(name):
    m = Model()
    uv_map = []
    reveal(m, uv_map)
    for side in (-1, 1):
        absorbers(m, side)
    # Pannelli a filo sopra il vano. I due angoli sono chiusi dietro al profilo
    # curvo per impedire infiltrazioni di luce nel raccordo.
    m.box(felt, (0, -24, 715), (2078, 24, 26), 3, 1.2)
    for i in range(-5, 6):
        m.box(fabric, (i*188.8, -41, 715.65), (187.82, 25.8, 10.5), 3.36, 2.54, 6, front)
    for side in (-1, 1):
        # Il pezzo di chiusura segue il raggio della spalla esterna.
        border = []
        for j in range(25):
            a = j*pi/48
            border.append((side*(746+67.6*cos(a)), 636+67.6*sin(a)))
        border += [(side*814, 703.6), (side*814, 636)]
        if side > 0:
            border.reverse()
        m.loft(fabric, [[(x, y, z) for x, z in border] for y in (-24, -45.4)], False)
    m.collision((0, -26, 703), (1740, 39, 49))
    model = m.finish(name, 29000)
    coords = model.data.uv_layers[0].data
    for start, u, v in uv_map:
        index = start
        for a, b in zip(u, u[1:]):
            for lo, hi in zip(v, v[1:]):
                loops = model.data.polygons[index].loop_indices
                for loop, point in zip(loops, ((a, lo), (a, hi), (b, hi), (b, lo))):
                    coords[loop].uv = point
                index += 1
    return model


if __name__ == "__main__":
    export_static(__file__, build)
