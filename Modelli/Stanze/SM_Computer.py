"""Terminale da studio con tastiera, mouse e superficie video da 60 × 33,75 cm."""

import sys
from math import cos, radians, sin, tau
from pathlib import Path
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def legend(m, slot, local, x, y, glyph):
    # Stampa dei tasti su griglia 3 × 5. Ogni tratto è una striscia di inchiostro
    # nello stesso spazio inclinato del copritasto, 0,25 mm sopra la superficie.
    # I punti sono numerati da sinistra a destra, a partire dall'angolo in basso.
    lines = {
        "Q": "02ec0 42", "W": "c042e", "E": "ec02 68", "R": "0ce86 72",
        "T": "ce d1", "Y": "c7e 71", "U": "c02e", "I": "d1", "O": "02ec0",
        "P": "0ce86", "A": "09db2 68", "S": "ec6820", "D": "0cdb510", "F": "0ce 68",
        "G": "ec0287", "H": "c0 e2 68", "J": "e213", "K": "c0 e62", "L": "c02",
        "Z": "ce02", "X": "c2 e0", "C": "ec02", "V": "c1e", "B": "0cdb7510 67",
        "N": "0c2e", "M": "0c7e2", "1": "9d1", "2": "ce8602", "3": "ce20 68",
        "4": "c68 e2", "5": "ec6820", "6": "ec0286", "7": "ce0", "8": "ce20c 68",
        "9": "86ce20", "0": "ce20c",
    }

    def point(label):
        row, col = divmod(int(label, 16), 3)
        return (col-1)*.243, (row-2)*.185

    for path in lines[glyph].split():
        for a, b in zip(path, path[1:]):
            u, v = point(a)
            p, q = point(b)
            k = .052/((p-u)**2 + (q-v)**2)**.5
            dx, dy = (p-u)*k, (q-v)*k
            start = len(m.vertices)
            for i, j in ((u-dx+dy, v-dy-dx), (p+dx+dy, q+dy-dx),
                         (p+dx-dy, q+dy+dx), (u-dx-dy, v-dy+dx)):
                m.vertices.append(Vector(local(x+i, y+j, 1.255)))
            m.face(range(start, start+4), slot)


def keyboard(m, dark, steel, brass):
    # Scocca a cuneo, fianchi in alluminio. Il bordo basso guarda il doppiatore.
    tilt = 4
    c, s = cos(radians(tilt)), sin(radians(tilt))

    def local(x, y, z):
        return (x-4, y*c-z*s-19, 1.03+y*s+z*c)

    m.box(dark, local(0, 0, 0), (36.8, 13.4, 1.12), 1.2, .28, 3, (tilt, 0, 0))
    for side in (-1, 1):
        m.box(steel, local(side*18.1, 0, 0), (.65, 12.2, 1.15), .29, .1, 1, (tilt, 0, 0))
        m.box(dark, (side*11-4, -14, .45), (4.4, 1.3, .9), .45)
    # I tasti si allargano alla base e hanno una vera fuga tra le file.
    rows = (
        [1.4, 1.25, 1.25, 6, 1.25, 1.25, 1.1, 1, 1, 1],
        [2.4] + [1]*10 + [2.1, 1, 1.5],
        [1.8] + [1]*11 + [2.2, 1, 1],
        [1.5] + [1]*12 + [1.5, 1, 1],
        [1]*13 + [2, 1, 1],
    )
    for row, widths in enumerate(rows):
        letters = ("", " ZXCVBNM", " ASDFGHJKL", " QWERTYUIOP", " 1234567890")[row]
        x = -sum(widths)*.98
        y = (row-2)*1.98-.7
        for key, width in enumerate(widths):
            w = width*.98
            slot = brass if row == 2 and width == 2.2 else dark
            if row == 0 and key >= 7:
                slot = steel
            # Spigoli morbidi e profilo rastremato dei copritasti.
            rings = []
            for d, h in ((.07, .51), (.085, .68), (.21, 1.16), (.25, 1.21), (.31, 1.23)):
                ring = []
                for corner, (i, j) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
                    for step in range(4):
                        a = (corner+step/3)*tau/4
                        ring.append(local(x+w+i*(w-d-.18)+.18*cos(a), y+j*(.81-d)+.18*sin(a), h))
                rings.append(ring)
            m.loft(slot, rings)
            if key < len(letters) and letters[key] != " ":
                legend(m, "MI_Avorio", local, x+w-.13, y+.08, letters[key])
            x += 2*w
    for i in range(12):
        m.box(brass if i == 0 else dark, local((i-5.5)*2.12-4, 5.1, .77),
              (1.84, 1.26, .6), .18, .07, 3, (tilt, 0, 0))
    for i in range(3):
        m.box(steel, local(11+i*1.6, 5.15, .58), (1, .24, .12), rotation=(tilt, 0, 0))


