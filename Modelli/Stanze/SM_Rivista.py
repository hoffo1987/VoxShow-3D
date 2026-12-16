"""RULLO, n. 03. Copertina serigrafata per Il traghetto, il film della sala prove."""

import sys
from math import atan2, cos, degrees, hypot, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


INK = "MI_Schermo"
PAPER = "MI_Avorio"
GOLD = "MI_Ocra"
SEA = "MI_Petrolio"
SKY = "MI_Parete"
RED = "MI_Labbra"


def print_panel(m, slot, z, points):
    """Poligoni convessi della stampa, in rilievo di frazioni di millimetro."""
    m.loft(slot, [[(x,y,h) for x,y in points] for h in (z-.037,z)], False)


def masthead(m):
    # Testata disegnata in geometria. La O richiama una bobina a cinque fori.
    def bar(x, y, w, h):
        m.box(PAPER, (x,y,1.093), (w,h,.078))
    bar(-9.03,10.88,1.16,4.62)
    for y in (10.91,12.76):
        bar(-8.14,y,1.44,.86)
    m.rod(PAPER, (-7.55,11.83,1.05), (-7.55,11.83,1.139), 1.36,40)
    m.rod(INK, (-7.55,11.83,1.106), (-7.55,11.83,1.17), .501,32)
    print_panel(m,PAPER,1.145,[(-7.49,8.57),(-6.07,8.57),(-7.43,10.81),(-8.75,10.81)])
    for x in (-5.23,-2.62):
        bar(x,11.76,1.14,2.86)
    m.loft(PAPER, [[(-3.925+r*cos(a),10.36+r*sin(a),h)
                    for r,h in ((.735,1.062),(.735,1.14),(1.875,1.14),(1.875,1.062))]
                   for a in (tau*(.5+i/56) for i in range(29))], False)
    for x in (-.98,2.18):
        bar(x,10.88,1.13,4.62)
        m.box(PAPER, (x+1.052,9.075,1.086), (2.03,1.01,.078))
    m.rod(PAPER, (7.10,10.88,1.05), (7.10,10.88,1.132), 2.36,64)
    for j in range(5):
        a = tau*j/5+tau/4
        x,y = 7.10+1.33*cos(a),10.88+1.33*sin(a)
        m.rod(INK, (x,y,1.10), (x,y,1.16), .623,24)
    m.rod(GOLD, (7.1,10.88,1.10), (7.1,10.88,1.16), .353,24)


def title(m):
    """Lettere a bastoni strette, come i titoli di coda."""
    # Coordinate in una griglia da 4 x 6. I tratti hanno una lieve sporgenza agli incroci.
    strokes = {
        "I": [[(2,0),(2,6)]],
        "L": [[(0,6),(0,0),(4,0)]],
        "T": [[(0,6),(4,6)],[(2,6),(2,0)]],
        "R": [[(0,0),(0,6),(3,6),(4,5),(4,4),(3,3),(0,3)],[(2,3),(4,0)]],
        "A": [[(0,0),(0,5),(1,6),(3,6),(4,5),(4,0)],[(0,2.6),(4,2.6)]],
        "G": [[(4,5),(3,6),(1,6),(0,5),(0,1),(1,0),(3,0),(4,1),(4,3),(2,3)]],
        "H": [[(0,0),(0,6)],[(0,3),(4,3)],[(4,0),(4,6)]],
        "E": [[(4,6),(0,6),(0,0),(4,0)],[(0,3),(3.25,3)]],
        "O": [[(1,0),(0,1),(0,5),(1,6),(3,6),(4,5),(4,1),(3,0),(1,0)]],
    }
    x = -9.93
    for glyph in "IL TRAGHETTO":
        if glyph == " ":
            x += .86
            continue
        for line in strokes[glyph]:
            for (u,v),(s,t) in zip(line,line[1:]):
                dx,dy = .293*(s-u), .458*(t-v)
                m.box(PAPER, (x+.293*u+dx/2, -11.58+.458*v+dy/2, 1.09),
                      (hypot(dx,dy)+.36, .36, .083), .17, steps=3,
                      rotation=(0,0,degrees(atan2(dy,dx))))
        x += 1.742


