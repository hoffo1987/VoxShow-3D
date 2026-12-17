"""Distributore a bottiglie a rendere, con quattro ripiani e sportello di ritiro."""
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


def bottle(m,x,z,i):
    mat=(R,'MI_Foglia',A,L)[i%4]
    m.turn(mat,x,54,[(z,3.8),(z+.61,4.14),(z+13,4.14),(z+15,3.63),(z+16,2.38),
                     (z+18,1.72),(z+22,1.68)],14)
    m.turn(P,x,54,[(z+3,4.2),(z+12,4.2)],14)
    m.turn(mat,x,54,[(z+10.62,4.27),(z+11.36,4.27)],14)
    m.dial(mat,x,58.06,z+7,2.41,.36,16)
    m.rail(P,(x-1.42,58.53,z+6.46),(x+1.42,58.53,z+7.61),.38,6)
    m.turn(B if i%2 else 'MI_InOnda',x,54,[(z+21.77,1.89),(z+22.74,2.01),(z+23,1.8)],12)


def build(name):
    m=Joinery()
    m.slab(K,0,38,5.5,138,66,11,6,1.43)
    m.panel(R,0,21,107,150,41,202,15,4,11)
    for x,w in ((-67,12),(52,38)):
        m.panel(R,x,55,107,w,35,162,5,2.36,5)
    m.panel(R,0,61,186,149,24,44,12,3,7)
    m.panel(R,0,61,32,149,24,49,12,3,7)
    m.panel(K,-14,41,110,97,3,115,5,.67)
    m.rim(S,0,72,108,143,194,12,2.11,2,11)
    m.panel(T,0,73.31,184,134,3,34,10,1.3,8)
    m.rim(B,0,74.74,184,132,32,9.5,.87,.8)
    m.rim(C,-14,73,109,99,114,5.5,3.1,2.73)
    m.panel(D,-14,44,109,98,8,113,6)
    for s in (-1,1):
        m.panel(K,-14+s*47,60,109,3.4,29,111,1)
        m.panel('MI_LED',-14+s*45.4,63,109,1.6,4,106,.69,.32)
    for j in range(4):
        z=55+j*27
        m.slab(K,-14,60,z,91,23,2,.63,.24)
        m.panel(S,-14,70,z,91,3,2.85,.94)
        m.panel(E,-14,68,z+25.62,88,5,1.51,.64)
        for i in range(7):
            if (j,i) not in ((0,1),(3,3),(1,5)):
                bottle(m,-50+12*i,z+1,j+(i==6))
            m.panel(C,-50+12*i,71.64,z,8.35,.49,2,.67)
        m.rail(S,(-60,67,z+6),(32,67,z+6),.61)
        m.rail(S,(-60,67,z+14),(32,67,z+14),.41)
    m.panel(T,51,73,109,26,4,112,4,1.16)
    m.panel(K,51,75,148,19,3,22,4,.67)
    m.panel(S,51,76.68,151,15,1,9,2,.38)
    m.panel(D,51,77.24,151,10,.5,1.76,.74)
    m.dial(B,51,76.36,142,3.54,2.51)
    for j in range(4):
        z=68+j*18
        m.dial(K,51,75,z,7,2)
        m.dial(S,51,77,z,6,1)
        m.dial((R,'MI_Foglia',A,L)[j],51,78,z,5,1.51)
    m.panel(K,-14,73.17,33,81,3.18,26,6,1.49)
    m.rim(S,-14,74.34,33,79,24,5.21,1.21,1)
    m.panel(D,-14,74.8,33,75,1,19,3.58)
    m.panel(S,-14,75.61,39,65,2.1,6,2.72,.88)
    m.slab(C,-14,77,22,69,11,2.11,2,.52)
    for x in (-61,44):
        for j in range(6):
            m.panel(K,x,73.14,25+j*3,11 if x<0 else 31,1.12,1.2,.53)
    return m.finish(name,48000)


if __name__ == "__main__":
    export_static(__file__, build)
