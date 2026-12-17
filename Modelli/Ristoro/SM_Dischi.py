"""Credenza porta dischi, giradischi a cinghia e ricevitore analogico."""
import sys
from pathlib import Path
from math import cos, sin, pi, tau

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Ali"))
from banco_ala import Joinery
from comune import export_static

W, O, B, K, S = 'MI_Noce','MI_Legno','MI_Ottone','MI_Metallo','MI_Alluminio'
T, L, C, R = 'MI_Petrolio','MI_Smalto','MI_Ceramica','MI_Argilla'
P, D, A, E = 'MI_Avorio','MI_Schermo','MI_Miele','MI_Opale'
F, H, J = 'MI_Parete','MI_Tela','MI_Risvolto'


def player(m):
    m.slab(K,-108,38,64.56,79,51,2,3.3,.73)
    m.slab(W,-108,38,68.47,82,55,6.21,4.12,1,5)
    m.slab(S,-108,38,71.8,80,54,.58,3.64,.18)
    m.turn(K,-117,37,[(72,22),(73,23),(74.2,23),(74.31,22.4)],64)
    m.turn(S,-117,37,[(74,22.6),(74.34,22.8),(75.3,22.5)],64)
    m.turn(D,-117,37,[(75.3,21),(75.73,21)],96)
    for i in range(9):
        r=9+i*1.18
        m.collar(K,(-117,-37,75.73),(0,0,1),r+.065,r,.09,72)
    m.turn(R,-117,37,[(75.71,6.2),(75.84,6.2)],48)
    m.turn(B,-117,37,[(75.81,.59),(76.7,.58),(76.91,.37)],20)
    m.turn(K,-81,23,[(72.08,5),(75.47,5.23),(77.16,4.83)],28)
    m.turn(B,-81,23,[(77,3),(79.61,3.4)],24)
    m.wire(S,[(-77,16,80),(-81,23,80),(-92,44,80),(-96,48,79),(-102,49,78)],.78,12)
    m.rail(K,(-77,16,80),(-79,19.5,80),2.71,24)
    m.slab(K,-102,49,77.94,6,2.61,2.52,.62,.44,3,-12)
    m.rail(B,(-103,49,77.24),(-103,49,75.76),.2,8)
    for x in (-77,-84):
        m.turn(T,x,58,[(72,2.5),(74,2.5),(74.31,2.02)],20)


def build(name):
    m=Joinery()
    for x in (-172,-59,59,172):
        for d in (19,58):
            m.turn(B,x,d,[(0,1.8),(3,2.2),(14,3.11)],16)
    m.slab(W,0,37,16,394,65,6,6,.86)
    m.slab(D,0,7,38,383,5,39)
    for x in (-193,-91,-35,35,91,193):
        m.slab(W,x,37,38,5.76,62,40,1.67,.51)
    for s in (-1,1):
        m.panel(T,s*142,66,38,95,4,37.66,2.63,.93)
        for j in range(31):
            m.panel(L,s*(97+j*3),68.61,38,1.44,2.13,33,.67,.29)
        m.panel(B,s*110,70.63,38,2.45,3.35,21,1.2,.61)
        # Affiancare le custodie, con spessori, altezze e bande della costa diversi.
        for j in range(21):
            x=s*(37.91+j*2.39+1.23)
            z=35.48+sin(j*3.71+s)
            d=45.4+sin(2.6*j)*1.44
            m.slab((P,W,O,T,F,K,L,A)[(j+s)%8],x,d,z,2.23,35,(z-19)*2,.66,.28)
            for h in (24,28,40):
                m.panel((W,P,B)[j%3],x,d+17.52,h,1.49,.18,1 if h!=40 else 13)
    m.slab(O,0,37,60.57,399,67,6,8,1.43,6)
    m.rim(B,0,37,57.84,399.25,67.26,8.1,.68,.83,9,True)
    m.panel(K,0,44,37,63.4,39,33,1.21,.38)
    m.panel(S,0,63.93,37,62.76,2,31.24,1.35,.61)
    m.panel(D,0,65,42.91,57,1.13,14,1.24,.49)
    for s in (-1,1):
        x=s*13.9
        m.panel(A,x,65.62,43,23,.44,10,1.21,.18)
        for j in range(17):
            a=.68*(j/8.-1)
            m.panel(D,x+14*sin(a),65.95,33.16+14*cos(a),.28,.3,1.68 if j%4==0 else .76,tilt=a*57)
        m.panel(R,x-1.8*s,66.1,42.2,.41,.38,8.43,tilt=-20*s)
        m.dial(K,x*1.67,65,28,5.37,1.53)
        m.dial(S,x*1.67,66.45,28,4.79,4)
        m.panel(D,x*1.67+s,70.54,30.23,.56,.27,3,tilt=23*s)
    for j in range(8):
        m.dial(B if j==7 else K,-14+j*4,65,28,1.53,2.53)
    player(m)
    # Radio da tavolo con scala a scorrimento e maniglia.
    m.panel(R,123,36,79.8,55,19,32.46,7,2.87,7)
    m.rim(B,123,45.1,79.8,53,30,6,.8,.83)
    m.panel(J,116,45.46,80,35,.91,25,4,.29)
    for i in range(16):
        m.panel(O,101+i*2,46,80,.86,.87,21,.41,.22)
    for z in (73,86):
        m.dial(B,141,45.31,z,4.39,1)
        m.dial(C,141,46.25,z,3.57,2.67)
    m.wire(O,[(105,36,95),(105,36,102),(107,36,104),(133,36,104),(135,36,102),(135,36,95)],1.26)
    return m.finish(name,40000)


if __name__ == "__main__":
    export_static(__file__, build)
