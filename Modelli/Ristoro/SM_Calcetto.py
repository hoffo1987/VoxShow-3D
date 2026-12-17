"""Calcio balilla da sala, sponde curve, ritorno della pallina e segnapunti a pallottoliere."""
import sys
from pathlib import Path
from math import cos, sin, pi, tau

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Ali"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from banco_ala import Joinery
from comune import export_static
from loose import mark

W, O, B, K, S = 'MI_Noce','MI_Legno','MI_Ottone','MI_Metallo','MI_Alluminio'
T, L, C, R = 'MI_Petrolio','MI_Smalto','MI_Ceramica','MI_Argilla'
P, D, A, E = 'MI_Avorio','MI_Schermo','MI_Miele','MI_Opale'
F, H, J = 'MI_Parete','MI_Tela','MI_Risvolto'


def player(m,x,d,team):
    m.slab(team,x,d,82.1,4.06,5.11,6.42,1.54,.6)
    m.slab(team,x,d,76.73,2.69,4.17,5.04,.97,.52)
    m.slab(team,x,d,73.76,3.96,4.54,2.14,.85,.39)
    m.turn(C,x,d,[(85.3,1.52),(86.18,2.05),(87.51,2.21),(88.9,1.65),(89.21,.98)],12)
    # Maglia verniciata sulle due facce, colletto, capelli e fissaggi delle aste.
    m.slab(P,x,d,79.18,4.11,5.17,1.14,.91,.26)
    m.turn(K if team==L else W,x,d,[(88.35,1.96),(89,1.68),(89.67,.66)],12)
    m.turn(team,x,d,[(85.29,1.71),(86.13,1.63)],12)
    for s in (-1,1):
        m.panel(P,x,d+s*2.52,83.99,2.77,.23,.69,.32)
        m.rail(S,(x+1.93*s,d,82.04),(x+2.43*s,d,82.04),.69,8)
        m.slab(K,x,d+s*.94,73.4,4.04,.58,1.21,.21)



