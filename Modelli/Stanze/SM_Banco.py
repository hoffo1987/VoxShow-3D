"""Console analogica a sedici canali con banco inclinato e sezione di ascolto."""

import sys
from math import cos, radians
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import export_model
from canali import (
    C, S, PANEL, Console, knob, needle, rear_labels, screw, strip, toggle, track
)
from mobile_banco import cabinet
from prese_banco import console_rear
from regia import (
    AMBER, BLUE, COPPER, DARK, GOLD, PAPER, RED, RUBBER, STEEL, TEAL
)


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
            m.box(tint, (x+sign*1.04, -15.36+i*.638, .562), (1.73, .41, .147), .09, .04)
    # Grande presa frontale per il ritorno in cuffia.
    for i in (-1, 1):
        y = -2.37+i*1.81
        m.collar(STEEL, (x, y, .45), (0, 0, 1), 1.34, .78, .63, 6)
        m.collar(GOLD, (x, y, .72), (0, 0, 1), 1.17, .78, .59, 24)
        m.rod(RUBBER, (x, y, .18), (x, y, .5), .79, 24)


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


def master(m):
    m.box(PANEL,(42.68,0,.05),(22,63.1,.31),.51,.088,4)
    transport(m,42.68)
    for sign in (-1,1):
        x = 42.68+sign*4.98
        needle(m,x,.37 if sign<0 else -.24)
        # I due cursori restano oggetti mobili distinti, come in VoxDemoRoom.
        track(m,x)
        for j in range(4):
            y = -4.51+2.67*j
            toggle(m,x,y,BLUE if j==0 else STEEL)
            m.box(DARK,(x,y,1.),(.863,.154,.039),.055)
        knob(m,x,16,2.29,.62*sign,GOLD)
        for y in (-30.52,-6.76,6.11,21.09,30.686):
            screw(m,42.68+10.06*sign,y,r=.309)
    knob(m,42.68,8.55,2.66,-.36,COPPER)


def build(name,sections=None):
    m = Console()
    def mark(key,start):
        if sections is not None:
            sections[key] = range(start,len(m.vertices))
        return len(m.vertices)

    cabinet(m)
    output_meter(m)
    m.collision((0,0,31.5), (102,52,63))
    m.collision((0,-18.5,72.5), (116,37,22))
    m.collision((0,18.5,76), (116,37,29))
    start = mark('cabinet',0)
    console_rear(m)
    rear_labels(m)
    first = mark('rear',start)
    m.box(RUBBER,(0,0,-.26),(108.64,66,.64),1.05,.25,4)
    for i in range(16):
        strip(m,i)
    for i in range(17):
        screw(m,-51.6+6.46*i,32.16,.06,.237)
    # Punti di ritorno a matita sul nastro lungo le piste della voce.
    for i,y,angle in ((0,-14.53,-6),(2,-13.02,4),(5,-15.66,-3)):
        x = -50.2+i*5.25+1.93
        m.box(PAPER,(x,y,.247),(.904,3.39,.074),.095,steps=2,rotation=(0,0,angle))
        for side in (-1,1):
            m.rod(DARK,(x-.37,y,.309),(x+.27,y+.42*side,.31),.067,5)
        m.box(COPPER,(x-.065,y+1.3,.297),(.61,.13,.042),rotation=(0,0,angle))
    start = mark('channels',first)
    master(m)
    mark('master',start)
    for v in m.vertices[first:]:
        v.y,v.z = C*v.y-S*v.z,83.16+S*v.y+C*v.z
    return m.complete(name,850000)


def assemble(name,fabric_folder):
    from banco_ottico import generate, leather
    from finiture_banco import generate as legends
    generate(fabric_folder,False)
    leather(fabric_folder)
    legends(fabric_folder)
    return build(name)


if __name__ == "__main__":
    export_model(__file__,assemble,with_textures=True)
