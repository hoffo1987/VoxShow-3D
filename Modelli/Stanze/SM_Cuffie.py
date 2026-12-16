"""Cuffie circumaurali sul supporto da banco. Il padiglione sinistro porta il cavo."""

import sys
from math import cos, pi, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


BLACK = "MI_Metallo"
BRASS = "MI_Ottone"
WOOD = "MI_Legno"
FELT = "MI_Tela"
STEEL = "MI_Alluminio"
CENTER = 15.15


def stand(m):
    # Disco di base appesantito e albero che entra in una sella in noce.
    m.tube(BLACK, [(0, 0, z, r) for z, r in (
        (0, 8.95), (.12, 9.18), (.32, 9.28), (.91, 9.28),
        (1.13, 9.11), (1.24, 8.82))], 72)
    m.collar(BRASS, (0, 0, .66), (0, 0, 1), 9.31, 9.21, .19, 72)
    m.tube(WOOD, [(0, 0, z, r) for z, r in (
        (1.21, 8.89), (1.44, 8.87), (1.53, 8.74), (1.58, 8.59))], 72)
    m.collar(BRASS, (0, 0, 1.56), (0, 0, 1), 8.23, 8.06, .12, 72)
    m.tube(BLACK, [(0, 0, z, r) for z, r in (
        (1.49, 2.92), (1.83, 2.92), (2.12, 2.65), (2.67, 1.77),
        (3.17, 1.33), (3.85, 1.2), (25.98, 1.2), (26.26, 1.46),
        (26.68, 1.83), (27.94, 1.83))], 40)
    for z in (4.11, 25.78):
        m.collar(BRASS, (0, 0, z), (0, 0, 1), 1.28, 1.15, .26, 40)
    # Impugnatura tornita e spalle raccordate sopra il piedistallo.
    m.tube(WOOD, [(0, 0, z, r) for z, r in (
        (4.32, 1.22), (4.63, 1.42), (5.03, 1.49), (7.4, 1.42),
        (9.17, 1.34), (11.93, 1.29), (12.27, 1.22))], 32)
    m.collar(BRASS, (0, 0, 12.15), (0, 0, 1), 1.31, 1.18, .24, 32)
    m.box(WOOD, (0, 0, 28.18), (6.36, 5.92, 1.49), 1.42, .62, 8)
    m.box(FELT, (0, 0, 29.31), (5.94, 5.54, .96), 1.34, .41, 8)
    for sign in (-1, 1):
        m.box(BLACK, (0, sign*2.89, 29.11), (4.6, .54, 2.36), .24, .17, 6)
        for i, size in enumerate((.27, .73, 1.22, .62, 1.07, .59, .25)):
            x = (i-3)*.44
            m.rod(BRASS, (x, sign*3.17, 29.07-size/2), (x, sign*3.17, 29.07+size/2), .121, 8)


