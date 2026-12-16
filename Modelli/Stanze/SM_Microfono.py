"""Microfono a condensatore su braccio doppio, con sospensione elastica e filtro antipop."""

import sys
from math import atan2, cos, degrees, hypot, sin, sqrt, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def pop_filter(m, dark, gold, steel):
    # La rete lascia leggere la capsula in controluce, anche di tre quarti.
    # Le due famiglie di fili passano su piani distinti. I capi entrano nel cerchio.
    m.collar(dark, (-30, -10, 86), (0, 1, 0), 6.8, 6.17, 1, 80)
    m.collar(gold, (-30, -10, 86), (0, 1, 0), 6.86, 6.72, .19, 80)
    # La corona frontale serra il tessuto con sei viti a taglio.
    m.collar(steel, (-30, -10.58, 86), (0, 1, 0), 6.76, 6.47, .08, 80)
    for i in range(6):
        a = i*tau/6
        x, z = -30+6.46*cos(a), 86+6.46*sin(a)
        m.rod(gold, (x, -10.49, z), (x, -10.68, z), .176, 12)
        m.rod(dark, (x-.09, -10.68, z-.07), (x+.09, -10.68, z+.07), .032, 6)
    for sign in (-1, 1):
        m.collar(dark, (-30, -10+sign*.51, 86), (0, 1, 0), 6.69, 6.31, .12, 80)
        for i in range(-17, 18):
            offset = i*.36
            half = sqrt(6.36**2 - offset**2)
            a, b = (offset-half)/sqrt(2), (offset+half)/sqrt(2)
            y = -10 + .048*sign
            m.rod(dark, (-30+a, y, 86+sign*b), (-30+b, y, 86+sign*a), .046, 6)
    # Snodo laterale a ore quattro e mezza. Il flessibile passa a destra
    # dell'attenuatore e termina nel manicotto al di sotto del telaio.
    cable(m, [(-25, -2.63, 72), (-25, -5.23, 72), (-25.46, -8.67, 73.96),
              (-25.56, -9.73, 76.54), (-25.56, -9.75, 78.98)], .41)
    m.rod(steel, (-25, -2.71, 72), (-25, -4.18, 72), .68, 20)
    m.rod(gold, (-25, -4.1, 72), (-25, -4.32, 72), .71, 20)
    m.tube(dark, [(-25.56, -9.75, h, r) for h, r in (
        (77.32, .51), (77.54, .69), (79.88, .69), (80.77, .97))], 24)
    for i in range(4):
        h = 77.63+.29*i
        m.rod(steel, (-25.56, -9.75, h), (-25.56, -9.75, h+.12), .715, 18)
    m.rod(gold, (-25.56, -9.75, 79.21), (-25.56, -9.75, 79.52), .72, 24)
    m.rod(dark, (-25.56, -10.6, 80.79), (-25.56, -9.24, 80.79), 1.09, 28)
    m.rod(gold, (-25.56, -10.68, 80.79), (-25.56, -10.58, 80.79), .84, 28)
    m.collar(steel, (-25.56, -10.69, 80.79), (0, 1, 0), .54, .27, .12, 6)
    # L'insegna in basso porta la stessa onda del leggio.
    m.box(steel, (-30, -10.42, 79.82), (4.38, 1.78, .44), .82, .11, 6, (90, 0, 0))
    m.box(dark, (-30, -10.52, 79.82), (4.12, 1.56, .38), .71, .12, 6, (90, 0, 0))
    for i, size in enumerate((.29, .63, 1.01, .54, 1.19, .74, .31)):
        m.box(gold, (-30+(i-3)*.41, -10.72, 79.82), (.21, size, .08), .09, 0, 3, (90, 0, 0))


