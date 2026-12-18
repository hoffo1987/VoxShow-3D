"""Cursore cromato, scala centimetrata e cerniera del piano di lettura."""

import sys
from math import cos, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model
from leggio import AXLE_HEIGHT, cylinder, export_lectern, finish


IRON, BRASS, STEEL = "MI_Ghisa", "MI_Tornito", "MI_Cromo"
RUBBER, ENAMEL, RED, INK = "MI_Gomma", "MI_SmaltoPetrolio", "MI_LaccaRame", "MI_Tampografia"
UP = (0, 0, 1)
RIGHT = (1, 0, 0)


def scale(m):
    """Le cifre seguono la curvatura del tubo. Zero meccanico al bordo del raschiapolvere."""
    def on_tube(x, z, r):
        a = x/1.65
        return r*sin(a), -r*cos(a), z

    def strip(tone, left, right, z, width, r, segments=5):
        rings = []
        for i in range(segments+1):
            x = left+(right-left)*i/segments
            rings.append([on_tube(x, z+offset, d) for d, offset in
                          ((r, -width/2), (r-.015, -width/2),
                           (r-.015, width/2), (r, width/2))])
        m.loft(tone, rings, False)

    # Cifre avorio sul fondo scuro, con una tacca intermedia ogni mezzo centimetro.
    strip(IRON, -1.325, 1.325, 86.4, 27.1, 1.658, 44)
    for x in (-1.261, 1.261):
        strip(BRASS, x-.022, x+.022, 86.4, 27., 1.666, 1)
    # Cifre a tratto continuo, con le curve arrotondate dello zero e del tre.
    paths = {
        "0": (((0,-1),(-.58,-.91),(-.92,-.62),(-.92,.62),(-.58,.91),(0,1),
               (.58,.91),(.92,.62),(.92,-.62),(.58,-.91),(-.04,-1)),),
        "1": (((-.76,.58),(.12,1),(.12,-1)), ((-.75,-.98),(.82,-.98))),
        "2": (((-.96,.61),(-.68,.89),(0,1),(.66,.91),(.93,.68),(.93,.35),
               (.66,.081),(-.87,-.76),(-.87,-.99),(.97,-.99)),),
        "3": (((-.97,1),(.94,1),(-.18,.18),(.51,.13),(.91,-.16),(.91,-.62),
               (.55,-.91),(0,-1),(-.61,-.94),(-.95,-.74)),),
        "5": (((.92,1),(-.83,1),(-.88,.085),(-.15,.22),(.48,.16),(.93,-.1),
               (.93,-.61),(.59,-.9),(0,-1),(-.56,-.92),(-1,-.77)),),
    }
    # Quando la colonna sale, l'indice fisso scende lungo la scala.
    for j in range(51):
        value = 100+j*.5
        z = 86.12+AXLE_HEIGHT-value
        primary = j%10 == 0
        reference = value == AXLE_HEIGHT
        tone = RED if reference else BRASS if primary else INK
        strip(tone, -.094, 1.125 if primary or reference else (.76 if j%2==0 else .364),
              z, .089 if primary or reference else (.057 if j%2==0 else .038), 1.672)
        if primary or reference:
            for n, digit in enumerate(str(int(value))):
                for stroke in paths[digit]:
                    points = [(*on_tube(-.985+n*.305+.113*u, z+.246*v, 1.671), .027)
                              for u, v in stroke]
                    m.tube(tone, points, 7)
    for z in (73.22, 99.69):
        strip(BRASS, -1.25, 1.25, z, .062, 1.672, 40)


def slide(m):
    # La massima estrazione lascia più di 6 cm nel manicotto. La fascia
    # inferiore entra nella canna anche quando l'escursione arriva a +12 cm.
    m.tube(STEEL, [(0, 0, z, r) for z, r in (
        (68, 1.53), (68.11, 1.65), (68.25, 1.65), (68.31, 1.6), (68.52, 1.6),
        (68.59, 1.65), (104.08, 1.65), (104.16, 1.55), (111.54, 1.55))], 88)
    scale(m)
    m.collar(IRON, (0, 0, 68.415), UP, 1.664, 1.594, .19, 64)
    for z in (100.85, 101.17):
        m.collar(IRON, (0, 0, z), UP, 1.661, 1.62, .106, 72)
    # Il raccordo si stringe sul cursore e si allarga sotto la cerniera.
    m.tube(BRASS, [(0, 0, z, r) for z, r in (
        (103.86, 1.627), (103.92, 1.74), (104.09, 1.788), (104.36, 1.788),
        (104.49, 1.69), (104.53, 1.638))], 72)
    m.tube(IRON, [(0, 0, z, r) for z, r in (
        (104.47, 1.674), (104.51, 1.792), (104.64, 1.852), (104.76, 1.85),
        (104.83, 1.785), (107.83, 1.785), (107.94, 1.88), (108.16, 1.882),
        (108.48, 1.96), (108.99, 2.094), (109.39, 2.384), (109.88, 2.55),
        (110.21, 2.59), (111.74, 2.56), (112.1, 2.19))], 80)
    for z in (104.934, 107.683):
        m.collar(BRASS, (0, 0, z), UP, 1.825, 1.738, .095, 80)
    for side in (-1, 1):
        m.collar(BRASS, (side*1.786, 0, 106.3), RIGHT, .521, .323, .195, 32)
        m.rod(STEEL, (side*1.686, 0, 106.3), (side*1.926, 0, 106.3), .403, 26)
        m.rod(RUBBER, (side*1.881, 0, 106.3), (side*1.942, 0, 106.3), .204, 6)


