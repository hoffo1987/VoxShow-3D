"""Console analogica a sedici canali con banco inclinato e sezione di ascolto."""

import sys
from math import cos, degrees, radians, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


STEEL, DARK, RUBBER = "MI_Alluminio", "MI_Metallo", "MI_Tela"
WOOD, GOLD, PAPER = "MI_Legno", "MI_Ottone", "MI_Avorio"
TEAL, AMBER, BLUE, RED = "MI_Petrolio", "MI_Opale", "MI_LED", "MI_InOnda"


def track(m, x):
    y = -18.3
    m.box(RUBBER, (x, y, .21), (.58, 21.3, .15), .26, steps=3)
    m.box(DARK, (x, y, .29), (.25, 20.86, .06), .11)
    for sign in (-1, 1):
        m.box(DARK, (x+sign*.46, y, .285), (.14, 21.76, .23), .064, steps=3)
        for i in range(-10, 11):
            major = i % 5 == 0
            width = .91 if major else .45
            m.box(PAPER, (x+sign*(.61+width*.5), y+.96*i, .229), (width, .101, .053))
        m.rod(STEEL, (x, y+sign*11.16, .15), (x, y+sign*11.16, .27), .16, 8)


def master_scale(m, x, sign):
    """Legenda dei due canali di uscita, esterna alla corsa dei cursori."""
    for i, label in enumerate(("-60", "-30", "-10", "0", "+6")):
        mid, h = x+sign*3.23, -27.9+4.8*i
        for j, char in enumerate(label):
            cx = mid+(j-(len(label)-1)*.5)*.8
            if char in "+-":
                m.box(PAPER, (cx, h, .224), (.55, .096, .056))
                if char == "+":
                    m.box(PAPER, (cx, h, .231), (.096, .58, .056))
                continue
            segments = {"6":"afgedc", "3":"abgcd", "0":"abcdef", "1":"bc"}[char]
            for key, (dx, dy) in zip("abcdefg", ((0,2),(1,1),(1,-1),(0,-2),(-1,-1),(-1,1),(0,0))):
                if key in segments:
                    m.box(PAPER, (cx+dx*.257, h+dy*.265, .224),
                          (.096, .494, .056) if dx else (.479, .096, .056))
    # Iniziali di sinistra e destra tra manopola e strumento.
    path = ((1,1),(-1,1),(-1,0),(1,0),(1,-1),(-1,-1)) if sign < 0 else (
        (-1,-1),(-1,1),(.29,1),(1,.49),(1,-.49),(.29,-1),(-1,-1))
    for a,b in zip(path,path[1:]):
        m.rod(PAPER, (x+.68*a[0],21.28+.94*a[1],.21),
              (x+.68*b[0],21.28+.94*b[1],.21), .119, 8)


def fader(m, x, fraction, cap):
    track(m, x)
    py = -18.3+fraction*18.85-9.425
    # Il dito appoggia sulla concavità, il riferimento attraversa tutta la slitta.
    m.box(RUBBER, (x, py, .72), (2.31, 3.13, .91), .28, .17, 3)
    m.box(cap, (x, py, 1.14), (2.19, 3.04, .69), .21, .16, 3)
    m.box(RUBBER, (x, py, 1.49), (2.18, .24, .056))
    for sign in (-1, 1):
        # Come sul cursore mobile, la punta continua la linea sulle due coste.
        m.loft(RUBBER, [[(x+sign*u, py+sign*.31, 1.468), (x+sign*u, py-sign*.31, 1.468),
                         (x+sign*u, py, 1.12)] for u in (.94, 1.114)], False)
        m.box(cap, (x, py+sign*.94, 1.48), (2.14, 1.13, .33), .22, .13, 3, (sign*15, 0, 0))
        for i in range(3):
            m.box(cap, (x, py+sign*(.56+i*.32), 1.54+i*.086), (1.81, .093, .082),
                  rotation=(sign*15, 0, 0))