def grille(m, dark, gold, steel):
    # Fondo in schiuma e testata a cupola. Due famiglie di fili elicoidali
    # disegnano i rombi e si stringono sulla sommità sotto la calotta.
    profile = ((83.63, 2.45), (84, 2.57), (91.6, 2.57), (92.14, 2.5),
               (92.65, 2.29), (93.03, 1.9), (93.38, 1.14), (93.56, .64))
    m.tube(dark, [(-30, 0, z, r) for z, r in profile], 32)
    for sign in (-1, 1):
        for wire in range(32):
            path = []
            for step in range(37):
                angle = tau*(wire + sign*step*.5)/32
                bend = max(step-30, 0)*.195
                radius = 2.81 + .071*sign - 1.94*(1-cos(bend))
                z = 83.72 + min(step, 30)*.26 + 1.94*sin(bend)
                path.append((-30+radius*cos(angle), radius*sin(angle), z, .07))
            m.tube(steel, path, 5)
    m.tube(dark, [(-30, 0, z, r) for z, r in (
        (93.11, 1.94), (93.27, 1.94), (93.51, 1.63), (93.73, 1.12), (93.82, .56))], 40)
    m.rod(gold, (-30, 0, 93.75), (-30, 0, 93.87), .63, 36)
    # Archetto di protezione in due parti.
    for sign in (-1, 1):
        path = [(-30+sign*2.85, 0, 83.5, .19), (-30+sign*2.85, 0, 91.52, .19)]
        for i in range(1, 9):
            a = i*tau/32
            path.append((-30+sign*(.67+2.18*cos(a)), 0, 91.52+2.18*sin(a), .19))
        m.tube(dark, path, 12)
        m.box(gold, (-30+sign*2.85, -.16, 87.6), (.29, 6.92, .16), .093, .05, 3, (90, 0, 0))
    # La fascetta blocca i fili alla base della cupola.
    m.collar(dark, (-30, 0, 91.37), (0, 0, 1), 2.98, 2.77, .35, 48)
    m.collar(steel, (-30, 0, 91.41), (0, 0, 1), 3, 2.96, .21, 48)
    m.collar(dark, (-30, 0, 83.64), (0, 0, 1), 2.98, 2.48, .57, 48)
    m.collar(gold, (-30, 0, 83.66), (0, 0, 1), 3.01, 2.95, .18, 48)


def capsule(m, dark, gold, steel):
    # La sospensione incrocia gli elastici intorno al fusto. La presa inferiore
    # è più stretta e termina nel serracavo nero.
    m.collar(dark, (-30, 0, 79), (0, 0, 1), 5.5, 5.02, 1.2, 64)
    m.collar(gold, (-30, 0, 79), (0, 0, 1), 5.54, 5.48, .34, 64)
    # Quattro staffe arcuate proteggono gli elastici. I capi rientrano
    # nei profili portanti, senza irrigidire la sospensione della capsula.
    for i in range(4):
        a = (i+.5)*tau/4
        rings = []
        for dz, radius, span in ((-2.22,4.81,.051), (-2.13,5.08,.087), (-1.69,5.3,.114),
                                 (-.49,5.34,.14), (.49,5.34,.14), (1.69,5.3,.114),
                                 (2.13,5.08,.087), (2.22,4.81,.051)):
            rings.append([(-30+(radius+dr)*cos(a+k*span), (radius+dr)*sin(a+k*span), 79+dz)
                          for k,dr in ((-1,.08),(-.81,.18),(0,.22),(.81,.18),(1,.08),
                                       (1,-.12),(.83,-.27),(-.83,-.27),(-1,-.12))])
        m.loft(dark, rings)
    for i in range(8):
        a = (i+.5)*tau/8
        x, y = -30+5.23*cos(a), 5.23*sin(a)
        m.rod(steel, (x, y, 78.12), (x, y, 79.88), .22, 12)
        for sign in (-1, 1):
            hook = (x, y, 79+sign*.8)
            m.rod(gold, hook, (x, y, 79+sign*.96), .32, 12)
            for k in (-1, 1):
                b = a+k*tau/16
                m.rod(steel, hook, (-30+2.48*cos(b), 2.48*sin(b), 79+sign*3.1), .122, 8)
    # Nottolini che serrano la coppia di tiranti sulle ghiere del fusto.
    for i in range(8):
        a = i*tau/8
        for z in (75.91, 82.13):
            m.rod(dark, (-30+2.36*cos(a), 2.36*sin(a), z),
                  (-30+2.84*cos(a), 2.84*sin(a), z), .32, 10)
            m.rod(gold, (-30+2.79*cos(a), 2.79*sin(a), z),
                  (-30+2.91*cos(a), 2.91*sin(a), z), .19, 6)
    m.tube(dark, [(-30, 0, z, r) for z, r in (
        (70, .83), (71.2, .92), (72.8, 1.03), (73, 2.06), (73.5, 2.4),
        (81.8, 2.4), (83, 2.62), (83.9, 2.62))], 48)
    for z, r in ((72.3, 1.14), (75.74, 2.58), (82, 2.63)):
        m.rod(gold, (-30, 0, z), (-30, 0, z+.36), r, 48)
    for k in range(5):
        m.rod(steel, (-30, 0, 70.34+k*.34), (-30, 0, 70.49+k*.34), 1.01, 24)
    m.rod(gold, (-30, -2.31, 78.8), (-30, -2.54, 78.8), .86, 32)
    m.rod(dark, (-30, -2.51, 78.8), (-30, -2.59, 78.8), .71, 32)
    for sign in (-1, 1):
        m.rod(gold, (-30, -2.6, 78.47), (-30+sign*.36, -2.6, 79.1), .08, 8)
    # Selettore dell'attenuatore sul fusto, sotto gli elastici.
    m.box(steel, (-30, -2.33, 74.4), (2.24, 1.17, .41), .42, .15, 4, (90, 0, 0))
    m.box(dark, (-30, -2.55, 74.4), (1.84, .78, .23), .32, .08, 4, (90, 0, 0))
    m.box(gold, (-30.42, -2.74, 74.4), (.68, .55, .28), .15, .076, 4, (90, 0, 0))
    for sign in (-1, 1):
        m.rod(steel, (-30+sign*1.53, -1.65, 74.4), (-30+sign*1.53, -2.02, 74.4), .18, 10)
    # Filtro passa-alto sul retro, con targa curva a filo del fusto.
    # Le due serigrafie mostrano il percorso piatto e il taglio dei bassi.
    def back(u, z, r):
        return -30+r*sin(u/2.4), r*cos(u/2.4), z

    m.loft(steel, [[back((i-12)*.19, z, r) for z, r in (
        (73.59, 2.35), (73.59, 2.45), (75.33, 2.45), (75.33, 2.35))]
        for i in range(25)], smooth=False)
    m.box(dark, (-30, 2.45, 74.46), (1.72, .87, .28), .37, .1, 4, (90, 0, 0))
    m.box(gold, (-29.66, 2.65, 74.46), (.74, .66, .32), .19, .09, 4, (90, 0, 0))
    for x in (-29.79, -29.53):
        m.rod(dark, (x, 2.81, 74.29), (x, 2.81, 74.63), .037, 6)
    for points in (((1.13,74.51),(1.54,74.51),(1.95,74.51)),
                   ((-1.11,74.17),(-1.5,74.63),(-1.92,74.63))):
        m.tube(dark, [(*back(u,z,2.47), .068) for u, z in points], 8)
    grille(m, dark, gold, steel)


