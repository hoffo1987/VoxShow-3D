"""Microfono a condensatore su braccio doppio, con sospensione elastica e filtro antipop."""

import sys
from math import cos, sin, sqrt, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def pop_filter(m, dark, gold, steel):
    # La rete lascia leggere la capsula in controluce, anche di tre quarti.
    # Le due famiglie di fili passano su piani distinti. I capi entrano nel cerchio.
    m.collar(dark, (-30, -10, 86), (0, 1, 0), 6.8, 6.17, 1, 32)
    m.collar(gold, (-30, -10, 86), (0, 1, 0), 6.86, 6.72, .24, 32)
    for sign in (-1, 1):
        for i in range(-11, 12):
            offset = i*.55
            half = sqrt(6.36**2 - offset**2)
            a, b = (offset-half)/sqrt(2), (offset+half)/sqrt(2)
            y = -10 + .075*sign
            m.rod(dark, (-30+a, y, 86+sign*b), (-30+b, y, 86+sign*a), .075, 4)
    m.rod(steel, (-30, -10, 78.9), (-30, -10, 79.75), .66, 12)


def capsule(m, dark, gold, steel):
    # La sospensione incrocia gli elastici intorno al fusto. La presa inferiore
    # è più stretta e termina nel serracavo nero.
    m.collar(dark, (-30, 0, 79), (0, 0, 1), 5.5, 5.02, 1.2, 24)
    for i in range(6):
        a = i*tau/6
        hook = (-30+5.23*cos(a), 5.23*sin(a), 79)
        for z, k in ((75, -1), (82, 1)):
            m.rod(steel, hook, (-30+2.3*cos(a+k*.75), 2.3*sin(a+k*.75), z), .14, 6)
    m.tube(dark, [(-30, 0, z, r) for z, r in (
        (70, .83), (71.2, .92), (72.8, 1.03), (73, 2.06), (73.5, 2.4),
        (81.8, 2.4), (83, 2.62), (83.9, 2.62))], 18)
    for z, r in ((72.3, 1.14), (74.74, 2.48), (82, 2.63), (83.48, 2.81)):
        m.rod(gold, (-30, 0, z), (-30, 0, z+.36), r, 18)

    # La calotta si raccorda alla trama in metallo. Ogni cresta condivide
    # i vertici con la gola successiva senza sovrapporre due scocche.
    profile = [(83.8, 2.59)]
    for i in range(16):
        z = 84+i*.49
        profile.extend(((z, 2.81), (z+.2, 2.66)))
    profile.extend(((91.95, 2.76), (92.8, 2.62), (93.58, 2.22), (94.1, 1.53), (94.24, .81)))
    start = len(m.faces)
    m.tube(steel, [(-30, 0, z, r) for z, r in profile], 18)
    for j in range(1, 33, 2):
        for i in range(18):
            m.surface[start+j*18+i] = (dark, True)
    for x in (-32.73, -27.27):
        m.box(dark, (x, 0, 87.6), (.32, .7, 8.86))
    m.rod(dark, (-30, 0, 91.8), (-30, 0, 92.4), 2.94, 20)
    m.rod(gold, (-30, -2.31, 78.8), (-30, -2.54, 78.8), .71, 12)


def build(name):
    m = Model()
    dark, gold, steel = "MI_Metallo", "MI_Ottone", "MI_Alluminio"
    # Morsetto da 42 mm sul piano da 40. Il piattello arriva alla faccia inferiore.
    m.box(dark, (30, 0, 1.5), (10, 7, 3), .87)
    m.box(dark, (30, 0, 8.5), (10, 7, 2.6), .87, .35)
    m.box(dark, (26, 0, 5), (2, 7, 6), .48)
    m.rod(steel, (32, 0, .4), (32, 0, 3.2), 1.33, 10)
    m.tube(dark, [(30, 0, 9.5, 2.57), (30, 0, 13, 2.57),
                  (30, 0, 13.8, 1.52), (30, 0, 46, 1.52)], 16)
    m.rod(gold, (30, 0, 11.6), (30, 0, 12.35), 2.64, 16)
    for x, z in ((30, 46), (14, 85), (-25, 72)):
        m.rod(dark, (x, -2.32, z), (x, 2.32, z), 2.64, 16)
        for side in (-1, 1):
            m.rod(gold, (x, 2.3*side, z), (x, 2.55*side, z), 1.84, 14)
            m.rod(dark, (x, 2.5*side, z), (x, 2.73*side, z), .92, 6)
    for y in (-1.35, 1.35):
        m.rod(dark, (30, y, 46), (14, y, 85), 1, 8)
        m.rod(dark, (14, y, 85), (-25, y, 72), 1, 8)
        m.rod(steel, (16, y, 84), (-24, y, 70), .27, 6)
    # Il cavo passa dietro i bracci e scende sotto la capsula con un'ansa libera.
    m.tube(dark, [(29.6, 1, 45, .35), (18.6, 1, 66, .35), (12, 1, 78, .35),
                  (8, 1, 80, .35), (-23, 1, 71, .35), (-25, 1, 68, .35),
                  (-28, 1, 67, .35), (-30, .5, 68, .35), (-30, 0, 74, .35)], 4)
    m.rod(dark, (-25, 0, 72), (-25, 0, 79), 1, 10)
    capsule(m, dark, gold, steel)
    m.tube(dark, [(-25, 0, 72, .4), (-25, -5, 72, .4),
                  (-29, -9, 75, .4), (-30, -10, 80, .4)], 6)
    pop_filter(m, dark, gold, steel)
    for v in m.vertices:
        v.x += .9
        v.y += 2.5
    # L'assieme completo con braccio e antipop è alto 95 cm.
    return m.finish(name, 5000)


if __name__ == "__main__":
    export_static(__file__, build)