def knob(m, x, y, size, angle, cap):
    m.tube(DARK, [(x, y, h, size*r) for h, r in (
        (.17, 1.18), (.32, 1.18), (.47, 1.02), (1.65, .93), (1.83, .84))], 18)
    m.tube(cap, [(x, y, h, size*r) for h, r in (
        (1.78, .81), (1.95, .82), (2.04, .74))], 18)
    if size > 2:
        for i in range(42):
            a = i*tau/42
            u, v = x+size*sin(a), y+size*cos(a)
            m.rod(DARK, (u, v, .54), (u, v, 1.59), .097, 8)
    m.box(PAPER if cap in (TEAL, STEEL) else DARK, (x+.43*size*sin(angle), y+.43*size*cos(angle), 2.062),
          (.113, .67*size, .07), rotation=(0, 0, -degrees(angle)))
    for i in range(-4, 5):
        a = i*.58
        m.box(PAPER, (x+size*1.52*sin(a), y+size*1.52*cos(a), .213),
              (.074, .36 if i % 2 == 0 else .19, .035), rotation=(0, 0, -i*33.23))


def switch(m, x, y, tint):
    m.box(RUBBER, (x, y, .39), (1.82, 1.98, .46), .24, steps=2)
    m.box(tint, (x, y, .74), (1.51, 1.68, .55), .18, .1, 1)


def channel_keys(m, x, i):
    """Tasti per silenziare o ascoltare un solo canale."""
    mute = i in (0, 9)
    solo = i in (1, 2, 6)
    switch(m, x-1.08, -4.81, RED if mute else DARK)
    switch(m, x+1.08, -4.81, AMBER if solo else STEEL)
    # La croce e l'archetto restano visibili anche a spia spenta.
    for sign in (-1, 1):
        m.box(DARK if mute else PAPER, (x-1.08, -4.81, 1.023), (.16, 1.16, .051),
              rotation=(0, 0, sign*45))
        m.box(RUBBER, (x+1.08+sign*.38, -5., 1.032), (.235, .46, .06), .071, steps=1)
    m.tube(RUBBER, [(x+1.08+.43*cos(j*tau/16), -4.78+.45*sin(j*tau/16), 1.03, .077)
                    for j in range(9)], 6)


def transport(m, x):
    """Comandi di trasporto e coppia di scale del master."""
    m.box(RUBBER, (x, -18.22, .29), (5.66, 24.7, .31), .54, steps=4)
    m.box(GOLD, (x, -18.22, .431), (5.31, 24.37, .1), .43, steps=4)
    m.box(DARK, (x, -18.22, .492), (5.04, 24.13, .11), .33, steps=4)
    # Ogni tasto ha un simbolo in rilievo, leggibile anche a luci spente.
    for i, cap in enumerate((PAPER, TEAL, PAPER, RED)):
        y = -28.15+i*3.59
        m.box(RUBBER, (x, y, .61), (4.38, 3.38, .32), .36)
        m.box(cap, (x, y, .97), (4., 2.97, .68), .26, .18, 3)
        if i == 0:
            m.box(DARK, (x, y, 1.33), (1.38, 1.38, .13), .13)
        elif i == 1:
            m.loft(PAPER, [[(x-.51,y-.82,z), (x+.87,y,z), (x-.51,y+.82,z)] for z in (1.29,1.44)], False)
        elif i == 2:
            for side in (-1, 1):
                m.box(DARK, (x+side*.37, y, 1.33), (.44, 1.54, .13))
        else:
            m.rod(RUBBER, (x, y, 1.28), (x, y, 1.45), .79, 24)
            m.rod(RED, (x, y, 1.42), (x, y, 1.51), .55, 24)
    for sign in (-1, 1):
        for i in range(13):
            tint = RUBBER if i > 8+sign else BLUE if i < 8 else AMBER
            m.box(tint, (x+sign*1.04, -15.36+i*.638, .562), (1.73, .41, .147))
    # Grande presa frontale per il ritorno in cuffia.
    for i in (-1, 1):
        y = -2.37+i*1.81
        m.collar(STEEL, (x, y, .45), (0, 0, 1), 1.34, .78, .63, 6)
        m.collar(GOLD, (x, y, .72), (0, 0, 1), 1.17, .78, .59, 24)
        m.rod(RUBBER, (x, y, .18), (x, y, .5), .79, 24)