def linkage(m, dark, steel, gold, x1, z1, x2, z2):
    # Profilati a sezione arrotondata e molla avvolta sul tirante in acciaio.
    length = hypot(x2-x1, z2-z1)
    ux, uz = (x2-x1)/length, (z2-z1)/length
    rotation = (0, -degrees(atan2(uz, ux)), 0)
    center = ((x1+x2)/2, 0, (z1+z2)/2)
    for side in (-1, 1):
        m.box(dark, (center[0], side*1.35, center[2]), (length, 1.6, 2), .58, .36, 4, rotation)
        m.box(gold, (center[0], side*2.14, center[2]), (length-7, .13, .27), .05, 0, 3, rotation)

    def point(t, y=0, offset=1.99):
        return (x1+t*ux-offset*uz, y, z1+t*uz+offset*ux)

    # Il cavo passa nelle fascette sul dorso del profilo.
    for t in (8.2, length-8.2):
        m.box(dark, point(t, .35, 0), (1.87, 5.75, 2.34), .6, .35, 4, rotation)
        m.box(steel, point(t, -2.56, 0), (.48, .16, 1.72), .068, .04, 3, rotation)
        m.rod(gold, point(t, 3, 0), point(t, 3.32, 0), .39, 6)
    m.rod(steel, point(1), point(length-1), .16, 10)
    for t in (4.4, length-4.4):
        m.rod(gold, point(t-.39), point(t+.39), .57, 20)
    spring = []
    for i in range(241):
        a = tau*i/10
        spring.append((*point(4.72+(length-9.44)*i/240, .41*sin(a), 1.99+.41*cos(a)), .119))
    m.tube(steel, spring, 6)


def cable(m, points, radius):
    # Interpolazione Catmull-Rom fra i punti di ancoraggio del cavo.
    knots = [points[0], *points, points[-1]]
    path = []
    for i in range(len(points)-1):
        for step in range(6):
            t = step/6
            coords = [.5*(2*b + (c-a)*t + (2*a - 5*b + 4*c - d)*t*t + (3*b-a-3*c+d)*t**3)
                      for a, b, c, d in zip(*knots[i:i+4])]
            path.append((*coords, radius))
    path.append((*points[-1], radius))
    m.tube("MI_Metallo", path, 12)


