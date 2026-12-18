"""Prese da 6,35 mm e sei ponti bilanciati. Quote in centimetri.

Riferimenti per il pannello, le boccole, i dadi e i cavi con fascia di colore
https://www.neutrik.com/en/product/npp-tb
https://www.neutrik.com/en/product/nrj6hm-1
https://www.neutrik.com/en/product/nrj-nut-mn
https://www.canford.co.uk/Images/ItemImages/large/43-5041_02.jpg
https://www.neutrik.com/en/product/np3x-b
https://hosatech.com/products/analog-audio/patch-cables/css-800-patch/
"""

from math import cos, pi, sin, sqrt, tau

from mathutils import Vector

from regia import (STEEL, DARK, RUBBER, GOLD, PAPER, TEAL,
                   CORD_BLACK, CORD_TEAL, CORD_OCHRE)

RADIUS = .238
SIDES = 16
SOCKET_Y = -23.235
BOOT_Y = -27.075

# Porte alle estremità (colonna e fila da zero), caduta, profondità e colore.
LEADS = (
    ((0, 0), (3, 0), 6.24, 29.46, CORD_BLACK),
    ((1, 1), (6, 0), 7.59, 30.59, CORD_OCHRE),
    ((4, 2), (7, 1), 7.70, 31.47, CORD_TEAL),
    ((8, 0), (12, 0), 7.21, 29.58, CORD_BLACK),
    ((10, 2), (15, 1), 11.59, 31.23, CORD_TEAL),
    ((13, 1), (15, 0), 5.53, 29.49, CORD_OCHRE),
)


def port(col, row):
    return (col-7.5)*2.8, 103+5*row


def cable_path(start, end, drop, depth):
    # Due quarti di cerchio all'uscita delle spine, poi due curve di Bézier
    # si incontrano con tangente orizzontale nel punto più basso dell'ansa.
    x0,z0 = port(*start)
    x1,z1 = port(*end)
    bottom = min(z0,z1)-drop
    width = x1-x0
    middle = x0+(.50-.004*(z0-z1))*width
    turn = depth+BOOT_Y

    def leg(x,z,sign):
        points = []
        bias = sign*width*.007
        height = sqrt(1-bias*bias)
        for i in range(17):
            angle = i*pi/32
            advance = turn*(1-cos(angle))
            points.append((x+bias*advance,BOOT_Y-turn*sin(angle),z-height*advance))
        u,_,v = points[-1]
        # Il ponte corto, a destra, ha una curva più stretta.
        lift = (v-bottom)*(.62 if width < 7 else .76)
        run = abs(middle-u)*(.89 if width < 7 else .58)
        for i in range(1,23):
            t = i/22
            s = 1-t
            points.append((u*s**3+3*s*s*t*(u+bias*lift)+3*s*t*t*(middle-run*sign)+t**3*middle,
                           -depth+sin(.39*x0)*.39*t*t*(3-2*t),
                           v*s**3+3*s*s*t*(v-height*lift)+(3*s+t)*t*t*bottom))
        return points
    return leg(x0,z0,1)+leg(x1,z1,-1)[-2::-1]


def socket(m, col, row):
    x,z = port(col,row)
    phones = col == 12 and row == 2

    def turn(slot, profile, n=22):
        # Profondità positiva verso l'interno, zero al contatto con la spina.
        m.loft(slot,[[(x+r*cos(a),SOCKET_Y+d,z+r*sin(a))
                      for a in (i*tau/n for i in range(n))]
                     for d,r in profile], closed=True)

    # La battuta nera affiora dietro il dado. L'anello più largo distingue
    # la presa 13 della prima fila anche con il connettore in sede.
    if phones:
        turn(GOLD,((.807,1.017),(.734,1.084),(.605,1.084),(.572,1.043),
                   (.572,.941),(.607,.915),(.727,.865),(.819,.865)),48)
        turn(TEAL,((.803,.936),(.624,.935),(.613,.848),(.804,.834)),40)
    turn(RUBBER,((.785,.85),(.68,.864),(.609,.852),(.59,.794),
                 (.59,.53),(.785,.53)))
    turn(DARK,((.604,.753),(.533,.733),(.53,.524),(.65,.524)),16)

    # Gli spigoli del dado hanno un piccolo smusso. Il bordo circolare
    # sui due piani di appoggio disegna le lunette sul fianco esagonale.
    phase = pi/6+.19*sin(3.21*row+4.574*col)
    angles = [phase+i*pi/3+t for i in range(6)
              for t in (.047,.277,.524,.770,pi/3-.047)]
    rings = []
    for depth, radius, flat in ((.548,.661,False),(.47,.669,True),(.249,.669,True),
                                 (.18,.657,False),(.18,.569,False),(.207,.538,False),
                                 (.554,.532,False)):
        ring = []
        for a in angles:
            r = radius/cos((a-phase)%(pi/3)-pi/6) if flat else radius
            ring.append((x+r*cos(a),SOCKET_Y+depth,z+r*sin(a)))
        rings.append(ring)
    m.loft(GOLD if phones else STEEL, rings, False, closed=True)

    # Due creste della filettatura a vista, imbocco svasato, fondo in ombra.
    turn(DARK,((.624,.545),(.184,.545),(.13,.519),(.128,.442),(.612,.442)),18)
    turn(STEEL,((.163,.474),(.145,.505),(.119,.518),(.098,.482),
                (.073,.519),(.054,.519),(.016,.488),(.0,.449),
                (.0,.383),(.042,.33),(.232,.328),(.224,.469)),26)
    turn(GOLD if phones else DARK,((.552,.358),(.253,.362),(.223,.328),
                                    (.247,.322),(.624,.322)),18)
    m.rod(RUBBER,(x,-22.46,z),(x,-22.65,z),.393,20)


