"""Banco dell'accoglienza con registro, campanello e biglietti. Quote in cm."""

import sys
from math import cos, pi, sin, tau
from pathlib import Path

from mathutils import Euler, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


WOOD, DARK, BRASS = "MI_Noce", "MI_Metallo", "MI_Ottone"
STONE, PAPER, TEAL, RED = "MI_Ceramica", "MI_Avorio", "MI_Smalto", "MI_Argilla"
CORNERS = ((74, 13.5), (-74, 13.5), (-74, -13.5), (74, -13.5))
TOP = 104.


def rim(z, radius, steps=12):
    return [(x+radius*cos(a), y+radius*sin(a), z)
            for i, (x, y) in enumerate(CORNERS)
            for a in ((i+j/steps)*pi/2 for j in range(steps+1))]


def flutes():
    # Una doga ogni 4,1 cm circa. Il passo cambia di poco sui fianchi per
    # portare sempre un giunto all'inizio e alla fine del quarto di cerchio.
    section = ((0, 17.76), (.07, 17.89), (.18, 18.52),
               (.5, 18.85), (.82, 18.52), (.93, 17.89))
    for i, (x, y) in enumerate(CORNERS):
        for j in range(7):
            for d, r in section:
                a = (i+(j+d)/7)*pi/2
                yield x+r*cos(a), y+r*sin(a), cos(a), sin(a)
        end_x, end_y = CORNERS[(i+1) % 4]
        count = 36 if y == end_y else 6
        angle = (i+1)*pi/2
        for j in range(count):
            for d, r in section:
                t = (j+d)/count
                yield x+(end_x-x)*t+r*cos(angle), y+(end_y-y)*t+r*sin(angle), cos(angle), sin(angle)


def cabinet(m):
    def band(slot, *profile):
        m.loft(slot, [rim(*p) for p in profile])

    # Battuta arretrata per i piedi e due fasce tornite a protezione delle doghe.
    band(DARK, (0, 13.7), (.75, 14.1), (9.1, 14.1))
    band(BRASS, (1.72, 14), (2, 14.38), (8.53, 14.38), (8.71, 14))
    band(WOOD, (8.8, 14), (9.42, 17.97), (9.98, 18.78), (10.7, 19.08),
         (12.52, 19.08), (12.78, 18.87))
    band(BRASS, (12.7, 18.86), (12.94, 19.14), (13.47, 19.14), (13.73, 18.91))
    # Dorso e labbri sono chiusi. Le scanalature sono nel profilo e producono
    # vere ombre radenti anche sulla curva all'estremità del banco.
    edge = list(flutes())
    start = len(m.faces)
    m.loft(WOOD, [[(x-d*nx, y-d*ny, z) for x, y, nx, ny in edge]
                  for z, d in ((13.5, 0), (93.9, 0), (93.9, .7), (13.5, .7))], closed=True)
    band(BRASS, (93.67, 18.92), (93.9, 19.14), (94.62, 19.14), (94.85, 18.92))
    band(WOOD, (94.8, 18.95), (95.11, 19.13), (96.37, 19.13),
         (97.05, 18.82), (97.44, 17.83), (98.91, 17.83))
    band(BRASS, (98.28, 17.8), (98.61, 20.83), (99.25, 21), (99.53, 20.84))
    # Raccordo del bordo sotto il piano. I centri degli archi coincidono
    # con quelli del mobile anche nel tratto a sbalzo.
    band(STONE, (99.42, 20.74), (99.58, 21.64), (99.86, 22.35),
         (100.32, 22.79), (100.98, 23), (103.39, 23), (103.8, 22.8), (TOP, 22.39))
    return start, len(edge)


def place(m, first, center, tilt=0, yaw=0):
    rotation = Euler((tilt*pi/180, 0, yaw*pi/180)).to_matrix()
    m.vertices[first:] = [Vector(center) + rotation @ p for p in m.vertices[first:]]