def build(name):
    m = Model()
    dark, gold, steel = "MI_Metallo", "MI_Ottone", "MI_Alluminio"
    # Morsetto da 42 mm sul piano da 40. Il piattello arriva alla faccia inferiore.
    m.box(dark, (30, 0, 1.5), (10, 7, 3), .87, .35, 5)
    m.box(dark, (30, 0, 8.555), (10, 7, 2.49), .87, .35, 5)
    m.box(dark, (26, 0, 5), (2, 7, 6), .48, .23, 4)
    m.rod(steel, (32, 0, .4), (32, 0, 3.2), 1.33, 28)
    m.rod(gold, (24.63, 0, 4.94), (25.1, 0, 4.94), 1.14, 28)
    m.rod(dark, (24.23, 0, 4.94), (24.65, 0, 4.94), .72, 6)
    # Rondelle svasate ai quattro angoli del collare di aggancio.
    for x in (26.45, 33.55):
        for y in (-2.03, 2.03):
            m.rod(steel, (x, y, 9.77), (x, y, 9.93), .59, 16)
            m.rod(dark, (x, y, 9.91), (x, y, 9.98), .31, 6)
    m.tube(dark, [(30, 0, 9.5, 2.57), (30, 0, 13, 2.57),
                  (30, 0, 13.8, 1.52), (30, 0, 46, 1.52)], 40)
    m.rod(gold, (30, 0, 11.6), (30, 0, 12.35), 2.64, 40)
    for h in (14.3, 14.8, 15.3, 42):
        m.rod(steel, (30, 0, h), (30, 0, h+.16), 1.61, 32)
    for h in (18, 38.5):
        m.collar(dark, (30, 0, h), (0, 0, 1), 1.87, 1.46, 1.54, 24)
        m.rod(dark, (30, 1.89, h-.72), (30, 1.89, h+.72), .65, 16)
    for x, z in ((30, 46), (14, 85), (-25, 72)):
        m.tube(dark, [(x, y, z, r) for y, r in (
            (-2.32, 2.35), (-2.23, 2.55), (-1.99, 2.64),
            (1.99, 2.64), (2.23, 2.55), (2.32, 2.35))], 40)
        for side in (-1, 1):
            m.collar(gold, (x, 2.41*side, z), (0, 1, 0), 1.89, 1.57, .27, 40)
            m.rod(dark, (x, 2.26*side, z), (x, 2.59*side, z), 1.51, 36)
            m.collar(steel, (x, 2.68*side, z), (0, 1, 0), .86, .46, .28, 6)
    # Levetta a cricchetto per bloccare il gomito del braccio. La rondella
    # graduata è leggibile dal leggio anche con la levetta inclinata.
    m.rod(steel, (14, -2.39, 85), (14, -3.12, 85), 1.29, 32)
    m.box(dark, (15.82, -3.26, 83.83), (6.6, 1.56, .93), .68, .34, 5, (90, 33, 0))
    m.rod(gold, (14, -3.16, 85), (14, -3.81, 85), .84, 28)
    m.collar(dark, (14, -3.84, 85), (0, 1, 0), .62, .31, .19, 6)
    m.box(steel, (16.71, -3.73, 83.24), (2.75, .26, .12), .098, .046, 3, (90, 33, 0))
    for i in range(10):
        a = (.036*i+.09)*tau
        m.rod(steel, (14+2*cos(a), -2.32, 85+2*sin(a)),
              (14+2.32*cos(a), -2.32, 85+2.32*sin(a)), .065, 6)
    linkage(m, dark, steel, gold, 30, 46, 14, 85)
    linkage(m, dark, steel, gold, 14, 85, -25, 72)
    # Il cavo passa dietro i bracci e scende sotto la capsula con un'ansa libera.
    cable(m, [(30, 1, 11.7), (30, 1.95, 14), (30, 2, 39),
              (29.6, 3, 45), (18.6, 2.5, 72), (12, 3, 78),
              (5, 2.5, 81.93), (-17, 2.5, 74.6), (-23, 3, 71), (-25, 2, 68),
              (-28, 1, 67), (-30, .5, 68), (-30, 0, 71)], .32)
    m.rod(dark, (-25, 0, 72), (-25, 0, 79), 1, 24)
    capsule(m, dark, gold, steel)
    pop_filter(m, dark, gold, steel)
    for v in m.vertices:
        v.x += .9
        v.y += 2.5
    # Ingombri per gli oggetti in volo. La capsula del giocatore usa la base.
    m.collision((-29.1,2.5,83), (11.4,11.4,23))
    m.collision((-29.1,-7.5,86), (13.7,1.3,13.7))
    m.collision((30.9,2.5,26), (3.4,3.8,43))
    for i in range(8):
        t = (i+.5)/8
        m.collision((30.9-16*t,2.5,46+39*t),(3.8,5,4.9))
        m.collision((14.9-39*t,2.5,85-13*t),(4.9,5,4))
    return m.finish(name, 90000)


if __name__ == "__main__":
    export_static(__file__, build)