def build(name):
    m=Joinery()
    for x in (-56,56):
        for d in (-26,26):
            m.slab(K,x,d,35,9,9,66,.96,.37)
            m.turn(S,x,d,[(0,4.7),(1,4.91),(1.54,3.52),(2.01,3.52)],16)
            m.slab(B,x,d,10,9.33,9.33,2,.96,.43)
            m.dial(S,x,d+(5 if d>0 else -6),50,1.37,1.47,8)
        m.rail(S,(x,-26,24),(x,26,24),1.24,12)
    m.slab(W,0,0,65,148,77,13,6,1,6)
    m.slab(T,0,0,71.67,123,69,.64,2)
    # Bande alternate sul panno, righe e delimitazioni delle aree di porta.
    for j in range(6):
        m.slab('MI_Foglia',-54+j*20,0,71.998,9.98,65,.029)
    for s in (-1,1):
        m.slab(C,0,s*32.19,72.06,118,.57,.07)
        m.slab(C,52*s,0,72.06,.64,24,.08)
        for t in (-1,1):
            m.slab(C,s*55,t*12,72.06,6,.58,.08)
        m.turn(C,s*40,0,[(72.024,.81),(72.12,.81)],12)
    m.slab(C,0,0,72.06,1.02,68,.08)
    m.collar(C,(0,0,72.11),(0,0,1),10.53,9.71,.13,48)
    ball = len(m.vertices)
    m.turn(C,3,7,[(72,.23),(72.3,1.02),(73.41,1.56),(74.63,1.21),(75,.43)],20)
    m.turn(K,3,7,[(74.91,.58),(75.06,.53)],5)
    for k in range(5):
        a=k*tau/5
        m.rail(K,(3+1.21*cos(a),7+1.21*sin(a),73.91),
                 (3+1.49*cos(a),7+1.49*sin(a),74.01),.44,5)
    mark(m, ball, 'la pallina', 'Plastic', .021, 'ellipsoid', pull=(0, 0, 27))
    for s in (-1,1):
        m.slab(O,0,36*s,79,146,5,18,2.43,.93,6)
        m.slab(K,0,36*s,88,146,5.12,1.21,2.39,.51,6)
        m.panel(R,0,38.52*s,72,140,1,21,3.2,.38)
        m.panel(B,0,39*s,66,136,.71,.88,.39)
        m.panel(D,0,39.46*s,70,21,.63,6,2.51)
        m.slab(S,0,42*s,67,22,6,1.29,1.16,.41)
        # Le bocche delle porte sono arretrate fra le spalle laterali.
        m.slab(K,s*70,0,79,4,68,16,1.72,.81)
        for j in (-1,1):
            m.slab(W,64*s,22.43*j,78.44,9,21.13,14.53,.81,.21)
        m.slab(K,65*s,0,72.41,8.48,24,.87)
        for j in range(7):
            m.rail(S,(s*67.7,j*3-9,73),(s*67.7,j*3-9,85.5),.18,6)
        for j in range(4):
            m.rail(S,(s*67.36,-11,75+j*3),(s*67.36,11,75+j*3),.18,6)
        for u in (-1,1):
            m.slab(C,60*s,11.31*u,78.92,1.44,1.44,13.43,.57,.32)
        m.slab(C,60*s,0,85.5,1.52,24,1.47,.56,.31)
        m.slab(O,s*66,0,87,14,68,3,1.21,.41)

        m.slab(C,s*45,0,72,1,36,.12)
        for t in (-1,1):
            m.slab(C,s*53,t*18,72,16,1,.12)
            m.turn(B,s*67,t*16,[(88.5,1.68),(93,1.34)],12)
        m.rail(S,(s*67,-16,92),(s*67,16,92),.57)
        for j in range(10):
            d=(j-5)*2.59+(0 if j<7 else 5.38)
            m.dial((L if s<0 else 'MI_InOnda') if j%5!=4 else C,67*s,d,92,2.2,2.36,12)
    for i,(x,n,s) in enumerate(((-53,1,1),(-39,2,1),(-25,3,-1),(-9,5,1),
                                 (9,5,-1),(25,3,1),(39,2,-1),(53,1,-1))):
        m.rail(S,(x,-42*s,82),(x,51*s,82),.82)
        m.rail(K,(x,49*s,82),(x,62*s,82),1.97,16)
        for k in range(6):
            m.rail(B if k==0 else D,(x,s*(50+2*k),82),(x,s*(50.58+2*k),82),2.08)
        for q in (-1,1):
            m.dial(K,x,37*q-3,82,2.66,6)
            m.dial(S,x,q*40-.44,82,2.27,.88)
            m.dial(K,x,q*40-.64,82,1.51,1.28)
            for k in range(4):
                m.dial(D,x,q*(32.43-k*.92)-.33,82,1.8,.66)
        m.rail(B,(x,47*s,82),(x,49.71*s,82),1.43)
        for j in range(n):
            player(m,x,(j-(n-1)/2)*58/(n+.38)+1.4*cos(i),'MI_InOnda' if s>0 else L)
    # Angolari, bulloni e rinforzi fra le gambe e il cassone.
    for s in (-1,1):
        for t in (-1,1):
            m.rail(K,(s*56,t*26,35),(s*33,t*26,59),1.42)
            m.slab(S,68*s,34*t,87.92,10,9,1.32,2.14,.54,4)
            m.turn(K,s*68,t*34,[(88.56,1.06),(88.84,1.06)],8)
            m.dial(B,s*57,t*39-.54,72,2.02,1.08,16)
            m.dial(K,s*57,t*39-.75,72,1.16,1.51,8)
        # Bussola del lancio, sportello di recupero e fermo con tamponi.
        m.rim(B,0,s*39.68,70,21.13,6.21,2.73,.67,.67,6)
        for t in (-1,1):
            m.dial(S,14*t,39*s-.37,70,1.31,1.31,12)
            m.panel(K,t*14,s*39.81,70,1.49,.18,.36,tilt=23*t)
        for x in (-62.54,62.54):
            m.slab(B,x,s*29,88.62,5.91,2.76,.66,.91,.17)
    return m.finish(name,63000)


if __name__ == "__main__":
    export_static(__file__, build)
