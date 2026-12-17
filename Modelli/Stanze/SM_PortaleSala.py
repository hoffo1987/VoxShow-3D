"""Portale della sala di proiezione. Feltro, assorbitori in tessuto e profili in noce."""

import sys
from math import cos, sin, pi, dist
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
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

    # Telaio arretrato, spalle rivestite, battuta in noce inserita nel profilo nero.
    sweep(felt, [(0, -15), (26, -15), (26, -30), (0, -30)])
    sweep(felt, [(0, -29), (10.4, -29), (10.4, -49.7), (1, -49.7), (0, -48.7)])
    sweep(wood, [(2.6, -49), (8.6, -49), (8.6, -52.1), (8.4, -52.63),
                 (7.94, -53), (3.15, -53), (2.72, -52.69), (2.6, -52.1)])
    sweep(felt, [(17.6, -46), (19.8, -46), (19.8, -49.4), (19.3, -50), (17.6, -50)])
    # La luce è rivolta verso il risvolto. Lo schermo opalino resta indietro
    # rispetto al bordo e l'altro fianco della gola è in tessuto scuro.
    sweep(diffuser, [(10.25, -30), (16.9, -30), (16.9, -33.2),
                     (16.45, -33.7), (10.25, -39.7)])
    sweep(felt, [(16, -29), (26, -29), (26, -46.6), (17.7, -46.6),
                 (16.7, -46.4), (16.15, -45.7), (16, -44.8)])


def vent(m, x, z):
    """Sportello di ispezione con lamelle inclinate su un fondo di feltro."""
    m.box(felt, (x, -46.6, z), (88, 38, 6), 2.8, 1, 5, front)
    # Il bordo del telaio trattiene le lamelle. La gola interna resta in ombra.
    for sign in (-1, 1):
        m.box(fabric, (x+sign*41.4, -48.6, z), (4.4, 36, 5.2), .75, .37, 4, front)
        m.box(fabric, (x, -48.3, z+sign*17.65), (78.6, 1.94, 5), .55, .28, 4, front)
        for h in (-14, 14):
            u = x+sign*41.4
            m.tube(felt, [(u, -51, z+h, .86), (u, -51.4, z+h, .85),
                          (u, -51.52, z+h, .69)], 12)
            m.box(fabric, (u, -51.49, z+h), (.89, .14, .12), rotation=front)
    for i in range(-5, 6):
        m.box(fabric, (x, -49.9, z+2.9*i), (79.8, 4.55, .83),
              .39, .16, 3, (21, 0, 0))


def absorbers(m, side):
    # Campi assorbenti a tutta altezza, arretrati alle estremità.
    top = 702
    height = top-floor
    m.box(felt, (side*926, -25, floor+height*.5), (226, 31, height), 3.2, 1.15)
    for i in range(4):
        center = floor+(i+.5)*height/4
        m.box(fabric, (side*861.1, -42, center), (91.8, height/4-1.08, 10.8),
              4.7, 2.65, 6, front)
        # Giunzione intermedia con tratto accessibile in corrispondenza della presa.
        x = side*973
        half = height/8-.67
        if i == 1:
            vent(m, x, center)
            for s in (-1, 1):
                m.box(fabric, (x, -43.2, center+s*(half+9.7)), (112, 2*half-19.4, 11),
                      3.85, 1.58, 5, front)
        else:
            m.box(fabric, (x, -43.2, center), (112, 2*half, 11), 3.85, 1.58, 5, front)
        # Clip nere a scatto sulla guida di servizio. Il profilo rimane opaco.
        for h in (-63, 63):
            m.box(felt, (side*912, -46, center+h), (6.2, 10.6, 6), .79, .37, 3, front)
            m.box(fabric, (side*912, -49, center+h), (2.7, 2.1, .7), .48, .19, 3, front)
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