def axle(m):
    z = AXLE_HEIGHT
    # Le due boccole mobili del piano occupano da 7,2 a 12 cm sui due
    # lati. Solo il perno di raggio 18,8 mm attraversa le loro sedi.
    m.rod(STEEL, (-14, 0, z), (14, 0, z), 1.88, 80)
    m.tube(IRON, [(x, 0, z, r) for x, r in (
        (-6.89, 2.243), (-6.81, 2.416), (-6.58, 2.583), (-6.33, 2.632),
        (-3.81, 2.632), (-3.68, 2.543), (-3.55, 2.543), (-3.37, 2.635),
        (3.37, 2.635), (3.55, 2.543), (3.68, 2.543), (3.81, 2.632),
        (6.33, 2.632), (6.58, 2.583), (6.81, 2.416), (6.89, 2.243))], 88)
    for sign in (-1, 1):
        def sleeve(slot, x, r, length, inner=1.858, n=72):
            m.collar(slot, (sign*x, 0, z), RIGHT, r, inner, length, n)

        def turned(slot, section, n=72):
            m.tube(slot, [(sign*x, 0, z, r) for x, r in section], n)

        sleeve(BRASS, 3.614, 2.578, .114, 2.506)
        sleeve(ENAMEL, 5.148, 2.669, 2.23, 2.612)
        for x in (4.209, 6.086):
            sleeve(BRASS, x, 2.686, .094, 2.64)
        sleeve(BRASS, 6.943, 2.566, .201)
        sleeve(RUBBER, 7.102, 2.466, .126)
        sleeve(RUBBER, 12.134, 2.465, .178)
        sleeve(BRASS, 12.328, 2.655, .234)
        turned(IRON, ((12.43, 2.52), (12.52, 2.65), (12.64, 2.696),
                      (13.615, 2.696), (13.81, 2.611), (14.13, 2.55)))
        # Rondella di appoggio, corona zigrinata e dado esagonale.
        for i in range(36):
            a = i*tau/36
            y, h = 2.667*cos(a), z+2.667*sin(a)
            m.tube(RUBBER, [(sign*x, y, h, r) for x, r in
                            ((12.633, .051), (12.754, .124), (13.55, .124), (13.689, .051))], 8)
        turned(BRASS, ((13.884, 2.55), (13.925, 2.895), (14.045, 3.056),
                       (14.163, 3.10), (14.493, 3.10), (14.641, 2.975), (14.69, 2.74)))
        sleeve(IRON, 14.326, 3.113, .118, 3.056)
        turned(ENAMEL, ((14.673, 2.613), (14.706, 2.694), (14.795, 2.695),
                        (14.902, 2.591), (15.09, 2.29), (15.151, 2.168)))
        sleeve(BRASS, 15.147, 2.026, .089, 1.861)
        sleeve(RUBBER, 15.208, 1.601, .141, 1.13)
        sleeve(STEEL, 15.314, 1.464, .132, .819)
        sleeve(IRON, 15.618, 1.25, .491, .683, 6)
        turned(STEEL, ((15.286, .694), (15.915, .694), (16.02, .618)), 40)
        m.rod(RUBBER, (sign*15.98, 0, z), (sign*16.032, 0, z), .398, 6)
        # Quattro riferimenti sul bordo del freno. Il primo è in rame.
        for i in range(4):
            a = i*tau/4
            m.rod(RED if i==0 else BRASS,
                  (sign*15.139, 1.817*sin(a), z+1.817*cos(a)),
                  (sign*15.139, 2.144*sin(a), z+2.144*cos(a)), .057, 9)


def build(name):
    m = Model()
    slide(m)
    axle(m)
    hulls = [cylinder((0, 0, 68), (0, 0, 111.), 1.65),
             cylinder((-15.73, 0, 113), (15.73, 0, 113), 2.58)]
    return finish(m, name, hulls, 68000)


if __name__ == "__main__":
    export_lectern(__file__, build)
