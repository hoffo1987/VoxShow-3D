"""Mouse da montaggio senza fili, con ghiera di scorrimento e sensore ottico."""

import sys
from math import cos, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


BODY, BLACK, BRASS = "MI_Metallo", "MI_Tela", "MI_Ottone"
CREAM, STEEL = "MI_Avorio", "MI_Alluminio"


def shell(m):
    # La gobba sotto il palmo si assottiglia verso i tasti. La fuga corre
    # fino al punto in cui il guscio si chiude sopra alla ghiera.
    sections = (
        (.14, 2.71, 4.93, 0), (.24, 2.98, 5.21, 0), (.43, 3.19, 5.46, 0),
        (.58, 3.21, 5.48, 0), (.67, 3.19, 5.46, 0), (.73, 3.23, 5.49, 0),
        (.84, 3.23, 5.49, 0), (.91, 3.13, 5.4, 0), (1.01, 3.18, 5.44, 0),
        (1.17, 3.19, 5.43, 0), (1.71, 3.18, 5.16, -.09),
        (2.24, 3.07, 4.77, -.25), (2.78, 2.92, 4.06, -.46),
        (3.25, 2.66, 3.32, -.88), (3.63, 2.29, 2.63, -1.12),
        (3.98, 1.67, 1.84, -1.31), (4.11, 1.18, 1.3, -1.44),
        (4.17, .62, .68, -1.52))
    count = 64
    first = len(m.faces)
    m.loft(BODY, [[(w*cos(i*tau/count), dy+length*sin(i*tau/count), h)
                   for i in range(count)] for h, w, length, dy in sections])
    for i in range(count):
        m.surface[first+5*count+i] = (BRASS, True)
        m.surface[first+7*count+i] = (BLACK, True)
        for j in range(9, 14):
            # La giunta fra la scocca e le palette arretra verso la
            # rotella. Un listello d'ottone separa le due finiture.
            inset = (2,2,3,4,6)[j-9]
            if inset <= i < 32-inset:
                m.surface[first+j*count+i] = (CREAM, True)
            elif i in (inset-1,32-inset):
                m.surface[first+j*count+i] = (BRASS, True)
    m.tube(BLACK, [(0, length+dy, h, .069) for h, _, length, dy in sections[9:15]], 10)
    # Presa in gomma sagomata sotto il pollice e il mignolo. I denti
    # seguono i profili della scocca e si assottigliano sui bordi.
    for side in (-1, 1):
        for ridge in range(7):
            line = []
            for h, w, length, offset in sections[9:13]:
                y = -3.32+ridge*.385+.39*(h-1.17)
                x = w*(1-((y-offset)/length)**2)**.5
                line.append((side*(x-.013), y, h, .042 if h in (1.17, 2.78) else .063))
            m.tube(BLACK, line, 7)
    # Selettore della sensibilità dietro alla ghiera.
    m.box(BLACK, (0, .426, 3.927), (.97, 1.09, .152), .42, .067, 5, (-14, 0, 0))
    m.box(BRASS, (0, .442, 3.998), (.77, .87, .126), .33, .057, 5, (-14, 0, 0))
    m.box(BODY, (0, .458, 4.063), (.43, .101, .038), rotation=(-14, 0, 0))
    # Tre posizioni per la sensibilità sul dorso convesso. Le tacche
    # seguono i profili della calotta senza sporgere oltre il colmo.
    a,b = sections[14:16]
    for j in range(3):
        path = []
        t = .79-.307*j
        for i in range(-4,5):
            x = i*(.093+.041*j)
            coords = [off-length*(1-(x/w)**2)**.5 for h,w,length,off in (a,b)]
            path.append((x,coords[0]*(1-t)+coords[1]*t,a[0]*(1-t)+b[0]*t,.079))
        m.tube(BRASS if j == 1 else BLACK,path,6)
    # Pulsanti per il pollice, montati sul fianco sinistro.
    for y, angle in ((.17, -8), (1.54, -13)):
        m.box(BLACK, (-3.03, y, 1.84), (1.38, .67, .49), .32, .14, 4, (90, 0, 90+angle))
        m.box(BRASS, (-3.17, y, 1.85), (1.18, .46, .32), .21, .1, 5, (90, 0, 90+angle))
    # Porta di ricarica al centro del bordo posteriore.
    front = (90, 0, 0)
    m.box(STEEL, (0, -5.39, .87), (1.12, .51, .24), .249, .08, 6, front)
    m.box(BLACK, (0, -5.48, .87), (.97, .386, .12), .17, steps=6, rotation=front)
    m.box(BRASS, (0, -5.544, .87), (.61, .082, .041), .038, rotation=front)


def wheel(m):
    # La ghiera passa fra le due palette. I denti sporgono dalla gomma centrale.
    m.rod(BLACK, (-.47, 2.04, 2.99), (.47, 2.04, 2.99), .83, 48)
    m.rod(BRASS, (-.37, 2.04, 2.99), (.37, 2.04, 2.99), .881, 48)
    m.rod(BLACK, (-.269, 2.04, 2.99), (.269, 2.04, 2.99), .9, 48)
    for i in range(24):
        a = i*tau/24
        y, z = 2.04+.9*sin(a), 2.99+.9*cos(a)
        m.rod(BODY, (-.245, y, z), (.245, y, z), .062, 8)


def sole(m):
    # Dal piano d'appoggio sporgono solo i quattro pattini. La lente, il selettore
    # e le viti sono incassati per non sfregare sul tappetino.
    for side in (-1, 1):
        for end in (-1, 1):
            m.box(STEEL, (side*1.12, end*3.13, .087), (2.21, .85, .174),
                  .39, .065, 6, (0, 0, -side*end*38))
            x, y = side*1.89, end*1.45
            m.rod(BODY, (x, y, .17), (x, y, .07), .232, 16)
            m.rod(BLACK, (x, y, .083), (x, y, .06), .128, 6)
    m.box(BLACK, (0, 0, .145), (2.26, 2.28, .14), .78, steps=5)
    m.collar(STEEL, (0, 0, .11), (0, 0, 1), .93, .78, .12, 32)
    m.rod("MI_InOnda", (0, 0, .08), (0, 0, .054), .29, 24)
    m.box(BLACK, (0, 2.2, .123), (1.52, .64, .1), .28, steps=5)
    m.box(BRASS, (.38, 2.2, .078), (.64, .53, .09), .16, steps=5)
    for x in (-.66, -.44, -.22):
        m.box(STEEL, (x, 2.2, .069), (.084, .31, .035))


def build(name):
    m = Model()
    shell(m)
    wheel(m)
    sole(m)
    # Il pulsante laterale e la presa sporgono dalla calotta. Il pivot è al
    # centro dell'ingombro visibile, la collisione segue il corpo principale.
    for v in m.vertices:
        v.x += .103
        v.y += .037
    m.collision((.103, .037, 2.03), (6.28, 10.77, 4.06))
    return m.finish(name, 10000)


if __name__ == "__main__":
    export_static(__file__, build)