def cup(m, side):
    # Le sezioni ovali ruotano intorno all'asse X. Il verso della sezione si
    # inverte a sinistra per lasciare sempre all'esterno le normali.
    def profile(slot, rings, closed=False, steps=56):
        sections = []
        for x, r in rings:
            section = []
            for i in range(steps):
                a = side*tau*i/steps
                # L'imbottitura si increspa verso i bordi della cucitura.
                pleat = .034*cos(21*a+.46*x)*sin(5*a) if slot == FELT else 0
                section.append((side*(x+pleat), r*cos(a), CENTER+1.156*r*sin(a)))
            sections.append(section)
        m.loft(slot, sections, closed=closed)

    profile(FELT, [(4.47, 3.14), (4.22, 3.48), (4.28, 3.89), (4.54, 4.24),
                   (4.86, 4.47), (5.24, 4.61), (5.49, 4.49), (5.73, 4.62),
                   (6.15, 4.54), (6.54, 4.17),
                   (6.72, 3.63), (6.69, 2.9), (6.36, 2.47), (5.81, 2.33),
                   (5.13, 2.42), (4.73, 2.71)], closed=True, steps=72)
    profile(BLACK, [(5.33, 4.5), (5.34, 4.65), (5.49, 4.73), (5.62, 4.65),
                    (5.65, 4.49)], closed=True, steps=72)
    profile(BLACK, [(6.33, 2.84), (6.51, 4.11), (6.81, 4.41), (7.18, 4.52),
                    (7.74, 4.46), (8.28, 4.23), (8.61, 3.89)])
    # La tela interna lascia un'ombra nella cavità ovale. La griglia è sotto il labbro del cuscinetto.
    profile(FELT, [(6.13, 2.21), (6.17, 2.42), (6.41, 2.49)], steps=40)
    profile(BLACK, [(6.19, 2.17), (6.06, 2.19), (6.05, 2.31), (6.24, 2.4)], closed=True, steps=40)
    for i in range(-5, 6):
        y = i*.366
        h = 1.156*(2.23**2-y*y)**.5
        m.rod(BLACK, (side*6.112, y, CENTER-h), (side*6.112, y, CENTER+h), .066, 6)
    profile(BRASS, [(7.21, 4.45), (7.24, 4.55), (7.39, 4.54), (7.43, 4.44)])
    profile(WOOD, [(7.87, 4.21), (8.32, 4.31), (8.72, 4.28), (9.13, 4.17),
                   (9.49, 3.96), (9.87, 3.59), (10.13, 3.11), (10.37, 2.38)])
    profile(BLACK, [(10.29, 2.49), (10.49, 2.55), (10.63, 2.47),
                    (10.71, 2.26), (10.78, 1.32)])
    profile(BRASS, [(10.51, 2.37), (10.51, 2.58), (10.62, 2.56), (10.64, 2.39)], closed=True)

    # Il punto di cucitura scavalca il cordoncino del cuscinetto.
    for i in range(38):
        a = i*tau/38
        path = []
        for dx, da, r in ((-.32, 0, 4.53), (-.19, .013, 4.69), (0, .026, 4.77),
                          (.19, .039, 4.69), (.32, .052, 4.53)):
            path.append((side*(5.49+dx), r*cos(a+da), CENTER+1.156*r*sin(a+da), .044))
        m.tube(WOOD, path, 5)
    for i, size in enumerate((.47, 1.25, 2.36, 1.35, 1.97, .86, .35)):
        y = (i-3)*.38
        m.rod(BRASS, (side*10.79,y,CENTER-size/2), (side*10.79,y,CENTER+size/2), .096, 10)
    # Corone concentriche e aperture di sfogo intorno al simbolo della forma d'onda.
    profile(BRASS, [(10.7, 1.65), (10.809, 1.63), (10.817, 1.56), (10.703, 1.53)], closed=True)
    for i in range(16):
        a = i*tau/16
        u, h = 1.98*cos(a), CENTER+2.29*sin(a)
        if i % 4:
            m.collar(STEEL, (side*10.74, u, h), (1, 0, 0), .179, .132, .129, 10)
            m.rod(FELT, (side*10.68, u, h), (side*10.759, u, h), .138, 10)
        else:
            m.rod(BRASS, (side*10.68, u, h), (side*10.84, u, h), .19, 14)
            m.rod(BLACK, (side*10.83, u, h), (side*10.87, u, h), .09, 6)

    # Forcella articolata sui due fianchi, con perni a brugola.
    arc = [(side*8.46, 4.76*cos(pi*i/32), CENTER+5.73*sin(pi*i/32), .31)
           for i in range(33)]
    m.tube(BLACK, arc, 16)
    m.tube(BRASS, [(x+side*.29, y, z, .101) for x, y, z, _ in arc], 8)
    for sign in (-1,1):
        def spindle(y):
            return (side*8.46, sign*y, CENTER)
        m.rod(BLACK, spindle(4.01), spindle(5.03), .94, 32)
        m.rod(BRASS, spindle(4.99), spindle(5.21), .76, 32)
        m.collar(BLACK, spindle(5.26), (0, 1, 0), .48, .24, .16, 6)
    m.box(BLACK, (side*8.46, 0, 21.08), (1.33, 3.92, 1.53), .57, .41, 6)
    m.box(BRASS, (side*8.46, 0, 21.43), (1.38, 3.97, .19), .6, .064, 6)
    # Ponticello di collegamento esterno con due passacavi, dal cursore alla calotta.
    m.tube(BLACK, [(side*x, y, z, .114) for x, y, z in (
        (8.45, 1.86, 22.44), (8.48, 2.37, 22.4), (8.51, 2.79, 22.25),
        (8.55, 3.05, 21.96), (8.62, 3.18, 21.58), (8.78, 3.19, 21.12),
        (9.07, 3.07, 20.62), (9.24, 2.79, 20.18), (9.29, 2.39, 19.68),
        (9.29, 1.96, 19.12))], 10)
    m.rod(STEEL, (side*8.46, 2.06, 22.41), (side*8.46, 2.46, 22.41), .205, 14)
    m.rod(BLACK, (side*9.29, 1.86, 18.99), (side*9.29, 2.28, 19.54), .21, 14)


