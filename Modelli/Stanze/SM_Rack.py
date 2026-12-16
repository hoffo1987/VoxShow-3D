"""Rack su ruote della regia. Preamplificatori, compressori, equalizzatore e patchbay."""

import sys
from math import cos, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


STEEL, DARK, RUBBER = "MI_Alluminio", "MI_Metallo", "MI_Tela"
WOOD, GOLD, PAPER = "MI_Legno", "MI_Ottone", "MI_Avorio"
TEAL, AMBER, BLUE, RED = "MI_Petrolio", "MI_Opale", "MI_LED", "MI_InOnda"
FRONT = (90, 0, 0)


def faceplate(m, z, height, slot):
    m.box(slot, (0, -21.76, z), (51.72, height-.26, 1.43), .42, .16, 3, FRONT)
    for sign in (-1, 1):
        x = sign*24.46
        for h in (z-height/2+1.4, z+height/2-1.4):
            m.rod(DARK, (x, -22.36, h), (x, -22.71, h), .61, 14)
            m.rod(STEEL, (x, -22.67, h), (x, -22.87, h), .44, 14)
            m.rod(RUBBER, (x, -22.82, h), (x, -22.91, h), .21, 6)


def dial(m, x, z, size, angle, slot):
    m.tube(DARK, [(x, y, z, size*r) for y, r in (
        (-22.44, 1.1), (-22.87, 1.1), (-23.02, 1), (-24.41, 1), (-24.63, .87))], 24)
    m.rod(slot, (x, -24.59, z), (x, -24.74, z), .83*size, 24)
    m.rod(RUBBER, (x+.18*size*sin(angle), -24.76, z+.18*size*cos(angle)),
          (x+.73*size*sin(angle), -24.76, z+.73*size*cos(angle)), .075, 6)
    for i in range(-5, 6):
        a = i*.46
        r = 1.36*size
        m.box(PAPER, (x+r*sin(a), -22.49, z+r*cos(a)), (.087, .4 if i % 5 == 0 else .19, .048),
              rotation=(90, 26.36*i, 0))


def vu(m, x, z, angle):
    m.box(GOLD, (x, -22.69, z), (11.4, 7.17, .85), .88, .21, 4, FRONT)
    m.box(DARK, (x, -23.02, z), (11, 6.77, .35), .77, .12, 4, FRONT)
    m.box(AMBER, (x, -23.19, z), (10.4, 6.19, .18), .52, steps=4, rotation=FRONT)
    for i in range(-15, 16):
        a = i*.057
        r = 4.13 if i % 5 == 0 else 4.63
        m.rod(RUBBER if i < 10 else RED, (x+r*sin(a), -23.33, z-2.46+r*cos(a)),
              (x+5.04*sin(a), -23.33, z-2.46+5.04*cos(a)), .045, 6)
    m.rod(DARK, (x, -23.41, z-2.46), (x+4.72*sin(angle), -23.41, z-2.46+4.72*cos(angle)), .063, 8)
    m.box(RUBBER, (x, -23.42, z-2.39), (2.18, .86, .32), .36, rotation=FRONT)


def preamp(m, z, slot):
    faceplate(m, z, 12, slot)
    for i in range(6):
        x = (i-2.5)*7.52
        # Connettori frontali a tre poli, spie di livello e attenuatori.
        m.collar(STEEL, (x, -22.79, z+2.25), (0, 1, 0), 2.26, 1.78, .88, 24)
        m.rod(RUBBER, (x, -22.47, z+2.25), (x, -23, z+2.25), 1.81, 24)
        for j in range(3):
            u, h = x+sin(j*tau/3), z+2.25+cos(j*tau/3)
            m.collar(GOLD, (u, -23.05, h), (0, 1, 0), .32, .19, .13, 12)
        dial(m, x, z-2.74, 1.56, sin(i+z)*1.37, GOLD if slot == TEAL else STEEL)
        m.rod(BLUE if i % 3 else AMBER, (x+2.57, -22.42, z-1.15), (x+2.57, -22.76, z-1.15), .24, 12)


def patch(m):
    faceplate(m, 108, 16, DARK)
    for row in range(3):
        z = 103+5*row
        m.box(RUBBER, (0, -22.52, z), (45.82, 3.2, .14), .39, rotation=FRONT)
        for i in range(16):
            x = (i-7.5)*2.8
            m.collar(STEEL, (x, -22.88, z), (0, 1, 0), .84, .48, .71, 16)
            m.rod(DARK, (x, -22.56, z), (x, -22.76, z), .5, 12)
        for i in range(4):
            m.box((PAPER, TEAL, PAPER, GOLD)[i], ((i-1.5)*11.2, -22.53, z+1.98),
                  (10.84, .74, .11), .16, rotation=FRONT)
    # Bordi del percorso fissati ai bocchettoni, curva a U più profonda sui ponti lunghi.
    for i, (start, end, drop, color) in enumerate((
            ((0, 0), (3, 0), 9, RUBBER), ((1, 1), (6, 0), 15, "MI_Ocra"),
            ((4, 2), (7, 1), 9, TEAL), ((8, 0), (12, 0), 11, RUBBER),
            ((10, 2), (15, 1), 15, TEAL), ((13, 1), (15, 0), 8, "MI_Ocra"))):
        x0, x1 = (start[0]-7.5)*2.8, (end[0]-7.5)*2.8
        z0, z1 = 103+5*start[1], 103+5*end[1]
        y = -25.5-(i % 3)*.95
        for x, z in ((x0, z0), (x1, z1)):
            m.rod(GOLD, (x, -22.68, z), (x, -24.03, z), .54, 16)
            m.tube(RUBBER, [(x, p, z, r) for p, r in (
                (-23.88, .62), (-24.45, .62), (-24.92, .48), (-25.14, .37))], 16)
        path = [(x0, -25.03, z0, .28)]
        for j in range(31):
            t = j/30
            path.append((x0+(x1-x0)*t*t*(3-2*t), y-.91*sin(tau*t/2),
                         z0+(z1-z0)*t-drop*sin(tau*t/2), .28))
        path.append((x1, -25.03, z1, .28))
        m.tube(color, path, 12)


