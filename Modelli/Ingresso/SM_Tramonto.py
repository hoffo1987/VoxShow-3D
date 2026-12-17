"""Trittico del lago. Incisioni e smalti a strati sulle tre lastre, in centimetri."""

import sys
from math import cos, sin, tau
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


# Noce e ottone per la cornice. Dal buio della sponda alla luce sul lago.
WOOD, GOLD = "MI_Noce", "MI_Ottone"
INK, BLUE, PINE, LAKE = "MI_Schermo", "MI_Parete", "MI_Petrolio", "MI_Smalto"
CLAY, ORANGE, AMBER, CREAM = "MI_Argilla", "MI_Miele", "MI_Ocra", "MI_Avorio"
CENTERS = (-67, 0, 67)
HALF = 28.5


def cut(m, slot, depth, points):
    # Profili nel piano XZ. Lo spessore di ciascun intarsio continua dietro
    # a quello precedente, anche nelle zone di sovrapposizione delle creste.
    if sum(a*z-b*x for (a, b), (x, z) in zip(points[-1:]+points[:-1], points)) < 0:
        points = points[::-1]
    m.loft(slot, [[(x, -d, z) for x, z in points] for d in (1.72+depth*.04, depth)], False)


def bar(m, slot, depth, x, z, width, height):
    w, h = width*.5, height*.5
    cut(m, slot, depth, [(x-w,z-h), (x+w,z-h), (x+w,z+h), (x-w,z+h)])


def streak(m, slot, depth, x, z, width, height):
    w, h = width*.5, height*.5
    cut(m, slot, depth, [(x-w,z), (x-.52*w,z-h), (x+.73*w,z-.64*h),
                         (x+w,z), (x+.46*w,z+h), (x-.85*w,z+.73*h)])


def ridge(m, slot, depth, line, floor=-7):
    # Un solo profilo per le tre tavole. Le due interruzioni tagliano
    # il disegno nei punti esatti in cui passa dietro alle cornici.
    def sample(x):
        for (u, a), (v, b) in zip(line, line[1:]):
            if u <= x <= v:
                return a + (b-a)*(x-u)/(v-u)
        raise ValueError("Il paesaggio non arriva al bordo della cornice")

    for cx in CENTERS:
        lo, hi = cx-HALF, cx+HALF
        path = [(x,z) for x,z in line if lo < x < hi]
        cut(m, slot, depth, [(lo,floor), (lo,sample(lo)), *path, (hi,sample(hi)), (hi,floor)])