def needle(m, x, angle):
    y = 26.57
    m.box(DARK, (x, y, .56), (9.13, 6.32, .91), .53, .24, 4)
    m.box(GOLD, (x, y, .99), (8.64, 5.84, .19), .42, steps=4)
    m.box(AMBER, (x, y, 1.12), (8.24, 5.42, .15), .26, steps=3)
    # Tratto rosso più spesso in sovraccarico e perno metallico della lancetta.
    for start, end, tint, radius in ((-12, 8, DARK, .036), (8, 12, RED, .115)):
        m.tube(tint, [(x+4.62*sin(i*.066), y-2.27+4.62*cos(i*.066), 1.22, radius)
                      for i in range(start, end+1)], 6)
    for i in range(-12, 13):
        a = i*.066
        start = 3.94 if i % 3 == 0 else 4.31
        m.rod(DARK if i < 8 else RED, (x+start*sin(a), y-2.27+start*cos(a), 1.22),
              (x+4.62*sin(a), y-2.27+4.62*cos(a), 1.22), .04, 6)
    m.rod(RUBBER, (x, y-2.27, 1.27), (x+4.2*sin(angle), y-2.27+4.2*cos(angle), 1.27), .056, 8)
    m.box(DARK, (x, y-2.19, 1.3), (2.43, .73, .31), .28)
    m.rod(GOLD, (x, y-2.18, 1.42), (x, y-2.18, 1.51), .248, 16)
    for side in (-1, 1):
        for h in (-2.77, 2.77):
            m.rod(STEEL, (x+side*4.29, y+h, .97), (x+side*4.29, y+h, 1.135), .144, 10)


def channel_id(m, x, number):
    """Numero di canale serigrafato a sette segmenti sul nastro avorio."""
    for column, digit in enumerate(f"{number:02}"):
        mask = (0x3f, 0x06, 0x5b, 0x4f, 0x66, 0x6d, 0x7d, 0x07, 0x7f, 0x6f)[int(digit)]
        for i, (dx, dy) in enumerate(((0, 2), (1, 1), (1, -1), (0, -2), (-1, -1), (-1, 1), (0, 0))):
            if mask & (1 << i):
                m.box(DARK, (x-.43+column*.86+dx*.244, -30.3+dy*.228, .266),
                      (.114, .373, .047) if dx else (.447, .114, .047))


