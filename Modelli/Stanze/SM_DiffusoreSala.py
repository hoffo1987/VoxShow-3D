"""Cassa surround in noce, staffa, condotto accordato e griglia a lamelle."""
from math import cos, sin, tau, pi
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static

gold, wood, gun, light = "MI_Ottone", "MI_Noce", "MI_Metallo", "MI_Opale"
baize, ink, enamel = "MI_Parete", "MI_Tela", "MI_Smalto"


def build(name):
    m = Model()

    def panel(mat,x,y,z,w,h,d,r=0):
        m.box(mat,(x,y,z),(w,h,d),r,min(d*.26,r*.42),3,(90,0,0))

    panel(gun,0,15,0,42,45,8,4)
    panel(wood,0,0,0,68,95,34,8)
    panel(gold,0,-16,0,63,90,6,7)
    panel(ink,0,-18,0,60,87,6,6)
    for h,r in [(-8,21),(25,9)]:
        for i,slot in enumerate((gun,baize,ink,gun)):
            rr=r*(1-.23*i)
            m.rod(slot,(0,-20-i,h),(0,-22-i,h),rr,32)
    # Una membrana sulla sospensione in gomma, dietro la griglia incrociata.
        m.collar(gold,(0,-22.3,h),(0,-1,0),r+.7,r-.35,1.15,40)
        m.collar(gun,(0,-23,h),(0,-1,0),.9*r,.74*r,2.4,40)
        m.rod(gun,(0,-23,h),(0,-25,h),.31*r,32)
    for i in range(-19,20):
        x=i*1.35
        panel(gun,x,-26,5,.55,70-max(0,abs(i)-16)*2,1.2,.22)
    for i in range(-22,23):
        panel(gun,0,-26.7,5+i*1.48,52-max(0,abs(i)-18),.36,.41,.13)
    for s in (-1,1):
        panel(gold,s*27.5,-24,5,.84,64,3,.32)
        m.rod(gun,(s*31,-1,4),(s*36,-1,4),7,24)
        m.rod(gold,(s*35,-1,4),(s*37,-1,4),4.3,12)
        m.rod(ink,(s*36,-1,4),(s*37.2,-1,4),2.3,6)
    for x in (-17,17):
        panel(gun,x,-23,-35,1.45,6,9,.6)
    panel(gold,0,-26,-35,31,5,3,2)
    panel(ink,0,-28,-35,29,3.7,1.4,1.6)
    for s in (-1,1):
        for z in (-38,38):
            m.rod(gold,(25*s,-20,z),(25*s,-23,z),1,8)
    m.collision((0,-3,0),(65,39,91))
    return m.finish(name,29000)


if __name__ == "__main__":
    export_static(__file__,build)
