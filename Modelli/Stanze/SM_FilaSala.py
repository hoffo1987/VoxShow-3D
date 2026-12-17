"""Indicatore di fila. Origine sulla pedana, fronte verso la corsia, retro sul perno della poltrona."""

from math import cos, sin, pi, dist
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


oak, walnut, alloy = "MI_Legno", "MI_Noce", "MI_Ottone"
black, rubber, lens, felt = "MI_Tela", "MI_Metallo", "MI_Opale", "MI_Petrolio"
front = (90, 0, 0)


def rounded(width, height, radius, steps):
    """Contorno antiorario con raccordi tangenti ai quattro lati."""
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for j in range(steps+1):
            a = (i+j/steps)*pi/2
            yield (sx*(width/2-radius)+radius*cos(a), sy*(height/2-radius)+radius*sin(a))


def frame(m, slot, z, profile, steps=5):
    """Ghiera a sezione chiusa. La sede interna è aperta verso la corsia."""
    m.loft(slot, [[(x, y, z+h) for x, h in rounded(w, height, r, steps)]
                  for y, w, height, r in profile], closed=True)


def screw(m, x, y, z, scale=1):
    # La testa raccordata ha un vero incavo esagonale con fondo annerito.
    m.collar(black, (x, y+.038*scale, z), (0, 1, 0), .54*scale, .378*scale, .16*scale, 12)
    head = []
    for depth, radius in [(.14, .384), (-.03, .41), (-.126, .369), (-.164, .28),
                          (-.164, .195), (-.122, .16), (.014, .16)]:
        row = []
        for j in range(12):
            a = j*pi/6
            r = radius*scale*(cos(pi/6) if radius < .2 and j%2 else 1)
            row.append((x+r*cos(a), y+depth*scale, z+r*sin(a)))
        head.append(row)
    # Fondo dell’impronta arretrato rispetto al bordo satinato.
    m.loft(alloy, head, False)
    cap = m.faces.pop()
    m.surface.pop()
    center = len(m.vertices)
    m.vertices.append((m.vertices[cap[0]]+m.vertices[cap[6]])*.5)
    for i, index in enumerate(cap):
        m.face((index, cap[(i+1)%12], center), black)


def support(m):
    # Suola antivibrante e piastra. I due fissaggi posteriori restano accessibili.
    m.box(rubber, (0, 1.53, .36), (32.6, 10.74, .72), 2.35, .21, 5)
    m.box(alloy, (0, 1.53, 1.08), (32.1, 10.22, .98), 2.24, .26, 5)
    m.box(black, (0, .48, 1.86), (28.2, 6.93, .71), 1.74, .22, 4)
    for s in (-1, 1):
        m.collar(rubber, (s*11.85, 5.12, 1.63), (0, 0, 1), 1.02, .67, .22, 14)
        m.tube(alloy, [(s*11.85, 5.12, z, r) for z, r in [(1.48, .69), (1.79, .76), (1.99, .57)]], 14)
        m.rod(black, (s*11.85, 5.12, 1.97), (s*11.85, 5.12, 2.01), .285, 6)
    # Montante con spalle raccordate. Sopra il piede arretra per lasciare libero il fianco.
    levels = [(1.95, 25.8, -2.37, 3.73, 1.71), (2.31, 26.65, -2.55, 3.92, 1.89),
              (3.17, 26.8, -2.59, 3.83, 1.93), (4.72, 26.12, -2.42, 3.43, 1.86),
              (7.14, 25.79, -2.32, 2.52, 1.62), (10.4, 26.4, -2.32, 1.44, 1.39),
              (13.5, 28.1, -2.36, 1.08, 1.31), (18.2, 30.41, -2.41, 1.03, 1.29),
              (22, 31.18, -2.41, 1.03, 1.29), (29, 31.46, -2.41, 1.03, 1.29),
              (35, 31.08, -2.41, 1.03, 1.29), (37.42, 30.4, -2.4, 1.03, 1.29),
              (39.14, 28.91, -2.36, 1.03, 1.29), (40.57, 25.7, -2.27, .98, 1.25),
              (41.19, 22.31, -2.06, .82, 1.18), (41.53, 16.77, -1.78, .54, .83),
              (41.65, 12.35, -1.39, .16, .64)]
    shell = [[(x, y+(a+b)*.5, z) for x, y in rounded(w, b-a, r, 5)]
             for z, w, a, b, r in levels]
    grain = [0.]
    for p, q in zip(shell[8], shell[8][1:]+shell[8][:1]):
        grain.append(grain[-1]+dist(p, q)/100)
    start = len(m.faces)
    m.loft(walnut, shell)
    # Contropiastra in rovere e tampone sull'asse della poltrona.
    m.box(oak, (0, 1.03, 23.8), (17.9, 15.5, .82), 2.1, .24, 4, front)
    m.rod(rubber, (0, .99, 38), (0, 1.35, 38), 3.08, 24)
    m.collar(alloy, (0, 1.41, 38), (0, 1, 0), 2.97, 2.26, .43, 24)
    m.rod(black, (0, 1.32, 38), (0, 1.468, 38), 2.05, 20)
    return start, [z/100 for z, *_ in levels], grain