def strip(m, i):
    x = -50.2+i*5.25
    group = i//4
    m.box(DARK if group % 2 == 0 else TEAL, (x, 0, .05), (5.12, 63.1, .31), .36, .12, 3)
    for side in (-1, 1):
        for y in (16.46, -6.68):
            m.rod(STEEL, (x+side*2., y, .16), (x+side*2., y, .3), .24, 12)
            m.rod(RUBBER, (x+side*2., y, .27), (x+side*2., y, .34), .119, 6)
    for y in (-6.68, 16.46):
        m.box(GOLD, (x, y, .22), (2.75, .12, .078))
    m.box(PAPER, (x, -30.3, .223), (4.11, 1.34, .058), .17, steps=2)
    channel_id(m, x, i+1)
    m.box((TEAL, DARK, GOLD, RUBBER)[group], (x-1.55, -30.3, .26), (.53, .9, .05))
    fader(m, x, (.7, .52, .78, .41, .5, .64, .62, .59, .43, .38, .56, .34, .59, .73, .15, .12)[i],
          (PAPER, STEEL, PAPER, GOLD)[group])
    channel_keys(m, x, i)
    for k, tint in enumerate((TEAL, STEEL, GOLD, PAPER)):
        knob(m, x, -.72+k*4.96, 1.15, sin(1.69*i+.86*k)*1.48, tint)
    m.box(STEEL, (x, 24.14, .243), (3.5, 13.72, .214), .52, .085, 3)
    m.box(RUBBER, (x, 24.14, .26), (3.17, 13.35, .29), .36)
    # Le barre spente rimangono nel pozzetto, senza emissione luminosa.
    level = (11, 6, 8, 10, 4, 7, 8, 9, 4, 8, 5, 6, 8, 9, 2, 1)[i]
    for j in range(12):
        tint = DARK if j >= level else BLUE if j < 8 else AMBER if j < 10 else RED
        m.box(tint, (x, 18.61+j*1.01, .42), (1.96, .65, .15))
        for side in (-1, 1):
            m.box(PAPER if j < 10 else GOLD, (x+side*2.08, 18.61+j*1.01, .222),
                  (.54 if j % 4 == 0 else .22, .094, .06))


def output_meter(m):
    """Mascherina del misuratore sul bordo anteriore, solidale al poggiapolsi.

    In VoxDemoRoom il livello accende i segmenti sopra le stesse finestre.
    Passo reale 3/cos(4°) perché l'interasse di 3 cm è lungo X della stanza.
    """
    front = (90, 0, 0)
    m.box(DARK, (0,-35.92,74.6), (56.1,4.87,1.76), 1.87,.61,6,front)
    m.box(GOLD, (0,-36.74,74.6), (55.36,4.25,.25), 1.63,.092,6,front)
    m.box(RUBBER, (0,-36.846,74.6), (54.88,3.8,.115), 1.48,.04,5,front)
    for sign in (-1,1):
        x = sign*26.15
        m.rod(STEEL, (x,-36.86,74.6), (x,-36.938,74.6), .59, 20)
        m.rod(DARK, (x,-36.92,74.6), (x,-36.95,74.6), .25, 6)
    for i in range(16):
        x = (i-7.5)*3/cos(radians(4))
        m.box(DARK, (x,-36.91,74.6), (2.68,1.41,.054), .26, steps=4, rotation=front)
        m.box(TEAL if i < 12 else GOLD, (x,-36.936,74.6),
              (2.18,.87,.026), .14, steps=3, rotation=front)
        major = i in (0,4,8,12,15)
        m.box(PAPER, (x,-36.9,75.72), (.24 if major else .13,.59 if major else .27,.079),
              rotation=front)
    # La fascia inferiore separa la zona di ascolto da quella di picco.
    for lo,hi,slot in ((0,11,STEEL),(12,14,GOLD),(15,15,PAPER)):
        m.box(slot, ((lo+hi-15)*1.5,-36.905,73.43), ((hi-lo)*3+2.42,.19,.076),
              .081, steps=3, rotation=front)