def evening(m):
    for cx in CENTERS:
        m.box(WOOD, (cx,-1.34,0), (62,100,2.68), 1.08, .32, 4, rotation=(90,0,0))
        m.box(GOLD, (cx,-2.62,0), (59.6,97.6,.38), .54, .12, 3, rotation=(90,0,0))
        bar(m, CREAM, 2.92, cx, 0, 58.86, 96.86)
        bar(m, CLAY, 3, cx, 0, 57, 95)
    ridge(m, ORANGE, 3.09, [(-96,34),(-71,28),(-42,26),(-19,27),(24,33),(61,34),(96,31)])
    ridge(m, AMBER, 3.16, [(-96,17),(-69,13),(-25,11),(0,14),(52,21),(96,19)])
    # Il disco del sole scende dietro le cime. Due solchi ne prolungano
    # l'arco sullo smalto senza toccare la cornice della tavola centrale.
    for i, radius in enumerate((19.1, 21.3)):
        for start, end in ((.04, .98), (1.04, 2.83)):
            points = [(6+r*cos(a), 15+r*sin(a)) for r, steps in
                      ((radius,range(25)), (radius+.35,range(24,-1,-1)))
                      for a in (start+(end-start)*k/24 for k in steps)]
            cut(m, GOLD, 3.22+i*.035, points)
    cut(m, CREAM, 3.29, [(6+17.6*cos(i*tau/80),15+17.6*sin(i*tau/80)) for i in range(80)])
    for i, (x,z,w,h) in enumerate(((-76,37,35,1.3),(-65,35,24,.6),(-16,31,23,1.1),
                                   (-4,28.5,26,.54),(18,19.5,19,.64),(70,39,34,1.2),(50,37,19,.7))):
        streak(m, AMBER if i%2 else ORANGE, 3.34, x,z,w,h)
    for x,z,s in ((-48,34,1),(-44,39,.63),(-57,38,.44),(45,27,.73),(51,25,.49)):
        cut(m, INK, 3.43, [(x+s*u,z+s*v) for u,v in
            ((-5,1.7),(-1.9,1.3),(0,.2),(1.8,1.7),(4.1,2.2),(1.6,.85),(0,-1.05),(-2.2,.53))])

    ridge(m, CLAY, 3.51, [(-96,23),(-75,26),(-58,17),(-47,21),(-39,17),(-21,6),(-12,10),
                         (2,.6),(12,4),(24,2.7),(39,11),(55,16),(79,12),(96,28)])
    ridge(m, BLUE, 3.62, [(-96,31),(-84,20),(-75,17),(-63,10),(-52,14),(-41,9),(-28,12),
                          (-12,.1),(-7,1),(3,-3.3),(13,1.7),(21,.6),(42,8),(60,23),(74,17),(88,25),(96,30)])
    # Schegge di luce sulle due cime che delimitano la conca.
    for path in ([(-95.5,30.4),(-84,20),(-75,17),(-66,11.8),(-82,16.9),(-88,22)],
                 [(47,12.1),(60,23),(68,19.5),(60,20.2),(54,14.4),(55,17.1)],
                 [(77,18.7),(88,25),(95.5,29.6),(95.5,26),(88,23.1),(84,18.8),(84.6,21)]):
        cut(m, ORANGE, 3.7, path)
    # Tratteggio su ciascun versante. La lama lascia il segno più stretto
    # sulle cime in profondità e cambia direzione al di là della valle.
    for cx, z, direction, count, size in ((-84,16,1,7,1),(-51,12,1,5,.75),
                                          (-24,8,1,6,.68),(55,12,-1,7,1),(90,19,-1,7,1.21)):
        for i in range(count):
            x = cx+direction*1.72*i
            h = z-.48*i
            run = direction*size*(3.25+.81*sin(1.63*i))
            cut(m, GOLD if i == 0 else PINE, 3.76,
                [(x,h), (x+run,h-4.9*size), (x+.21*direction,h-1.45*size)])
    for x,z,r in ((-88,41,.82),(-22,41,1.29),(-8,37,.58),(43,41,.79),
                  (64,31,.54),(88,43,.85),(25,33,1.04)):
        cut(m, CREAM, 3.47, [(x+r*u,z+r*v) for u,v in
            ((-1,0),(-.23,-.27),(0,-1.45),(.23,-.27),(1,0),(.23,.27),(0,1.45),(-.23,.27))])
    ridge(m, PINE, 3.81, [(-96,9),(-82,14),(-61,4),(-51,4.7),(-32,-2),(-21,1),(-5,-5.7),
                          (7,-4.8),(34,.7),(49,7),(61,5),(76,11),(83,8.2),(96,15)])
    for cx in CENTERS:
        bar(m, LAKE, 3.92, cx, -26.85, 57, 41.3)
    ridge(m, PINE, 4.01, [(-96,-24),(-79,-29),(-53,-32),(-41,-29),(-10,-34),(15,-30),
                          (51,-26),(72,-32),(96,-28)], -47.5)