def cover(m):
    # Faro e traghetto sullo stesso mare del fotogramma, al tramonto.
    def rect(slot, x, y, w, h, z):
        m.box(slot, (x,y,z-.022), (w,h,.044))
    rect(SEA,0,0,19.5,15.2,1.082)
    rect(GOLD,0,3.2,19.5,8.8,1.094)
    rect(RED,0,6.65,19.5,1.9,1.108)
    m.rod(PAPER, (3.64,2.62,1.085), (3.64,2.62,1.125), 4.12,80)
    for x,y,w in ((-4.1,4.6,7.8), (-.2,5.3,4.3), (6.34,3.25,4.9), (8.18,3.72,2.3)):
        rect(RED,x,y,w,.106,1.138)
    for s in (-1,1):
        peak = [(-9.75,-1.62),(-1.06,-1.62),(-6.2,2.3),(-9.75,1.28)]
        edge = [(-9.75,-1.96),(-.28,-1.96),(-4.4,.51),(-9.75,-.42)]
        for slot,z,points in ((SKY,1.144,peak),(INK,1.157,edge)):
            p = [(s*x,y) for x,y in points]
            print_panel(m,slot,z,p if s>0 else p[::-1])
    rect(SEA,0,-1.69,19.50,.93,1.16)
    for i in range(12):
        width = 3.64+2.01*sin(i*1.67)
        rect(PAPER if i%3 else GOLD, 3.64+.87*cos(i*2.7), -1.53-.503*i, width, .122, 1.168)
        rect(SKY, -5.06+.93*sin(i*1.3), -1.8-.48*i, 3.91+1.55*sin(i*2.1), .124, 1.169)
    # Segnale a tre bande, lanterna e gabbiani.
    # Fasce complanari e contigue. La torre si rastrema in modo continuo anche
    # guardando la copertina di scorcio, senza una stampa che ne copre un'altra.
    levels = (-2.36,-1.23,-.59,.22,.86,1.67,2.31,3.16)
    for i, (low, high) in enumerate(zip(levels, levels[1:])):
        a = 1.22-(low+2.36)*.113
        b = 1.22-(high+2.36)*.113
        print_panel(m, PAPER if i%2 else INK, 1.184,
                    [(-6.32-a,low),(-6.32+a,low),(-6.32+b,high),(-6.32-b,high)])
    rect(INK,-6.32,3.22,2.74,.34,1.177)
    print_panel(m,PAPER,1.149,[(-5.65,3.8),(.46,3.87),(.46,4.87),(-5.65,4.08)])
    rect(INK,-6.32,3.91,1.58,1.38,1.162)
    rect(PAPER,-6.32,3.94,1.05,.71,1.19)
    print_panel(m,INK,1.19,[(-7.61,4.48),(-5.03,4.48),(-6.32,5.38)])
    rect(INK,-6.32,5.66,.14,1.16,1.18)
    for x,y in ((-1.8,3.21),(.39,4.01),(.69,2.72)):
        for s in (-1,1):
            m.box(INK, (x+s*.36,y,1.142), (.853,.126,.055), rotation=(0,0,24*s))
    # Scafo, due ponti finestrati e scia.
    print_panel(m, INK, 1.18, [(-3.41,-5.51),(3.33,-5.51),(4.59,-4.56),(-4.09,-4.56)])
    for i in range(2):
        y = -4.11+i*.84
        rect(INK,-.35,y,6.61-1.5*i,1.,1.183)
        for k in range(8-2*i):
            rect(PAPER,-3.04+.77*(k+i),y,.477,.44,1.20)
    rect(GOLD,.065,-4.79,7.23,.155,1.20)
    rect(INK,-1.91,-2.5,.7,.82,1.182)
    rect(INK,.51,-2.28,.116,1.27,1.182)
    rect(PAPER,-5.57,-5.63,4.84,.113,1.181)
    rect(GOLD,-3.38,-5.94,6.26,.105,1.181)
    # I quattro angoli del mirino incorniciano il fotogramma.
    for sx in (-1,1):
        for sy in (-1,1):
            rect(GOLD,8.85*sx,7.96*sy,2.65,.17,1.133)
            rect(GOLD,10.09*sx,6.93*sy,.17,1.90,1.133)
    for j in range(16):
        rect(GOLD,(j-7.5)*1.219,-13.21,.56,.45,1.12)


def build(name):
    m = Model()
    title(m)
    masthead(m)
    cover(m)
    for z in (.115,.998):
        m.box(INK, (0,0,z), (22,29,.14), .19,.056,4)
    for i in range(8):
        m.box(PAPER, (.027,.021*sin(i*3),.172+.097*i+.05),
              (21.75+.048*cos(i),28.83,.106), .082,.021,3)
    m.box(INK, (-10.76,0,.555), (.32,28.98,1.0), .15,.114,4)
    # Due punti metallici tengono insieme i fascicoli sul dorso.
    for y in (-7.16,7.16):
        m.tube(PAPER, [(x,y+dy,.56,.052) for x,dy in (
            (-10.75,-.82),(-10.92,-.79),(-10.946,-.70),
            (-10.946,.70),(-10.92,.79),(-10.75,.82))], 8)
    # Quarta di copertina. Pellicola e contatore da 3 a 1.
    m.box(SKY, (0,0,.043), (12,28.85,.042))
    for s in (-1,1):
        for j in range(16):
            m.box(PAPER, (s*5.22,(j-7.5)*1.81,.027), (.69,.89,.053), .156)
    for j in range(3):
        y = (1-j)*9.4
        m.collar(GOLD, (0,y,.031), (0,0,1), 4.08,3.83,.052,64)
        m.collar(PAPER, (0,y,.032), (0,0,1), 3.54,3.49,.051,64)
        for i in range(3-j):
            x = (i-1+j*.5)*1.71
            m.rod(PAPER,(x,y,0),(x,y,.073),.645,32)
    # Registrazione delle due tracce ottiche della pellicola, ai lati del conto alla rovescia.
    for side in (-1,1):
        for i in range(-23,24):
            y = .573*i
            power = (.42+.31*sin(.32*i)+.23*sin(.86*i+side*.44))**2
            m.box(GOLD if power > .52 else SEA, (8.22*side,y,.034),
                  (.25+power*2.7,.215,.055))
    m.collision((0,0,.6), (22,29,1.2))
    return m.finish(name, 15000)


if __name__ == "__main__":
    export_static(__file__, build)