def build(name):
    m = Model()
    # Piantane con tappi in gomma e traversa posteriore.
    for side in (-1, 1):
        x = side*48
        m.box(DARK, (x, 0, 3.67), (9.2, 65.5, 4.6), 2.54, .74, 5)
        m.box(WOOD, (x, 5, 34.8), (6.6, 40, 59), 1.82, .58, 5)
        for sign in (-1, 1):
            m.rod(RUBBER, (x, sign*27, 0), (x, sign*27, 1.63), 3.41, 28)
            y = 5+sign*20
            m.box(DARK, (x, y, 34.81), (7.18, 5.8, 59.4), 1.28, .48, 4)
            m.box(GOLD, (x, y, 8.53), (7.28, 5.99, .66), 1.32, .23, 4)
    m.box(DARK, (0, 19, 53), (95, 4, 17), .84, .38)
    m.box(WOOD, (0, 19, 54), (94, 4.22, 8.76), .7)
    m.box(DARK, (0, 0, 64.8), (110.44, 66, 6.8), 3, .82, 5)
    m.collision((0, 0, 31.5), (102, 52, 63))
    m.collision((0, -18.5, 72.5), (116, 37, 22))
    m.collision((0, 18.5, 76), (116, 37, 29))

    # Profili laterali a cuneo. Piano locale inclinato di dieci gradi.
    angle = radians(10)
    c, s = cos(angle), sin(angle)
    for x, width, slot in ((0, 109, DARK), (-56.11, 3.78, WOOD), (56.11, 3.78, WOOD)):
        first = len(m.vertices)
        m.box(slot, (x, .11, 75.14), (width, 71.19, 22.8), 1.34, .58, 5)
        for v in m.vertices[first:]:
            if v.z > 75:
                v.z += v.y*s/c - (3.45 if x == 0 else 2.07)
    m.box(RUBBER, (0, -33.65, 76.34), (108.5, 5.8, 5.49), 2.85, 2.31, 6)
    for i in range(129):
        x = (i-64)*.81
        m.rod("MI_Camoscio", (x-.21, -34.2, 79.08), (x+.21, -34.2, 79.08), .056, 6)
    m.box(GOLD, (0, -35.55, 71.34), (107.56, .35, .41), .16)
    first = len(m.vertices)
    m.box(RUBBER, (0, 0, -.26), (108.64, 66, .64), 1.05, .25, 4)
    for i in range(16):
        strip(m, i)

    # Pezzetti di nastro con il riferimento di ritorno per tre piste voce.
    # Il segno resta fuori dalla corsa della slitta, dalla parte delle tacche corte.
    for i, y, angle in ((0,-14.53,-6), (2,-13.02,4), (5,-15.66,-3)):
        x = -50.2+i*5.25+1.93
        m.box("MI_Camoscio", (x,y,.247), (.94,3.39,.074), .13, steps=2, rotation=(0,0,angle))
        for side in (-1,1):
            m.rod(DARK,(x-.37,y,.309),(x+.27,y+.42*side,.31),.067,5)
        m.box(PAPER, (x-.065,y+1.3,.297), (.61,.13,.042), rotation=(0,0,angle))

    # Modanatura sul fianco e rondelle a filo del noce.
    for side in (-1,1):
        x = 56.11*side
        m.box(GOLD,(x-.9*side,2,1.314),(.134,61,.118),.06)
        for y in (-27,27):
            m.rod(STEEL,(x,y,1.16),(x,y,1.47),.54,16)
            m.rod(DARK,(x,y,1.43),(x,y,1.51),.21,6)

    # Sezione stereo con mix finale, due strumenti ad ago e ascolto in cuffia.
    m.box(TEAL, (42.68, 0, .05), (22, 63.1, .31), .51)
    transport(m, 42.68)
    for sign in (-1, 1):
        x = 42.68+sign*4.98
        needle(m, x, .37 if sign < 0 else -.24)
        track(m, x)
        master_scale(m, x, sign)
        for j in range(4):
            switch(m, x, -4.51+2.67*j, BLUE if j == 0 else STEEL)
        knob(m, x, 16, 2.29, .62*sign, GOLD)
    knob(m, 42.68, 8.55, 2.66, -.36, STEEL)
    for i in range(17):
        x = -51.6+6.46*i
        m.rod(STEEL, (x, 32.16, -.07), (x, 32.16, .17), .255, 12)
        m.rod(DARK, (x, 32.16, .14), (x, 32.16, .2), .121, 6)
    for v in m.vertices[first:]:
        v.y, v.z = c*v.y-s*v.z, 83.16+s*v.y+c*v.z
    output_meter(m)
    return m.finish(name, 130000)


if __name__ == "__main__":
    export_static(__file__, build)