def shores(m):
    # Il faro e la discesa in pietra sulla riva occidentale.
    cut(m, INK, 4.24, [(-95.5,4),(-80,.5),(-74,1),(-68,-1),(-54,-2),
                        (-47,-6.8),(-39,-8.2),(-41,-9.6),(-69,-10.9),(-95.5,-14)])
    cut(m, CREAM, 4.35, [(-73,-1.5),(-70,19),(-65,19),(-62,-1.5)])
    for i in range(3):
        z, r = 2+6*i, 4.98-.87*i
        cut(m, CLAY, 4.42, [(-67.5-r,z),(-67.5+r,z),(-67.93+r,z+3),(-67.07-r,z+3)])
    bar(m, INK, 4.53, -67.5,18.35,10.3,1.7)
    bar(m, INK, 4.54, -67.5,22,6.6,6.1)
    bar(m, CREAM, 4.62, -67.5,22,4.8,4.5)
    cut(m, INK, 4.67, [(-72.6,25),(-67.5,30.1),(-62.4,25)])
    bar(m, GOLD, 4.71, -67.5,30.2,.55,2.9)
    for i in range(5):
        bar(m, GOLD, 4.34, -54.4+i*1.72, -3.64-i*.96, 2.4,.4)
    for i in range(4):
        x = -93+i*4.8
        streak(m, PINE, 4.41, x, 6-i*.6, 3.64, 15+6*sin(3*i))

    # Case a terrazza e cipressi sulla sponda opposta.
    cut(m, INK, 4.26, [(38,-8),(55,-4),(70,-1),(83,4),(95.5,5),(95.5,-17),(56,-12)])
    for i in range(6):
        x, z = 48+7.61*i, -6.92+i*1.84
        h = (4.4,6.9,8.6,5.5,7.3,6.4)[i]
        bar(m, CLAY if i%3 else CREAM, 4.34, x,z+h/2,6.8,h)
        cut(m, INK, 4.43, [(x-3.98,z+h-.2),(x,z+h+2.6),(x+3.98,z+h-.2)])
        for d in (-1.71,1.71):
            bar(m, GOLD if i%3 else PINE, 4.49, x+d,z+h-2.04,1.24,1.95)
    for x,z,h in ((44,-7.2,9),(59,-6.9,17),(62,-7,11),(77,-6,16),(91,-7,22)):
        streak(m, INK, 4.58, x,z+h/2,2.77,h)
    for i in range(6):
        bar(m, GOLD, 4.53, 49+i*7.52,-8.6-i*.64,2.2+i*.45,.68)


def water(m):
    rng = Random(606)
    for cx in CENTERS:
        for i in range(18):
            z = -8-i*2.18
            for j in range(3):
                x = cx-18+18*j+rng.uniform(-2.5,2.5)
                width = rng.uniform(4.5,15)
                slot = rng.choice((PINE, BLUE, GOLD)) if z > -29 else rng.choice((LAKE, INK, BLUE))
                streak(m, slot, 4.12, x, z+rng.uniform(-.45,.45), width, rng.uniform(.26,.97))
    # Riflesso frammentato dalla scia del battello.
    for i in range(23):
        x = 6+1.9*sin(i*1.47)+i*.18
        streak(m, (CREAM,GOLD,AMBER,ORANGE)[i%4], 4.25, x, -7.3-1.72*i,
               rng.uniform(6,15)+i*.44, rng.uniform(.52,1.53))
    for i in range(6):
        streak(m, CREAM if i%2 else GOLD, 4.36, -13+i*.5, -23.8-i*1.56, 27-i*2.5, .61)
    cut(m, INK, 4.47, [(-26,-17),(-18,-18),(-1,-18),(-4,-23),(-20,-23)])
    cut(m, CLAY, 4.57, [(-23,-19),(-2,-19),(-3,-20.3),(-21.5,-20.3)])
    cut(m, CREAM, 4.51, [(-19,-18),(-16,-11.5),(-7,-11.5),(-6,-18)])
    for i in range(3):
        bar(m, INK, 4.6, -15.1+i*3.13,-14.5,2.36,3.54)
    bar(m, INK, 4.61, -12,-11.3,12.5,.87)
    bar(m, GOLD, 4.57, -11.9,-6.9,.45,8.25)
    cut(m, CLAY, 4.68, [(-11.9,-3),(-4.3,-4.2),(-11.9,-6.2)])


def build(name):
    m = Model()
    evening(m)
    water(m)
    shores(m)
    return m.finish(name, 20000)


if __name__ == "__main__":
    export_static(__file__, build)
