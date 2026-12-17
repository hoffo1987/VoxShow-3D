"""Calcio balilla da sala, sponde curve, ritorno della pallina e segnapunti a pallottoliere."""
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


def player(m,x,d,team):
    m.slab(team,x,d,82.1,4.06,5.11,6.42,1.54,.6)
    m.slab(team,x,d,76.73,2.69,4.17,5.04,.97,.52)
    m.slab(team,x,d,73.76,3.96,4.54,2.14,.85,.39)
    m.turn(C,x,d,[(85.3,1.52),(86.18,2.05),(87.51,2.21),(88.9,1.65),(89.21,.98)],12)
    m.panel(P,x,d+2.55,83.37,3,.12,.87,.31)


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
    m.slab(C,0,0,72,1.02,68,.08)
    m.collar(C,(0,0,72),(0,0,1),10.53,9.71,.13,48)
    m.turn(P,-4,7,[(72,.23),(72.3,1.02),(73.41,1.56),(74.63,1.21),(75,.43)],14)
    for s in (-1,1):
        m.slab(O,0,36*s,79,146,5,18,2.43,.93,6)
        m.slab(K,0,36*s,88,146,5.12,1.21,2.39,.51,6)
        m.panel(R,0,38.52*s,72,140,1,21,3.2,.38)
        m.panel(B,0,39*s,66,136,.71,.88,.39)
        m.panel(D,0,39.46*s,70,21,.63,6,2.51)
        m.slab(S,0,42*s,67,22,6,1.29,1.16,.41)
        m.slab(K,s*66,0,79,11,68,16,2.31,.81)
        m.slab(O,s*66,0,87,14,68,3,1.21,.41)
        m.slab(W,s*62,22,78,4,22,14)
        m.slab(W,s*62,-22,78,4,22,14)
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
        for j in range(n):
            player(m,x,(j-(n-1)/2)*58/(n+.38)+1.4*cos(i),'MI_InOnda' if s>0 else L)
    return m.finish(name,43000)


if __name__ == "__main__":
    export_static(__file__, build)
