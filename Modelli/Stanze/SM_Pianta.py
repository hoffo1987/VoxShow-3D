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
    # Le scanalature nella terracotta si arrestano sotto il labbro smaltato.
    rings = []
    for z, base, flute in ((1.89,14.45,0), (3.48,15.1,0), (4.78,15.46,0), (5.7,15.9,.35),
                           (7.7,16.56,.81), (10.4,17.22,1), (19,18.3,1), (24,18.58,1),
                           (28.2,18.82,.82), (29.4,18.94,.37), (30.4,19,0), (31,19.04,0),
                           (33.56,19.14,0), (34.15,19.4,0), (35.1,19.44,0), (35.65,19.23,0),
                           (35.95,18.58,0), (35.75,17.93,0), (35.38,17.65,0), (29,17.1,0)):
        ring = []
        for i in range(224):
            a = tau*i/224
            r = base - .65*flute*(.5+.5*cos(32*a+.20*sin(3*a)))**3
            r += .103*sin(a*3+z*.13) + .061*cos(a*8-z*.06)
            # La linea di immersione dello smalto segue le gole del vaso.
            glaze = .49*sin(2*a+.63)+.21*cos(5*a) if z == 7.7 else 0
            ring.append((r*cos(a), r*sin(a), z+.11*sin(4*a+z*.15)+glaze))
        rings.append(ring)
    start = len(m.faces)
    m.loft(POT, rings)
    # Il piede smaltato riprende il filo verde appena sotto il labbro.
    n = len(rings[0])
    for i in range(start+n, start+4*n):
        m.surface[i] = (GREEN[1], True)
    turn(RIM, [(30.96,18.8), (31.22,19.31), (32.94,19.38), (33.15,18.82)], True)
    turn(GREEN[1], [(31.65,19.2), (31.73,19.42), (32.31,19.46), (32.4,19.2)], True)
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
    base = 6.35+.32*(reach-10)
    sway = 3.83*sin(index*3.4+.98)
    slot = GREEN[tint]

    def mid(t):
        return (radial * (base+(reach-base)*(.42*t+.58*t*t)) + side * (sway*t*t)
                + up * (start+(end-start)*t+4*lift*t*(1-t)))

    # Il picciolo si assottiglia e si apre leggermente all'innesto della foglia.
    stalk = []
    for k in range(11):
        t = k/10
        p = radial * ((5.13-index*.28)*(1-t*t)+base*t*t) + up * (30.4+(start-30.4)*t)
        stalk.append((*p, 1.1-.58*t+.21*cos(t*pi*2)**6))
    m.tube(GREEN[0], stalk, 14)
    # Guaina della base. Il lembo muore sul fusto a un'altezza diversa per ciascun getto.
    sheath = []
    for j in range(6):
        x,y,z,r = stalk[j]
        t = j/5
        sheath.append((x, y, z, r*(1.39-.57*t)))
    m.tube(GREEN[1 if index%3 else 2], sheath, 10)

    rings = []
    vein = []
    # Gli spacchi a V delle foglie adulte sono sezioni della stessa lamina.
    split = .49 + .045*(index % 4)
    rows = sorted([k/38 for k in range(39) if abs(k/38-split) > .027]
                  + [split-.022, split-.008, split, split+.009, split+.021])
    for t in rows:
        center = mid(t)
        along = (mid(t+.001) - mid(t-.001)).normalized()
        normal = along.cross(side).normalized()
        roll = .52*sin(index*1.29) + (.66*t-.33)*cos(3.21*index)
        roll += .49*t**4*sin(2.07*index+.7) + .083*sin(8*t+index)
        across = normal.cross(along)*cos(roll) + normal*sin(roll)
        normal = along.cross(across)
        radius = .21 + (width-.21)*sin(pi*t)**.66*(1.16-.29*t)
        spine = .33*(1-t)+.058
        vein.append((*(center+normal*.037), spine))
        ring = []
        for face in (1, -1):
            for j in range(13):
                u = face*(1-j/6)
                if reach > 32 and u*(-1)**index > 0:
                    u *= 1-(.34+.1*(index%4))*exp(-((t-split)/.0058)**2)
                # Nervature diagonali sottili e un'onda più evidente sul bordo.
                bend = radius*(.45*abs(u) - .38*u**4 + .035*abs(u)*sin(2*pi*(9*t-abs(u)*.73))
                               + .104*u**4*sin(20*t+index+u) + .16*t*t*u*u*cos(index+u))
                ring.append(center+across*(radius*u)+normal*(bend+face*.066))
        rings.append(ring)
    m.loft(slot, rings)
    m.tube(GREEN[2] if tint != 2 else GREEN[0], vein, 8)
    # Costole secondarie dello stesso verde della foglia. Seguono i vertici
    # della superficie lungo le diagonali senza scavalcare gli spacchi.
    for sign in (-1, 1):
        for root in (5,11,17,25,31):
            row = root + (1 if sign == 1 else 0)
            path = []
            for k in range(6):
                j = 6+sign*k
                p = rings[row+k][j]
                normal = (p-rings[row+k][25-j]).normalized()
                path.append((*(p+normal*.008), (.087-.012*k)*width/10))
            m.tube(slot, path, 5)


