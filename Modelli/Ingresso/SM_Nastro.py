"""Panca in rovere curvato. Le fibre accompagnano i due raccordi tra seduta e fianchi."""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def path():
    # Mezzeria della tavola. L'anima è spessa 8,5 cm, raggi 11,75 e 3,25 cm.
    yield -119.75, 0, -1, 0
    for side in (-1, 1):
        for i in range(17):
            a = (i/16 - (side < 0))*pi/2
            yield side*112.25 + 7.5*sin(a), 34.25 + 7.5*cos(a), sin(a), cos(a)
    yield 119.75, 0, 1, 0


def section():
    # Il bordo arrotondato evita la lama sul davanti. La giunzione delle UV
    # corre sotto la panca, in mezzo alla parte piana nascosta alla vista.
    yield 0, -4.25
    for index, (y, z) in enumerate(((24.25, -3), (24.25, 3), (-24.25, 3), (-24.25, -3))):
        for i in range(7):
            a = (index-1+i/6)*pi/2
            yield y + 1.25*cos(a), z + 1.25*sin(a)


def build(name):
    m = Model()
    profile = list(section())
    rings = [[(x+dx*h, y, z+dz*h) for y, h in profile] for x, z, dx, dz in path()]
    m.loft("MI_Legno", rings)
    m.collision((0, 0, 41.75), (240, 51, 8.5))
    for sign in (-1, 1):
        m.collision((sign*119.75, 0, 18.75), (8.5, 51, 37.5))
    obj = m.finish(name, 5000)

    # La lunghezza si misura su ogni fibra, così il lato interno della piega
    # riceve meno legno di quello esterno. Mantieni l'ultima V sui due vertici
    # della cucitura. Le due teste a terra conservano la proiezione piana.
    data = obj.data
    uv = data.uv_layers.active
    n = len(profile)
    u = [0.] * n
    v = [0.]
    for i in range(n):
        v.append(v[-1] + (m.vertices[(i+1) % n] - m.vertices[i]).length/100)
    for k in range(1, len(rings)):
        prev = (k-1)*n
        end = [u[i] + (m.vertices[prev+n+i]-m.vertices[prev+i]).length/100 for i in range(n)]
        for i in range(n):
            j = (i+1) % n
            span = ((u[i], v[i]), (u[j], v[i+1]), (end[j], v[i+1]), (end[i], v[i]))
            for corner, coord in zip(data.polygons[prev+i].loop_indices, span):
                uv.data[corner].uv = coord
        u = end
    return obj


if __name__ == "__main__":
    export_static(__file__, build)
