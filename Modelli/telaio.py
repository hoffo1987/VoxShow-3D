"""Cartone del tappeto. Colori lineari e quote del vello in centimetri."""

import numpy as np
from numpy import abs, cos, sin, pi, exp, sqrt, arctan2, maximum, minimum


# Indaco, petrolio, verde di mare, acquamarina, avorio, miele, due ruggini.
DEEP, SEA, JADE, FOAM, BONE, GOLD, RUST, CLAY, INK, LIGHT, SAND = range(11)
DYES = np.array([
    (.010,.042,.063), (.018,.105,.122), (.043,.201,.198), (.184,.374,.309),
    (.858,.688,.432), (.81,.384,.069), (.592,.122,.040), (.35,.055,.026),
    (.006,.026,.035), (.942,.566,.167), (.54,.349,.165)
], dtype='f')
LEVELS = np.array([.50,.518,.521,.535,.578,.562,.572,.551,.481,.567,.54],dtype='f')


def chart(x, y):
    """Una casella è un nodo. La scansione dell'ordito arrotonda le curve del disegno."""
    dye = np.full(x.shape,SEA,dtype='u1')

    def paint(mask, color):
        dye[mask] = color

    def star(cx,cy,r,color):
        dx,dy = abs(x-cx)/r,abs(y-cy)/r
        paint((dx*1.35+.32)*(dy+.32)<.43,color)

    # La costa degrada dietro l'orizzonte. I settori chiari hanno contorni in lana scura.
    back = 24+41*exp(-((x+122)/50)**2)+8*exp(-((x+66)/33)**2)
    paint(y<back,JADE)
    paint((y>back-4)&(y<back-2.85),SEA)
    paint(y<back-9,SEA)
    paint(y<back-11,DEEP)
    paint(y<back-14,SEA)
    # Mare lontano, sole e corona. Le punte a grani richiamano il filo del cuscino.
    dx,dy = x-67,y-35
    radius = sqrt(dx*dx+dy*dy)
    angle = arctan2(dx,dy)
    paint((radius<57.4)&(dy>=-4),DEEP)
    paint((radius<54.3)&(dy>=-4),SEA)
    arc = (dy>-3.5)&(radius>33)
    for r,w,c in ((57.5,1.08,GOLD),(53.6,.64,SAND),(41.1,1.26,BONE),
                  (38.1,.65,GOLD),(35.9,.8,CLAY)):
        paint(arc&(abs(radius-r)<w*.5),c)
    step = angle*18/pi
    stripe = abs(step-np.rint(step))*radius*pi/18
    end = np.where(np.rint(step)%2==0,65,57.8)
    paint((dy>5)&(stripe<.39)&(radius>44)&(radius<end),GOLD)
    paint((dy>5)&(stripe<1.)&(radius>44)&(radius<49.2-.94*stripe),LIGHT)
    paint((dy>5)&(stripe+.61*abs(radius-end-2.9)<1.07),BONE)
    # La sfumatura nasce mescolando due matasse, senza passaggi di colore piatti.
    face = radius < 34.6
    paint(face,RUST)
    paint(face&(dy>5.8),GOLD)
    paint(face&(dy>21),LIGHT)
    for h in (6.2,21.1):
        paint(face&(abs(dy-h-.27*sin(.61*dx))<.42),GOLD if h>10 else RUST)
    for z,b,t in ((-.62,.71,SEA),(-5,1.02,SEA),(-10.2,1.45,JADE),
                  (-16,1.83,SEA),(-21.8,2.1,SEA),(-28.2,2.57,JADE)):
        paint(face&(abs(dy-z)<b),t)
    paint(face&(dy<-5)&(dy>-6.7),BONE)
    # Piccoli segni in cielo e stelle a quattro punte.
    for cx,cy,r,c in ((-106,92,7.8,LIGHT),(-119,83,2.65,BONE),(-87,85,1.9,SAND),
                       (-10,70,4.7,BONE),(3,81,1.97,GOLD),(-27,88,2.7,GOLD),
                       (121,87,4.66,LIGHT),(114,97,1.8,BONE)):
        star(cx,cy,r,c)
    for cx,cy,w in ((-75,74,13.4),(-55,79,22),(-42,75,10),(-27,53,19.5),
                    (-16,49,10),(0,51,5),(126,65,6),(129,61,8)):
        paint(abs(y-cy)<.69*maximum(0,1-((x-cx)/w)**2),FOAM)
    # Una sola onda a due lobi, con nastri di altezza diversa. I pieni in
    # ruggine si assottigliano al passaggio sotto il sole, come un pennello.
    crest = 7+30*cos((x+95)*pi/141)+5*sin((x+63)*pi/73)
    crest -= 7*exp(-((x-76)/63)**2)
    d = crest-y
    belly = 10.1+6.6*cos((x+70)*pi/104)
    paint(d>0,INK)
    paint(d>1.3,BONE)
    paint(d>3.7,FOAM)
    paint(d>6.8,SEA)
    paint(d>7.9,DEEP)
    paint(d>11,JADE)
    paint(d>16,SEA)
    paint(d>17.6,GOLD)
    paint(d>19.1,DEEP)
    paint(d>21,CLAY)
    paint(d>23,RUST)
    paint(d>23+belly,GOLD)
    paint(d>25+1.15*belly,LIGHT)
    paint(d>26+1.15*belly,BONE)
    paint(d>29+1.1*belly,INK)
    paint(d>30+1.1*belly,DEEP)
    paint(d>38+1.15*belly,JADE)
    paint(d>39.4+1.15*belly,DEEP)
    # Onde di ritorno, in controfase. Il colore di fondo respira fra i due gruppi.
    down = y+79-12*sin((x+69)*pi/114)-10*sin((x-37)*pi/149)
    paint(down<8,SEA)
    paint(down<7,DEEP)
    paint(down<3.6,FOAM)
    paint(down<2,JADE)
    paint(down<-2.7,SEA)
    paint(down<-4.2,INK)
    paint(down<-5.4,BONE)
    paint(down<-7,JADE)
    paint(down<-9,SEA)
    paint(down<-15,DEEP)
    paint(down<-16,SEA)
    # Riflessi orizzontali interrotti dalle creste.
    for j in range(10):
        w = (27-1.88*j)*(1+.22*cos(2.4*j))
        delta = (dx-5*sin(j*2.7))/w
        z = 5.3-j*3.94
        paint((abs(y-z)<maximum(0,1-delta**4)*(.6+.48*cos(j*2)**2))&(d<-.72),
              (LIGHT,RUST,GOLD,BONE)[j%4])
    # Quattro lune sulla porzione di campo libera fra i due nastri.
    for i,(cx,cy,r) in enumerate(((-113,-32,2.18),(-98,-34,3.55),
                                  (-81,-37,5.51),(-59,-44,8.35))):
        q = sqrt((x-cx)**2+(y-cy)**2)
        if i==3:
            paint(q<r+5.2,DEEP)
        paint(q<r,GOLD if i==3 else BONE)
        if i==3:
            paint(abs(q-r-2.0)<.42,SAND)
            paint(abs(q-r-3.72)<.325,GOLD)
    # Cornice a gradini. Le losanghe e i piccoli pettini cambiano verso sui quattro lati.
    a,b = abs(x),abs(y)
    mx,my = 151.7-a,129.35-b
    edge = minimum(mx,my)
    for width,c in ((17.6,DEEP),(16.8,GOLD),(16.12,DEEP),(13.8,BONE),
                    (12.52,CLAY),(11.77,RUST),(10.9,DEEP),(4.1,RUST),
                    (3.15,INK),(2.36,GOLD),(1.8,SEA)):
        paint(edge<width,c)
    # Riquadri d'angolo e rombi di legatura sul bordo tessuto.
    horizontal = my<mx
    u = np.where(horizontal,a/(144.2/11),b/(121.85/9))
    v = abs(edge-7.5)
    t = abs(u-np.rint(u))
    corner = (mx<14)&(my<14)
    stripe = ~corner&(v<3.23)
    paint(stripe&(t*9.5+v<2.66),GOLD)
    paint(stripe&(t*9.5+v<1.46),RUST)
    paint(stripe&(t*9.5+v<.66),BONE)
    paint(stripe&(abs(t-.42)*12+v<1.13),BONE)
    q = abs(mx-7.5)+abs(my-7.5)
    paint(corner,DEEP)
    for radius,c in ((6.04,SAND),(5.09,INK),(4.13,RUST),(2.76,LIGHT),(1.61,DEEP)):
        paint(q<radius,c)
    # Chiusa la lana c'è una breve fascia rasa, su cui si vedono trama e catene.
    paint(mx<0,SAND)
    paint((mx<-.26)&(mx>-2.73),BONE)
    paint((mx<-.71)&(mx>-1.16),RUST)
    paint((mx<-1.34)&(mx>-1.67),SEA)
    paint(mx<-2.7,SEA)
    paint(mx<-3.02,DEEP)
    return dye
