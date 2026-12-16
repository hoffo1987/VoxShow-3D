"""Strelitzia in ceramica. Ogni foglia ha lamina a due facce, costa e venature."""

import sys
from math import cos, exp, pi, radians, sin, tau
from pathlib import Path
from random import Random

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


GREEN = ("MI_Petrolio", "MI_Parete", "MI_Ocra")
POT = "MI_Avorio"
SOIL = "MI_Noce"
RIM = "MI_Camoscio"


def pot(m):
    def turn(slot, profile, closed=False):
        m.loft(slot, [[(r*cos(a), r*sin(a), z) for a in (i*tau/96 for i in range(96))]
                      for z, r in profile], closed=closed)

    # La battuta interna del sottovaso è a 1,9 cm dal pavimento.
    turn(RIM, [(0, 15.1), (.23, 16.4), (.64, 16.9), (2.9, 18.6), (3.4, 18.64), (3.67, 18.4),
               (3.73, 18.04), (3.48, 17.58), (2.1, 16.5), (1.9, 15.93)])
    turn(POT, [(1.89, 14.45), (2.15, 14.86), (3.42, 14.99), (3.9, 15.48), (6.6, 15.87),
               (15, 17.1), (30, 18.86), (33.4, 19.11), (34, 19.37), (35.2, 19.44),
               (35.56, 19.32), (35.84, 19.06), (35.91, 18.15), (35.83, 17.86),
               (35.56, 17.66), (34.87, 17.64), (29, 17.1)])
    turn(RIM, [(32.29, 18.89), (32.39, 19.13), (32.84, 19.18), (32.98, 18.99)], True)
    # Strie della tornitura, un poco più fitte alla base.
    for j in range(17):
        z = 7+j*.96+j*j*.032
        r = 15.87+.146*(min(z, 15)-6.6)+.117*max(z-15, 0)
        turn(POT, [(z-.28, r-.17), (z-.16, r+.04), (z, r+.121), (z+.18, r+.072),
                   (z+.29, r-.1)], True)
    turn(SOIL, [(30.13, 16.93), (31.77, 17.45), (32, 16.22), (32.57, 8.6), (32.61, 6.05)])
    rng = Random(23)
    for i in range(79):
        a = i*2.39996
        d = 7.7+8.08*(i/79)**.61
        x, y = d*cos(a), d*sin(a)
        h = 32.32-.065*(d-8.6)
        rx, ry, rz = rng.uniform(.72, 1.53), rng.uniform(.65, 1.13), rng.uniform(.44, .99)
        m.loft(rng.choice((RIM, RIM, SOIL, "MI_Toppa", POT)),
               [[(x+rx*k*cos(b), y+ry*k*sin(b), h+rz*z) for b in (j*tau/9 for j in range(9))]
                for z, k in ((-.62,.74),(.14,1),(.72,.76),(.99,.31))])
    m.collision((0, 0, 17.5), (31, 31, 35))


def leaf(m, index, angle, reach, start, end, lift, width, tint):
    """Il centro della lamina si incurva sotto il proprio peso. Gli orli seguono il vento."""
    a = radians(angle)
    radial = Vector((cos(a), sin(a), 0))
    side = Vector((-sin(a), cos(a), 0))
    up = Vector((0, 0, 1))
    base = 5.2+.22*(reach-10)
    sway = 2.45*sin(index*3.4)
    slot = GREEN[tint]

    def mid(t):
        return (radial * (base+(reach-base)*(.42*t+.58*t*t)) + side * (sway*t*t)
                + up * (start+(end-start)*t+4*lift*t*(1-t)))

    # Il picciolo si assottiglia e si apre leggermente all'innesto della foglia.
    stalk = []
    for k in range(11):
        t = k/10
        p = radial * ((1.85+index*.17)*(1-t*t)+base*t*t) + up * (30.4+(start-30.4)*t)
        stalk.append((*p, 1.1-.58*t+.21*cos(t*pi*2)**6))
    m.tube(GREEN[0], stalk, 14)

    rings = []
    vein = []
    # Gli spacchi a V delle foglie adulte sono sezioni della stessa lamina.
    split = .49 + .045*(index % 4)
    rows = sorted([k/46 for k in range(47) if abs(k/46-split) > .027]
                  + [split-.022, split-.008, split, split+.009, split+.021])
    for t in rows:
        center = mid(t)
        along = (mid(t+.001) - mid(t-.001)).normalized()
        normal = along.cross(side).normalized()
        roll = .36*sin(index*1.29) + (.44*t-.22)*cos(3.21*index)
        across = normal.cross(along)*cos(roll) + normal*sin(roll)
        normal = along.cross(across)
        radius = .34 + (width-.34)*sin(pi*t)**.63*(1.13-.27*t)
        spine = .33*(1-t)+.058
        vein.append((*(center+normal*.037), spine))
        ring = []
        for face in (1, -1):
            for j in range(13):
                u = face*(1-j/6)
                if reach > 32 and u > 0:
                    u *= 1-.56*exp(-((t-split)/.0058)**2)
                # Nervature diagonali sottili e un'onda più evidente sul bordo.
                bend = radius*(.205*u*u - .158*u**4 + .051*abs(u)*sin(2*pi*(14*t-abs(u)*.85))
                               + .14*u**4*sin(23*t+index+u))
                ring.append(center+across*(radius*u)+normal*(bend+face*.066))
        rings.append(ring)
    m.loft(slot, rings)
    m.tube(GREEN[2] if tint != 2 else GREEN[0], vein, 8)


def build(name):
    m = Model()
    pot(m)
    # Azimut, distanza radiale, altezza del picciolo e della punta, freccia, semilarghezza e tinta.
    for index, parameters in enumerate((
        (8, 41, 65, 61, 13, 9.8, 1), (148, 40, 66, 75, 12, 9, 0),
        (254, 41, 75, 65, 15, 9, 0), (81, 41, 79, 94, 10, 10, 1),
        (317, 40, 87, 98, 13, 10.1, 1), (198, 40, 88, 110, 10, 10.5, 2),
        (27, 38, 101, 125, 12, 10.9, 0), (124, 36, 98, 136, 8, 11.6, 0),
        (267, 32, 111, 137, 11, 10, 1), (342, 25, 115, 156, 7, 9.5, 2),
        (181, 24, 114, 152, 8, 11, 0), (72, 14, 122, 170, 4, 7.2, 1),
    )):
        leaf(m, index, *parameters)
    # L'altezza comprende la costa e il risvolto della foglia più alta.
    factor = (170 - 36) / (max(v.z for v in m.vertices) - 36)
    for v in m.vertices:
        if v.z > 36:
            v.z = 36 + (v.z - 36)*factor
    return m.finish(name, 80000)


if __name__ == "__main__":
    export_static(__file__, build)
