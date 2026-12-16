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
    m.collar(STEEL, (x, -22.66, z), (0, 1, 0), 1.17*size, 1.08*size, .42, 24)
    if size > 2:
        # Bordo dell'attenuatore zigrinato e calotta incassata.
        for i in range(32):
            a = tau*i/32
            u, h = x+size*cos(a), z+size*sin(a)
            m.rod(DARK, (u, -23.07, h), (u, -24.38, h), .128, 6)
        m.collar(GOLD, (x, -24.67, z), (0, 1, 0), size*.87, size*.815, .22, 40)
    m.rod(PAPER if slot == STEEL else RUBBER, (x+.18*size*sin(angle), -24.76, z+.18*size*cos(angle)),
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
    for start, end, tint, radius in ((-15, 10, RUBBER, .047), (10, 15, RED, .139)):
        m.tube(tint, [(x+5.04*sin(i*.057), -23.31, z-2.46+5.04*cos(i*.057), radius)
                      for i in range(start, end+1)], 6)
    for i in range(-15, 16):
        a = i*.057
        r = 4.13 if i % 5 == 0 else 4.63
        m.rod(RUBBER if i < 10 else RED, (x+r*sin(a), -23.33, z-2.46+r*cos(a)),
              (x+5.04*sin(a), -23.33, z-2.46+5.04*cos(a)), .045, 6)
    m.rod(DARK, (x, -23.41, z-2.46), (x+4.72*sin(angle), -23.41, z-2.46+4.72*cos(angle)), .063, 8)
    m.box(RUBBER, (x, -23.42, z-2.39), (2.18, .86, .32), .36, rotation=FRONT)
    m.rod(GOLD, (x, -23.56, z-2.39), (x, -23.7, z-2.39), .31, 16)
    for sign in (-1, 1):
        m.box(DARK, (x+sign*2.99, -23.32, z-1.81), (2.61, .19, .13), .09, rotation=FRONT)
        for h in (-2.82, 2.82):
            m.rod(STEEL, (x+sign*5.15, -23.17, z+h), (x+sign*5.15, -23.34, z+h), .154, 12)


def preamp(m, z, slot):
    faceplate(m, z, 12, slot)
    for i in range(6):
        x = (i-2.5)*7.52
        # Connettori frontali a tre poli, spie di livello e attenuatori.
        m.box(DARK, (x, -22.62, z+2.25), (5.33, 5.42, .51), .86, .21, 4, FRONT)
        for sign in (-1, 1):
            m.rod(STEEL, (x+2.04*sign, -22.84, z+2.25-2.04*sign),
                  (x+2.04*sign, -23, z+2.25-2.04*sign), .24, 12)
        m.collar(STEEL, (x, -22.99, z+2.25), (0, 1, 0), 2.26, 1.78, 1.04, 28)
        m.rod(RUBBER, (x, -22.47, z+2.25), (x, -23, z+2.25), 1.81, 24)
        m.box(STEEL, (x, -23.3, z+4.46), (1.66, .72, 1.48), .27, .16, 3, FRONT)
        for j in range(3):
            u, h = x+sin(j*tau/3), z+2.25+cos(j*tau/3)
            m.collar(GOLD, (u, -23.05, h), (0, 1, 0), .32, .19, .13, 12)
        dial(m, x, z-2.74, 1.56, sin(i+z)*1.37, GOLD if slot == TEAL else STEEL)
        m.rod(BLUE if i % 3 else AMBER, (x+2.57, -22.42, z-1.15), (x+2.57, -22.76, z-1.15), .24, 12)


def patch_lead(m, x0, z0, x1, z1, layer, drop, color):
    """Raccordo morbido fra le spine. I ponti che si incrociano passano a profondità diverse."""
    path = []
    for j in range(41):
        t = j/40
        h = t*t*(3-2*t)
        bow = sin(tau*t/2)
        # Le estremità escono in asse dai pressacavi prima della caduta.
        fall = bow*bow/(.15+.85*bow)
        y = -25.03-(1.14+layer*.98)*(1-(1-bow)**5)
        path.append((x0+(x1-x0)*h, y, z0+(z1-z0)*h-drop*fall, .28))
    m.tube(color, path, 10)


def patch(m):
    faceplate(m, 108, 16, DARK)
    for row in range(3):
        z = 103+5*row
        m.box(RUBBER, (0, -22.52, z), (45.82, 3.2, .14), .39, rotation=FRONT)
        for i in range(16):
            x = (i-7.5)*2.8
            m.collar(STEEL, (x, -22.88, z), (0, 1, 0), .84, .48, .71, 16)
            m.rod(DARK, (x, -22.56, z), (x, -22.76, z), .5, 12)
        for i, tint in enumerate((PAPER, TEAL, PAPER, GOLD)):
            mid = (i-1.5)*11.2
            m.box(tint, (mid, -22.53, z+1.98), (10.84, .74, .11), .16, rotation=FRONT)
            for dx in (-2.8, 0, 2.8):
                m.box(DARK, (mid+dx, -22.598, z+1.98), (.075, .69, .047), rotation=FRONT)
            # Numeri progressivi 01–16. Stessa posizione sulle tre file
            # per poter seguire i collegamenti anche sotto i cavi.
            for col in range(4):
                u = mid+(col-1.5)*2.8
                for j, digit in enumerate(f"{4*i+col+1:02}"):
                    mask = (0x3f,0x06,0x5b,0x4f,0x66,0x6d,0x7d,0x07,0x7f,0x6f)[int(digit)]
                    for k,(dx,dz) in enumerate(((0,2),(1,1),(1,-1),(0,-2),(-1,-1),(-1,1),(0,0))):
                        if mask & (1 << k):
                            m.box(PAPER if tint == TEAL else DARK,
                                  (u+(j-.5)*.544+dx*.155,-22.596,z+1.98+dz*.128),
                                  (.076,.226,.041) if dx else (.277,.076,.041), rotation=FRONT)
    # Bordi del percorso fissati ai bocchettoni, curva a U più profonda sui ponti lunghi.
    for i, (start, end, drop, color) in enumerate((
            ((0, 0), (3, 0), 9, RUBBER), ((1, 1), (6, 0), 15, "MI_Ocra"),
            ((4, 2), (7, 1), 9, TEAL), ((8, 0), (12, 0), 11, RUBBER),
            ((10, 2), (15, 1), 15, TEAL), ((13, 1), (15, 0), 8, "MI_Ocra"))):
        x0, x1 = (start[0]-7.5)*2.8, (end[0]-7.5)*2.8
        z0, z1 = 103+5*start[1], 103+5*end[1]
        for x, z in ((x0, z0), (x1, z1)):
            m.rod(GOLD, (x, -22.68, z), (x, -24.03, z), .54, 16)
            m.tube(RUBBER, [(x, p, z, r) for p, r in (
                (-23.88, .62), (-24.45, .62), (-24.92, .48), (-25.14, .37))], 16)
            for h in (-24.05, -24.33):
                m.collar(color, (x, h, z), (0, 1, 0), .685, .58, .146, 12)
            for p in (-24.63, -24.84):
                m.rod(RUBBER, (x, p, z), (x, p-.092, z), .617 if p > -24.8 else .53, 12)
        patch_lead(m, x0, z0, x1, z1, i % 3, drop, color)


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
        m.box((GOLD, STEEL, TEAL)[i//7], (x, -22.5, 57.39), (1.74, .6, .13), .13, rotation=FRONT)
        for dz in (-.58, .58):
            m.box(DARK, (x, -24.25, f+dz), (1.12, .12, .096), rotation=FRONT)


def cooling(m, side):
    """Due bocche laterali abbinate al dissipatore sul tetto del mobile."""
    for z in (29., 95.):
        m.box(DARK, (side*30.94, 3., z), (25.64, 15.43, .46), 1.46, .18, 5, (90, 0, 90))
        m.box(RUBBER, (side*31.16, 3., z), (23.71, 13.41, .15), .97, steps=4, rotation=(90, 0, 90))
        for i in range(-4, 5):
            m.box(DARK, (side*31.42, 3., z+1.39*i), (1.45, 22.95, .53), .57, .17, 3, (0, side*27, 0))
        for u in (-8.74, 14.74):
            for dh in (-6.77, 6.77):
                m.rod(GOLD, (side*31.08, u, z+dh), (side*31.33, u, z+dh), .32, 12)
    # Maniglia laterale per caricare il rack piegata nella piastra.
    m.box(DARK, (side*30.94, 3., 63), (21.4, 12.62, .68), 2.09, .27, 6, (90, 0, 90))
    m.box(RUBBER, (side*31.29, 3., 63), (16.71, 9.18, .13), 1.43, steps=5, rotation=(90, 0, 90))
    m.tube(STEEL, [(side*x, y, z, .51) for x,y,z in (
        (31., -4.78, 65.39), (31.77, -4.78, 65.36), (32.06, -4.78, 64.93), (32.1, -4.78, 60.51),
        (32.1, -4.44, 60.02), (32.1, -3.72, 59.65), (32.1, 9.72, 59.65), (32.1, 10.44, 60.02),
        (32.1, 10.78, 60.51), (32.06, 10.78, 64.93), (31.77, 10.78, 65.36), (31., 10.78, 65.39))], 12)
    m.rod(DARK, (side*32.1, -3.3, 59.65), (side*32.1, 9.3, 59.65), .96, 20)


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
    m.tube(AMBER, [(1.26*sin(a),-23.32,20.48+1.26*cos(a),.097)
                   for a in (.63+(tau-1.26)*i/28 for i in range(29))], 8)
    m.rod(RED, (0, -22.41, 15.26), (0, -22.84, 15.26), .38, 16)


def corner_guards(m):
    """Paraspigoli della cassa trasportabile. Risvoltano sul coperchio
    lasciando libera la zona centrale su cui poggiano le cuffie."""
    for side in (-1,1):
        x = side*27.87
        for end in (-1,1):
            y = 2+end*23.47
            for z in (8,117.83):
                # Cantonale curvato e rivetti incassati dal lato del manico.
                m.box(DARK,(x,y,z),(6.56,6.93,3.99),2.13,.53,5)
                m.box(GOLD,(x,y,z),(6.63,7.02,.52),2.16,.145,5)
                m.box(DARK,(side*31,y-end*3.54,z),(11.64,3.06,.54),
                      1.07,.23,5,(90,0,90))
                for dy in (-6.83,-3.18):
                    u = y+end*dy
                    m.rod(STEEL,(side*31.13,u,z),(side*31.36,u,z),.51,16)
                    m.rod(RUBBER,(side*31.32,u,z),(side*31.41,u,z),.21,6)
            for dx in (-1.63,1.63):
                m.rod(STEEL,(x+dx,y,119.7),(x+dx,y,119.969),.48,16)
                m.rod(RUBBER,(x+dx,y,119.94),(x+dx,y,119.996),.23,6)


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
        cooling(m, side)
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
            for j in range(8):
                x = side*(2.18+j*1.17)
                m.box(DARK, (x, -22.59, z-4.85), (1., 1.38, .44), .18, steps=2, rotation=FRONT)
                m.box((BLUE if j < 5+i else AMBER if j == 5+i else RUBBER), (x, -22.82, z-4.85),
                      (.65, .99, .22), .16, steps=2, rotation=FRONT)
    equalizer(m)
    preamp(m, 80, DARK)
    preamp(m, 92, TEAL)
    m.box(RUBBER, (0, -21.76, 99), (51.72, 1.74, 1.43), .42, .16, 3, FRONT)
    # Feritoie e viti di fissaggio sulla traversa sotto il pannello.
    for side in (-1, 1):
        m.rod(STEEL, (side*24.46, -22.43, 99), (side*24.46, -22.61, 99), .43, 12)
        m.rod(RUBBER, (side*24.46, -22.58, 99), (side*24.46, -22.65, 99), .21, 6)
        for i in range(6):
            m.box(STEEL, (side*(1.9+i*3.74), -22.47, 99), (3.17, .45, .22), .2, steps=3, rotation=FRONT)
    patch(m)
    # La presa 13 della prima fila accoglie il jack delle cuffie. Una ghiera
    # e l'icona a rilievo si leggono anche quando la spina copre il numero.
    x = 12.6
    m.collar(GOLD, (x,-23.11,113), (0,1,0), 1.14, .85, .23, 24)
    m.tube(GOLD, [(x+.84*cos(a),-25.05,117.42+.84*sin(a),.103)
                  for a in (i*tau/24 for i in range(13))], 6)
    for side in (-1, 1):
        m.box(GOLD,(x+.74*side,-25.03,117.21),(.39,.84,.19),.17,steps=2,rotation=FRONT)
        # Rivestimento antiscivolo fra le due ghiere.
        for z in (14,111):
            m.rod(RUBBER,(28.88*side,-28.36,z-1.94),(28.88*side,-28.36,z+1.94),.81,14)
            for h in (-1.88,1.88):
                m.rod(GOLD,(28.88*side,-28.36,z+h-.14),(28.88*side,-28.36,z+h+.14),.86,14)
    corner_guards(m)
    m.collision((0, 0, 60), (62, 58, 120))
    return m.finish(name, 130000)


if __name__ == "__main__":
    export_static(__file__, build)