def mouse(m, dark, steel, brass):
    pad_start = len(m.vertices)
    m.box(dark, (23.2, -16.3, .11), (16.3, 18.7, .22), 2.45, steps=4)
    m.box(steel, (23.2, -16.3, .23), (16.1, 18.5, .07), 2.35, steps=4)
    m.box(dark, (23.2, -16.3, .27), (15.89, 18.29, .07), 2.24, steps=4)
    start = len(m.vertices)
    # La gobba è arretrata verso il palmo e scende sotto l'indice.
    profiles = ((0, 2.55, 4.93, 0), (.32, 3.17, 5.41, 0), (.54, 3.22, 5.48, 0),
                (1.1, 3.19, 5.44, 0), (2.12, 3.1, 4.75, -.25),
                (3.17, 2.66, 3.32, -.88), (3.81, 1.71, 2.12, -1.31),
                (4.07, .83, 1, -1.47))
    m.loft(dark, [[(23+w*cos(i*tau/48), -19+dy+l*sin(i*tau/48), h)
                   for i in range(48)] for h, w, l, dy in profiles])
    m.rod(brass, (22.68, -16.9, 2.68), (23.32, -16.9, 2.68), .74, 32)
    for i in range(18):
        a = i*tau/18
        y, z = -16.9+.74*sin(a), 2.68+.74*cos(a)
        m.rod("MI_Tela", (22.72, y, z), (23.28, y, z), .062, 8)
    m.tube(steel, [(23, -13.6, .9, .07), (23, -14.5, 2.3, .07),
                   (23, -15.7, 2.87, .07), (23, -16.42, 3.07, .07)], 5)
    for v in m.vertices[start:]:
        v.z += .305
    for v in m.vertices[pad_start:]:
        v.x += 1.5


def build(name):
    m = Model()
    dark, steel, brass = "MI_Metallo", "MI_Alluminio", "MI_Ottone"
    front = (90, 0, 0)
    m.box(dark, (0, 0, .76), (32, 21, 1.52), 4, .45, 3)
    m.box(dark, (0, 4.75, 14), (9, 3.3, 26), 1.6, .44, 2)
    m.box(dark, (0, -1, 30), (63, 39, 3.9), 2.6, .8, 9, front)
    m.box(brass, (0, -.16, 30), (63.09, 39.09, .21), 2.63, .075, 9, front)
    m.box(dark, (0, -2.97, 31), (60.86, 34.58, .34), .86, .14, 3, front)
    m.box("MI_Schermo", (0, -3.1, 31), (60, 33.75, .25), .53, rotation=front)
    m.rod(brass, (26, -2.9, 12.35), (26, -3.35, 12.35), 1.04, 20)
    m.rod(dark, (26, -3.32, 12.35), (26, -3.47, 12.35), .77, 20)
    m.box(steel, (26, -3.48, 12.63), (.14, .64, .06), rotation=front)
    # Piedistallo, snodo inclinabile e feritoie di raffreddamento.
    m.box(steel, (0, 0, 1.48), (30.4, 19.4, .44), 3.55, .18, 3)
    m.box(dark, (0, 4.75, 2.2), (11, 5, 1.3), 2, .4)
    m.box(dark, (0, 2.47, 29), (43, 26, 4.2), 3, 1.2, 1, front)
    m.rod(dark, (-5.35, 5, 26), (5.35, 5, 26), 2.36, 16)
    for side in (-1, 1):
        m.rod(steel, (5.3*side, 5, 26), (5.62*side, 5, 26), 1.63, 16)
        m.box(steel, (side*14, 4.59, 35.5), (10.6, 4, .28), .89, rotation=front)
        for i in range(4):
            m.box(dark, (side*14, 4.72, 34.24+.84*i), (9.74, .56, .17), rotation=front)
    for i in range(36):
        m.box("MI_Tela", (-27+.45*i, -2.96, 12.32), (.24, 1.58, .08), .11, steps=3, rotation=front)
    # Sottile firma ad onda sonora e spia di alimentazione.
    for i, h in enumerate((.39, .84, 1.29, .72, .42, 1.62, .91, .54, .29)):
        m.box(brass, ((i-4)*.43, -2.98, 12.33), (.26, h, .09), .12, steps=3, rotation=front)
    m.rod("MI_Opale", (23.34, -2.88, 12.35), (23.34, -3.08, 12.35), .16, 24)
    # Taglio ramato sotto il vetro e rotelle di regolazione nel bordo inferiore.
    m.box(brass, (0, -2.98, 13.42), (57.6, .09, .12), rotation=front)
    for x in (13, 16, 19):
        m.rod(steel, (x, -2.89, 12), (x, -3.32, 12), .66, 32)
        m.collar(dark, (x, -3.05, 12), (0, 1, 0), .78, .62, .29, 32)
    # Due cavi scendono dalle prese dietro il vetro e spariscono nel passacavi sinistro.
    for i in range(2):
        x = -12.4-3*i
        m.box(dark, (x, 5.61, 20.34), (2.1, 2.84, 3.1), .46, .21, 4)
        m.tube("MI_Tela", [(u, v+i*.74, z, .29) for u, v, z in
                          ((x, 5.26, 19.52), (x, 6.1, 14), (x-.7, 7.3, 7.3),
                           (x-2, 10.1, 3.28), (x-4, 12.51, 1.1), (-23, 14, .36),
                           (-31, 15, .37), (-37, 16, .69), (-40.5, 17.1, 1.54),
                           (-42, 17.4, 1.24), (-42.6, 17.47, .1))], 12)
    keyboard(m, dark, steel, brass)
    mouse(m, dark, steel, brass)
    return m.finish(name, 65000)


if __name__ == "__main__":
    export_static(__file__, build)
