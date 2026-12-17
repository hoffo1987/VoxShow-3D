"""Ebanisteria dell'ingresso, dagli imbotti ai due diffusori a soffitto.

Origine al centro del seminato. Le quote in pianta usano gli assi del gioco.
"""
from pathlib import Path
import math
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static

BRASS, WALNUT, OAK = "MI_Ottone", "MI_Noce", "MI_Legno"
DARK, GLOW, FELT = "MI_Metallo", "MI_Opale", "MI_Tela"


def build(name):
    m = Model()
    def box(mat, x,y,z, w,d,h, r=0, roll=0, steps=2):
        m.box(mat,(x+784,-y,z),(w,d,h),r,roll,steps)

    def fins(x,y,z,length,height,count,axis,side,phase):
        # Ciascun gruppo ha una propria cadenza. La sezione delle doghe
        # varia lungo la parete. I filetti seguono le creste del profilo.
        def part(mat,u,v,w,t,r):
            if axis=="X":
                box(mat,x+u,y+v*side,z,w,t,height,r)
            else:
                box(mat,x+v*side,y+u,z,t,w,height,r)
        part(DARK,0,0,length,1.8,0)
        step = length/count
        for i in range(count):
            u = (i+.5)*step-length*.5
            v = .5+.5*math.cos(phase+i*.68)
            t = 2.45+2.7*v
            w = step*(.68+.13*v)
            part(OAK if (i+phase)%5<1.6 else WALNUT,u,t*.5,w,t,.76)
            if v>.94:
                part(BRASS,u,t,.69,.49,.21)

    for s in (-1,1):
        # Fianchi, vestibolo, boiserie alle estremità del portone.
        fins(-1081,309*s,158,105,287,16,"X",-s,1.8+s)
        fins(-477,309*s,158,94,287,13,"X",-s,4.1+s)
        fins(-1271,210*s,162,210,293,21,"X",-s,2.4+s)
        fins(-1139,240*s,151,131,298,17,"Y",1,1.45+s)
        # Due applique a lama con schermo di vetro fra divano e quadro.
        x = -683+s*130
        fins(x,-309,177,44,154,7,"X",1,3.8+s)
        box(BRASS,x,-303,177,5.4,5.5,118,2.6,.6,5)
        box(GLOW,x,-300,177,2.24,2.25,110,1.1,.38,5)
        # Una coppia di pannelli per lato, sospesi ad altezze diverse.
        for n in range(2):
            x = -947+n*324
            z = 310+1.5*s*(1-2*n)
            y = s*209
            box(WALNUT,x,y,z+1,310,132,9,36,1.1,8)
            box(BRASS,x,y,z-3.5,307,129,1.1,35,.23,8)
            box(FELT,x,y,z-5,305,127,2.7,34,.36,8)
            # Profilo ondulato, come le tacche del misuratore sul banco.
            for j in range(23):
                t = (23*n+j)/45
                wave = .5+.5*math.sin(4*math.pi*t+s*.85)
                span = 43+41*wave
                u = x+(j-11)*12
                v = y+s*(5-8*wave)
                box(OAK if j%5 else BRASS,u,v,z-7.5,4.5,span,2.95,2.15,.42,3)
            box(GLOW,x,y+s*54,z-6.56,219,1.32,.68,.65)
        # Montanti intorno al marchio e controcampi del bivio.
        fins(-1,s*257,157,44,285,8,"Y",-1,3.1+s)
        for k in (-1,1):
            fins(-407,s*455+k*149,157,50,287,9,"Y",1,4.8+s+k)

    # La piccola lampada circolare segna l'asse del marchio.
    def disc(mat,z,r,h):
        m.rod(mat,(574,0,z),(574,0,z-h),r,64)
    disc(DARK,320,58,4)
    disc(WALNUT,316,54,4)
    disc(GLOW,312,51,2.5)
    disc(BRASS,309.5,45,2)
    disc(FELT,307.5,42,1.5)
    disc(GLOW,306,30,1)
    disc(WALNUT,305,16,2)
    disc(BRASS,303,9,1.5)
    return m.finish(name,36000)


if __name__=="__main__":
    export_static(__file__,build)