def bloom(m):
    """Un'infiorescenza laterale con la spata verde e tre sepali color miele."""
    m.tube(GREEN[0], [(-3,-4,31,1.36), (-4,-6,50,1.13), (-7,-11,75,.9),
                      (-10,-16,93,.83), (-12,-19,109,.75), (-14,-21,115,1.13)], 12)
    # La sezione della spata si apre a barca. Il becco si assottiglia
    # ben prima del profilo esterno delle foglie.
    rings = []
    for x,z,w,h in ((-12.5,114,.43,.72), (-14.4,115,1.75,2.1),
                    (-17,115.5,2.67,2.92), (-21,116.3,2.46,2.7),
                    (-27,118.5,1.47,1.68), (-34.3,122,.14,.23)):
        rings.append([(x, -21+w*cos(a), z-h*sin(a)) for a in (j*tau/12 for j in range(12))])
    m.loft(GREEN[1], rings)
    for i, (dx, height) in enumerate(((5,14), (-2,18), (-10,12))):
        rings = []
        for t, w in ((0,.45), (.24,1.44), (.53,1.88), (.72,1.37), (.91,.66), (1,.08)):
            x = -16-2*i+dx*t
            y = -21+1.6*sin(t*pi+i)
            rings.append([(x+w*cos(a), y+.43*w*sin(a), 116+t*height)
                          for a in (j*tau/10 for j in range(10))])
        m.loft(RIM, rings)


def build(name):
    m = Model()
    pot(m)
    # Azimut, distanza radiale, altezza del picciolo e della punta, freccia, semilarghezza e tinta.
    for index, parameters in enumerate((
        (8, 41, 59, 52, 16, 9.8, 1), (148, 40, 61, 68, 13, 9, 0),
        (254, 41, 65, 59, 15, 9, 0), (81, 41, 79, 94, 10, 10, 1),
        (317, 40, 87, 98, 13, 10.1, 1), (198, 40, 88, 110, 10, 10.5, 2),
        (27, 38, 101, 125, 12, 10.9, 0), (124, 36, 98, 136, 8, 11.6, 0),
        (267, 32, 111, 137, 11, 10, 1), (342, 25, 115, 156, 7, 9.5, 2),
        (181, 24, 114, 152, 8, 11, 0), (72, 14, 122, 170, 4, 7.2, 1),
        (74, 30, 54, 53, 9.4, 7.3, 0), (203, 32, 54, 48, 10.1, 7.4, 1),
        (303, 30, 58, 61, 8.5, 6.8, 2),
    )):
        leaf(m, index, *parameters)
    # Germoglio ancora arrotolato nel cuore della strelitzia. Lo spessore
    # del lembo è reale, così dal lato alto si legge il risvolto a spirale.
    m.tube(GREEN[0], [(0,0,31,1.14), (-.8,-1.3,59,.98),
                      (-1.6,-2.1,83,.76), (-2,-2.4,95,.61)], 12)
    rings = []
    for j in range(16):
        t = j/15
        radius = .61+1.66*sin(pi*t)**.67
        edge = []
        for k in range(29):
            u = k/28
            a = 1.37*tau*u+1.81*t
            r = radius*(.42+.58*u)
            edge.append((-2+11*t*t+r*cos(a), -2.4-6*t+r*sin(a),
                         93.8+51*t-13*t**4*u*u, a))
        rings.append([(x, y, z) for x,y,z,a in edge] +
                     [(x-.093*cos(a), y-.093*sin(a), z) for x,y,z,a in reversed(edge)])
    m.loft(GREEN[1], rings)
    bloom(m)
    # L'altezza comprende la costa e il risvolto della foglia più alta.
    factor = (170 - 36) / (max(v.z for v in m.vertices) - 36)
    for v in m.vertices:
        if v.z > 36:
            v.z = 36 + (v.z - 36)*factor
    return m.finish(name, 80000)


if __name__ == "__main__":
    export_static(__file__, build)