def equalizer(m):
    faceplate(m, 65, 18, DARK)
    for i in range(21):
        x = (i-10)*2.1
        m.box(RUBBER, (x, -22.54, 65), (.52, 13.77, .22), .25, rotation=FRONT)
        for j in range(-4, 5):
            m.box(PAPER, (x+.62, -22.5, 65+1.51*j), (.46 if j else .78, .071, .07), rotation=FRONT)
        f = 65+1.82*sin(i*.83)+1.4*cos(i*.37)
        m.box(STEEL, (x, -23.32, f), (1.42, 1.76, 1.85), .24, .16, 3, FRONT)
        m.box(BLUE if i % 7 else AMBER, (x, -24.26, f), (1.25, .27, .07), rotation=FRONT)


def power(m):
    faceplate(m, 19, 18, DARK)
    for side in (-1, 1):
        for i in range(16):
            x = side*(4.68+i*1.14)
            m.box(RUBBER, (x, -22.54, 19), (.62, 12.22, .21), .28, steps=3, rotation=FRONT)
            m.box(DARK, (x-.24, -22.68, 19), (.16, 11.84, .26), rotation=FRONT)
    m.collar(GOLD, (0, -22.71, 20.48), (0, 1, 0), 2.32, 2.04, .69, 40)
    m.rod(DARK, (0, -22.46, 20.48), (0, -23.29, 20.48), 1.93, 40)
    m.box(AMBER, (0, -23.32, 21.34), (.21, 1.25, .08), rotation=FRONT)
    m.rod(RED, (0, -22.41, 15.26), (0, -22.84, 15.26), .38, 16)


def build(name):
    m = Model()
    m.box(RUBBER, (0, 3.8, 63), (55.9, 50.2, 107.5), 1.4, .75, 4)
    m.box(WOOD, (0, 2, 8), (62, 54, 4), 2.16, .69, 6)
    m.box(WOOD, (0, 2, 117.83), (62, 54, 3.66), 2.16, .69, 6)
    # Griglia d'aerazione sul coperchio, con viti a esagono incassato.
    m.box(GOLD, (0, 10, 119.66), (47.91, 21.3, .24), 1.54, .08, 6)
    m.box(DARK, (0, 10, 119.74), (47.45, 20.86, .27), 1.36, .12, 6)
    for side in (-1, 1):
        for i in range(31):
            m.box(RUBBER, ((i-15)*1.32, 10+side*4.68, 119.89), (.74, 8.53, .09), .36, steps=4)
        for x in (-22, 22):
            y = 10+side*8.95
            m.rod(STEEL, (x, y, 119.85), (x, y, 119.96), .48, 16)
            m.rod(DARK, (x, y, 119.94), (x, y, 120), .22, 6)
    for side in (-1, 1):
        x = 28.88*side
        m.box(WOOD, (x, 2, 63), (4.11, 53.84, 106.12), 1.43, .48, 5)
        m.box(GOLD, (x, -24.92, 63), (.37, .25, 105.38), .1)
        m.box(DARK, (26.35*side, -22, 63), (1.34, 3.73, 106), .42)
        for y in (-18, 19):
            wx = 24*side
            m.rod(DARK, (wx, y, 3), (wx, y, 6.6), 1.74, 16)
            for dx in (-1, 1):
                m.rod(RUBBER, (wx+dx*.38, y, 3), (wx+dx*2.39, y, 3), 3, 32)
                m.rod(STEEL, (wx+dx*2.38, y, 3), (wx+dx*2.67, y, 3), 1.26, 24)
        # Maniglie distanziate, fissate sui fianchi del rack.
        for z in (14, 111):
            m.tube(DARK, [(x, y, z+h, .59) for y, h in (
                (-24.7, -3.1), (-27, -3.1), (-28, -2.91), (-28.36, -2.26),
                (-28.36, 2.26), (-28, 2.91), (-27, 3.1), (-24.7, 3.1))], 16)
    power(m)
    for i in range(2):
        z = 35+14*i
        faceplate(m, z, 14, TEAL if i == 0 else DARK)
        for side in (-1, 1):
            vu(m, 6.32*side, z+.62, .34*sin(z+side))
            dial(m, side*17.12, z, 3.17, side*.77, GOLD)
            m.rod(AMBER, (side*20.8, -22.4, z+4.64), (side*20.8, -22.77, z+4.64), .31, 16)
    equalizer(m)
    preamp(m, 80, DARK)
    preamp(m, 92, TEAL)
    m.box(RUBBER, (0, -21.76, 99), (51.72, 1.74, 1.43), .42, .16, 3, FRONT)
    patch(m)
    m.collision((0, 0, 60), (62, 58, 120))
    return m.finish(name, 130000)


if __name__ == "__main__":
    export_static(__file__, build)