def plate(m):
    # La lettera in C++ dista 1,3 mm dal fondo della targhetta.
    m.box(felt, (0, -2.46, 28), (28.24, 22.37, .88), 4.22, .28, 6, front)
    m.box(black, (0, -3.04, 28), (24.3, 18.94, .76), 2.66, .22, 6, front)
    frame(m, rubber, 28, [(-2.51, 27.66, 21.84, 3.92), (-3.15, 27.66, 21.84, 3.92),
                          (-3.48, 27.21, 21.36, 3.71), (-3.48, 22.77, 17.68, 2.54),
                          (-3.1, 22.77, 17.68, 2.54)])
    frame(m, alloy, 28, [(-3.12, 26.84, 21.08, 3.64), (-3.59, 26.84, 21.08, 3.64),
                         (-3.89, 26.55, 20.78, 3.5), (-3.98, 26.14, 20.37, 3.3),
                         (-3.98, 23.6, 18.78, 2.96), (-3.89, 23.14, 18.32, 2.73),
                         (-3.48, 22.68, 17.86, 2.5), (-3.12, 22.68, 17.86, 2.5)], 7)
    for s in (-1, 1):
        for h in (-5.85, 5.85):
            screw(m, s*12.36, -3.98, 28+h, .86)


def courtesy(m):
    # Lente rivolta al gradino. La schermatura copre il bordo superiore luminoso.
    m.box(black, (0, -2.59, 10.11), (23.3, 7.16, 1.02), 1.72, .29, 5, front)
    frame(m, rubber, 10.25, [(-2.76, 22.91, 6.25, 1.56), (-3.47, 22.91, 6.25, 1.56),
                             (-3.86, 22.49, 5.86, 1.41), (-3.91, 20.14, 3.65, .86),
                             (-3.37, 19.88, 3.47, .77), (-2.76, 19.88, 3.47, .77)])
    m.box(lens, (0, -3.28, 10.24), (20.01, 3.42, .97), .68, .28, 6, (110, 0, 0))
    m.box(alloy, (0, -3.75, 12.69), (22.81, 2.39, .95), .82, .26, 5)
    m.box(black, (0, -4.31, 12.13), (20.7, 1.16, .38), .41, .14, 4)
    # Feritoia inferiore, risvolto in lamiera e viti laterali.
    m.box(black, (0, -3.81, 7.66), (18.7, .68, .4), .21, .08, 3, front)
    frame(m, rubber, 7.66, [(-3.65, 19.5, 1.14, .39), (-4.2, 19.5, 1.14, .39),
                            (-4.39, 19.18, .99, .32), (-4.39, 18.5, .61, .22),
                            (-3.97, 18.5, .61, .22)], 4)
    for i in range(-2, 3):
        m.box(black, (i*3.23, -4.1, 7.66), (.14, .38, .68))
    m.box(alloy, (0, -3.55, 7.04), (19.8, .26, 1.09), .11, .049, 3, front)
    for s in (-1, 1):
        screw(m, s*10.67, -3.84, 10.25, .79)


def build(name):
    m = Model()
    start, heights, grain = support(m)
    plate(m)
    courtesy(m)
    m.collision((0, -.38, 21), (29.5, 5.7, 41.8))
    model = m.finish(name, 16000)
    # L'impiallacciatura gira sui due fianchi senza stacchi nella vena del noce.
    uv = model.data.uv_layers[0].data
    for lo, hi in zip(heights, heights[1:]):
        for a, b in zip(grain, grain[1:]):
            loops = model.data.polygons[start].loop_indices
            for index, point in zip(loops, ((lo, a), (lo, b), (hi, b), (hi, a))):
                uv[index].uv = point
            start += 1
    return model


if __name__ == "__main__":
    export_static(__file__, build)
