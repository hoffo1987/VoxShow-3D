"""Monitor di sala con otto canali, baffle in noce e sospensioni concentriche."""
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


def speaker(m,x,z,r):
    m.dial(K,x,45.1,z,r,2.1,48)
    m.collar(B,(x,-47.21,z),(0,1,0),r-.35,r-1.09,.59,48)
    # Sospensione toroidale, cono in carta e parapolvere bombato.
    m.loft(D,[[(x+factor*r*cos(a*tau/56),-d,z+factor*r*sin(a*tau/56))
               for a in range(56)] for d,factor in
              ((47,.862),(48,.839),(48.72,.795),(48,.743),(47.57,.711),
               (47.28,.372),(48,.33),(49,.26),(49.92,.17),(50.2,.083))])
    for i in range(6):
        a=i*pi/3+pi/6
        m.dial(S,x+.92*r*cos(a),47.29,z+.92*r*sin(a),.44,.32,10)


def build(name):
    m=Joinery()
    m.panel(W,0,6.31,152,459,5.83,290,36,1.31,14)
    m.rim(B,0,9,152,449,281,34,1.26,.77,14)
    m.panel(F,0,9.37,152,445,3.8,277,32,1.41,12)
    m.panel(K,0,13,170,306,6.86,179,17,2.14,12)
    m.rim(O,0,14,170,304,178,16,5.91,7,15)
    m.rim(B,0,20.54,170,298,172,13,1.07,.73,12)
    m.panel(D,0,17.1,170,293,3.41,166,10,.87,9)
    m.panel(T,0,18.86,170,285,1.18,158,8,.35,9)
    # L'intestazione e i numeri vengono composti dal gioco.
    m.panel(L,0,19.5,209,261,.4,.6,.23)
    for i,h in enumerate((4,8,14,21,16,8,15,11,5)):
        m.panel('MI_LED',-127+i*3.26,19.68,225,1.89,.8,h,.82,.16)
    for i in range(8):
        x,z=-96+(i%4)*64,179-(i//4)*53
        m.panel(D,x,19.62,z,58,.81,46,5,.31,5)
        m.rim(L,x,20,z,57,45,4,.83,.44,5)
        m.dial(K,x+17.5,19.98,z,4.4,.51,24)
        m.dial('MI_InOnda' if i==0 else H,x+17.5,20.41,z,3.02,.52,24)
        m.panel(T,x+5,20.07,z,.64,.41,31,.31)
    for s in (-1,1):
        x=185*s
        m.panel(W,x,27,167,55,32,154,6,2.77,6)
        m.panel(K,x,42,167,51,4.72,150,4.1,2.11,6)
        m.panel(J,x,44.31,167,49,1.64,148,3.87,.63,6)
        m.rim(B,x,45.14,167,49,148,3.44,.53,.44)
        for z,r in ((130,21.5),(176,16),(213,8.9)):
            speaker(m,x,z,r)
        m.panel(B,x,45.69,100,14,1.1,3.29,1.19,.47)
        for i in range(5):
            m.panel(K,x-3.8+i*1.9,46.24,100,.88,.36,1+2*sin(pi*i/4),.32)
        m.panel(K,x,45.56,232,26,1.22,5.3,2.57,.42)
        m.panel(D,x,46,232,22,1.38,3.78,1.77,.39)
        for t in (108,226):
            for a in (-1,1):
                m.screw(x+a*20,45.35,t)
    return m.finish(name,41500)


if __name__ == "__main__":
    export_static(__file__, build)
