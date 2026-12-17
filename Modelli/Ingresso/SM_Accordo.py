"""Pannello di legno e feltro sopra l'accoglienza. Un'onda incisa fra due rocchetti."""
import sys
from math import cos, sin, pi, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m=Model()
    def panel(mat,x,z,y,w,h,t,r):
        m.box(mat,(x,-y,z),(w,h,t),r,min(t*.25,r*.35),5,(90,0,0))
    panel("MI_Noce",0,0,1.9,220,110,4,13)
    panel("MI_Ottone",0,0,4.2,216,106,.96,11)
    panel("MI_Petrolio",0,0,5,213.8,103.8,1.65,10)
    for i in range(-19,20):
        x=i*3.86
        t=i/19
        h=6+(.55+.45*cos(i*1.52))*(54-25*abs(t)+17*cos(i*.42))
        for s in (-1,1):
            panel("MI_Ocra" if (i+21)%6<2 else "MI_Legno",x,s*(h/4+1.25),6.79,2.52,h/2,2.3,1.23)
    for s in (-1,1):
        x=s*90.
        m.collar("MI_Ottone",(x,-6.61,0),(0,1,0),10.4,8.8,1.5,56)
        m.rod("MI_Metallo",(x,-5.7,0),(x,-7.65,0),5.6,40)
        m.rod("MI_Ottone",(x,-7.5,0),(x,-8.5,0),2.6,24)
        for i in range(10):
            a=i*tau/10
            m.rod("MI_Ceramica",(x+15*cos(a),-5.7,15*sin(a)),(x+15*cos(a),-6.3,15*sin(a)),.52,10)
    return m.finish(name,32000)


if __name__ == "__main__":
    export_static(__file__, build)