def register_book(m):
    first = len(m.vertices)
    m.box(TEAL, (0, 0, .28), (47, 32, .56), 1.21, .18, 4)
    m.rod(TEAL, (0, -15.62, 1.02), (0, 15.62, 1.02), .92, 24)
    # Le pagine si alzano ai lati della legatura. Le righe di stampa
    # iniziano dopo la curva e restano aderenti alla carta.
    for sign in (-1, 1):
        profile = [(sign*x, h) for x, h in ((.22, 1.94), (.8, 2.19), (1.59, 2.34),
                                           (2.37, 2.31), (4.11, 2.14), (22.52, 2.14))]
        m.loft(PAPER, [[(x, -15.31, .54), (x, 15.31, .54), (x, 15.31, h), (x, -15.31, h)]
                       for x, h in sorted(profile)])
        m.box(RED, (13.19*sign, 12.59, 2.17), (17.43, .52, .08))
        for x in (8, 17.84):
            m.box(RED, (x*sign, -.79, 2.17), (.095, 25.76, .07))
        for j in range(9):
            y = 11.84-3.18*j
            m.box(DARK, (13.19*sign, y, 2.16), (17.43, .078, .06))
            if j < (7 if sign < 0 else 3):
                m.rod(TEAL, (6.2*sign, y-1.6, 2.12), (6.2*sign, y-1.6, 2.2), .58, 10)
                # Tratti di penna delle righe firmate.
                m.tube(TEAL, [(sign*(9+x), y-1.6+k*(1-.13*(j % 4)), 2.19, .092)
                              for x, k in ((0, .19), (1.2, -.5), (3, .64),
                                           (2.83, -.41), (4.1, .32), (5.36+.7*(j % 3), -.15))], 6)
    for i in range(3):
        m.box((RED, TEAL, BRASS)[i], (23.14, 8-i*5, 1.8-.3*i), (2.6, 3.4, .14), .41)
    m.box(RED, (-3.82, -16.68, .68), (1.27, 4.12, .13), .13)
    place(m, first, (1, -8, TOP), yaw=-8)

    # Stilografica appoggiata al lato del registro, clip sotto il cappuccio.
    first = len(m.vertices)
    m.tube(TEAL, [(0, y, .63, r) for y, r in
                  ((-7.7, .15), (-7.16, .42), (-4.2, .54), (2.1, .54), (2.35, .57))], 16)
    m.rod(BRASS, (0, 2.18, .63), (0, 2.61, .63), .61, 16)
    m.tube(DARK, [(0, y, .63, r) for y, r in ((2.54, .62), (7.02, .63), (7.48, .43))], 16)
    m.tube(BRASS, [(0, y, z, .1) for y, z in ((3.42, 1.24), (3.61, 1.49),
                                              (6.85, 1.49), (7, 1.19))], 8)
    place(m, first, (30, -12, TOP), yaw=-16)


def bell(m):
    # Il battente è separato dalla calotta da una boccola scura.
    def turn(slot, profile, n=32):
        m.tube(slot, [(58, -14, TOP+z, r) for z, r in profile], n)

    turn(DARK, [(0, 7.3), (.33, 7.78), (.92, 7.78), (1.38, 7.21),
                (1.65, 6.85), (1.88, 5.84), (2.21, 4.93)])
    turn(BRASS, [(.88, 7.76), (1, 7.83), (1.25, 7.64), (1.29, 7.2)])
    turn(BRASS, [(2.17, 5.78), (2.32, 6.72), (2.61, 6.81), (2.85, 6.58),
                 (3.77, 6), (5.28, 5.48), (6.35, 4.8), (7.16, 3.72),
                 (7.61, 2.37), (7.73, 1.1)], 48)
    turn(DARK, [(7.66, 1.27), (7.93, 1.35), (8.11, .96)], 24)
    turn(BRASS, [(8, .61), (9.74, .61), (10, 1.45), (10.22, 1.67),
                 (10.56, 1.67), (10.82, 1.36), (10.93, .6)], 24)


def tickets(m):
    # Tre mazzetti appoggiati allo schienale, talloncino forato e bobina.
    m.box(WOOD, (48, 15, TOP+1), (42, 15, 2), 1.1, .26)
    m.box(WOOD, (48, 15.58, TOP+5), (41, 1.77, 8.6), .6, .17, rotation=(-19, 0, 0))
    m.box(BRASS, (48, 8.61, TOP+2.7), (41.3, 1.86, 2.26), .78, .24)
    for i, slot in enumerate((TEAL, RED, TEAL)):
        first = len(m.vertices)
        m.box(PAPER, (0, 0, 0), (11.54, 14.2, 3.6), .46, .14)
        m.box(slot, (0, 4.88, 1.83), (11.54, 2.44, .1))
        m.box(slot, (0, -3.72, 1.83), (10.36, .35, .1))
        m.rod(slot, (0, .53, 1.79), (0, .53, 1.91), 2.55, 24)
        for j in range(5):
            a = tau*j/5
            x, y = 1.51*sin(a), .53+1.51*cos(a)
            m.rod(PAPER, (x, y, 1.89), (x, y, 1.97), .68, 10)
        for j in range(-4, 5):
            m.box(slot, (1.19*j, -4.74, 1.83), (.66, .18, .1))
        place(m, first, (35+13*i, 14.12, TOP+9.1), tilt=71)


def build(name):
    m = Model()
    first, count = cabinet(m)
    register_book(m)
    bell(m)
    tickets(m)

    # Due convessi seguono i raccordi, senza angoli invisibili alla quota
    # delle ginocchia. Gli oggetti sul banco restano scenografici.
    for index, profile in enumerate((((0, 14), (10, 19), (98.8, 19)), ((98.8, 22.8), (TOP, 22.8)))):
        hull = Model()
        hull.loft(WOOD, [rim(z, r, 5) for z, r in profile])
        hull.finish(f"UCX_{name}_{index:02}", 160).data.materials.clear()

    obj = m.finish(name, 18000)
    # La venatura corre verticalmente sulle doghe, senza ripartire agli
    # angoli. Sviluppo della circonferenza sul secondo asse della texture.
    uv = obj.data.uv_layers.active
    v = 0.
    for face in obj.data.polygons[first:first+count]:
        i, j, k, h = face.vertices
        end = v + (m.vertices[j]-m.vertices[i]).length/100
        for corner, vert, t in zip(face.loop_indices, (i, j, k, h), (v, end, end, v)):
            uv.data[corner].uv = (m.vertices[vert].z/100, t)
        v = end
    return obj


if __name__ == "__main__":
    export_static(__file__, build)