def headband(m):
    # Fascia imbottita con bordi stondati sospesa sotto due archetti d'acciaio.
    profile = ((-1.94,-.44), (-1.84,-.64), (-1.53,-.75), (1.53,-.75), (1.84,-.64),
               (1.94,-.44), (1.94,.04), (1.76,.18), (-1.76,.18), (-1.94,.04))

    def curve(t, y, thickness):
        return ((8.46+thickness)*sin(t), y, 21.69+(8.83+thickness)*cos(t))

    m.loft(FELT, [[curve(t*pi/64, y, h) for y,h in profile] for t in range(-32,33)])
    # La guaina centrale tiene in squadra i due archetti sopra la fascia.
    cover = ((-1.78,-.13), (-1.61,-.39), (1.61,-.39), (1.78,-.13),
             (1.78,.09), (1.61,.26), (-1.61,.26), (-1.78,.09))
    for center, width, slot in ((0, .454, BLACK), (-.46, .025, BRASS), (.46, .025, BRASS)):
        sections = []
        steps = 18 if slot == BLACK else 2
        for i in range(steps+1):
            a = center+width*(2*i/steps-1)
            # La ghiera copre la fine della guaina senza facce coincidenti.
            k = 1. if slot == BLACK else 1.09
            sections.append([((8.46+k*h)*sin(a), k*y, 21.36+(11.36+k*h)*cos(a)) for y, h in cover])
        m.loft(slot, sections)
    for sign in (-1,1):
        m.tube(BLACK, [(*curve(i*pi/64, sign*1.93, -.28), .083)
                       for i in range(-32,33)], 8)
        # Impunture regolari su entrambi i lati della fascia.
        for i in range(-28, 28):
            m.tube(WOOD, [(*curve((i+dt)*pi/56, sign*1.68, h), .04)
                          for dt,h in ((0,.12), (.17,.21), (.58,.21), (.74,.12))], 6)
        m.tube(STEEL, [(8.46*sin(i*pi/64), sign*1.34, 21.36+11.36*cos(i*pi/64), .23)
                       for i in range(-32,33)], 14)
        for side in (-1,1):
            m.rod(BLACK, (side*8.46, sign*1.34, 21.45), (side*8.41, sign*1.34, 23.32), .38, 20)
            m.rod(BRASS, (side*8.41, sign*1.34, 23.18), (side*8.41, sign*1.34, 23.44), .41, 20)
            if sign > 0:
                m.box(BLACK, (side*8.46, 0, 22.39), (1.13, 4.36, 1.11), .46, .22, 5)
            m.rod(BRASS, (side*8.97, sign*1.34, 22.39),
                  (side*9.15, sign*1.34, 22.39), .19, 16)


def cord(m):
    # Presa alla base della calotta sinistra e cavo avvolto sul piedistallo.
    m.tube(BLACK, [(-8.57, 0, z, r) for z,r in (
        (7.16,.22), (7.72,.34), (8.42,.37), (8.63,.58), (10.69,.58))], 20)
    for i in range(3):
        m.rod(BRASS, (-8.57, 0, 8.97+i*.38), (-8.57, 0, 9.12+i*.38), .61, 20)
    for i in range(5):
        z = 7.48+i*.199
        m.rod(BLACK, (-8.57, 0, z), (-8.57, 0, z+.095), .353+.021*i, 16)
    # Il cavo si adagia sul legno e segue una spirale senza tornare su se stesso.
    path = [(-8.57, 0, 7.61, .18), (-8.57, .52, 4.28, .18),
            (-8.06, 1.57, 2.35, .18), (-7.16, 2.29, 1.83, .18)]
    for i in range(157):
        a = 2.69-i*tau/72
        r = 6.78-i*.009
        path.append((r*cos(a), r*sin(a), 1.76, .18))
    path.extend([(1.2, 5.24, 1.8, .18), (2.44, 4.36, 1.91, .18),
                 (3.14, 3.13, 2.09, .18), (3.32, 2.12, 2.11, .18)])
    m.tube(BLACK, path, 10)
    m.tube(STEEL, [(3.32, y, 2.11, r) for y,r in (
        (2.54,.21), (2.31,.39), (1.76,.42), (1.51,.56), (-.95,.56), (-1.17,.45))], 24)
    # Spina tornita con puntale sagomato, due isolanti e presa scanalata antiscivolo.
    m.tube(BRASS, [(3.32, y, 2.11, r) for y, r in (
        (-1.11,.36), (-1.29,.36), (-1.33,.266), (-3.47,.266),
        (-3.61,.207), (-3.84,.274), (-3.95,.274), (-4.12,.11))], 20)
    for y in (-2.44, -3.27):
        m.rod(BLACK, (3.32,y,2.11), (3.32,y-.17,2.11), .277, 20)
    for i in range(7):
        y = 1.3-.26*i
        m.rod(BLACK, (3.32, y, 2.11), (3.32, y-.081, 2.11), .575, 20)


def build(name):
    m = Model()
    stand(m)
    for side in (-1, 1):
        cup(m, side)
    headband(m)
    cord(m)
    return m.finish(name, 64000)


if __name__ == "__main__":
    export_static(__file__, build)