def knurl(m, x, z, slot):
    # Le creste a diamante nascono nell'incrocio delle due eliche.
    # Il filetto di chiusura del manicotto copre i due bordi della lavorazione.
    steps, rows = 54,8
    first = len(m.vertices)
    for i in range(rows+1):
        y = SOCKET_Y-.693-.824*i/rows
        for j in range(steps):
            r = .659 if (i+j)%2 and 0<i<rows else .607
            a = tau*j/steps
            m.vertices.append(Vector((x+r*cos(a),y,z+r*sin(a))))
    # I triangoli hanno una diagonale diversa a seconda del dente.
    for i in range(rows):
        for j in range(steps):
            a = first+i*steps+j
            b = first+i*steps+(j+1)%steps
            c,d = b+steps,a+steps
            if (i+j)%2:
                a,b,c,d = b,c,d,a
            m.face((a,b,c),slot)
            m.face((a,c,d),slot)
    m.face(reversed(range(first,first+steps)),slot)
    m.face(range(first+steps*rows,first+steps*(rows+1)),slot)


def plug(m, x, z, color):
    def shell(slot, profile, n=24):
        m.tube(slot,[(x,SOCKET_Y-t,z,r) for t,r in profile],n)

    # L'invito entra nella presa, la spalla si ferma sul bordo del jack.
    shell(STEEL,((-.37,.312),(-.01,.312),(.01,.425),(.04,.549),
                 (.088,.578),(.226,.578),(.254,.551)))
    shell(DARK,((.221,.524),(.263,.586),(.294,.601),(.593,.601),(.664,.593)))
    shell(GOLD,((.276,.578),(.312,.619),(.386,.619),(.402,.595)))
    # Due anelli dello stesso colore alle estremità di ciascun ponte.
    tint = {CORD_BLACK:PAPER, CORD_OCHRE:GOLD, CORD_TEAL:TEAL}[color]
    shell(tint,((.431,.591),(.465,.616),(.59,.616),(.622,.573)))
    shell(DARK,((.603,.567),(.646,.638),(.695,.638),(.752,.602),
                (1.463,.602),(1.524,.638),(1.574,.638),(1.608,.568)))
    knurl(m,x,z,STEEL if color != CORD_OCHRE else GOLD)
    shell(tint,((1.58,.567),(1.618,.616),(1.791,.616),(1.834,.554)))
    shell(DARK,((1.802,.534),(1.853,.606),(2.036,.582),
                 (2.107,.523),(2.14,.47)))
    shell(STEEL,((2.039,.542),(2.082,.548),(2.134,.535),(2.179,.501)))
    # Quattro gole si stringono verso la calza, con battute in gomma.
    shell(RUBBER,((2.124,.45),(2.193,.498),(2.395,.475),(2.444,.435),
                  (2.477,.368),(2.555,.368),(2.575,.447),(2.79,.427),
                  (2.817,.342),(2.901,.342),(2.925,.408),(3.113,.386),
                  (3.15,.314),(3.229,.314),(3.264,.366),(3.442,.347),
                  (3.463,.279),(3.546,.279),(3.581,.332),(3.74,.307),
                  (3.818,.278),(SOCKET_Y-BOOT_Y+.018,RADIUS)),20)


def patch(m):
    for row in range(3):
        for col in range(16):
            socket(m,col,row)

    # Rack.tube applica lo stesso sviluppo cilindrico ai ponti e ai fasci posteriori.
    for start,end,drop,depth,color in LEADS:
        for jack in (start,end):
            plug(m,*port(*jack),color)
        points = cable_path(start,end,drop,depth)
        m.tube(color,[(*p,RADIUS) for p in points],SIDES)
