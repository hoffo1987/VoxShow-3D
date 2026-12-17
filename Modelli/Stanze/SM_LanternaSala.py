"""Cabina, ottiche dei proiettori e griglie di estrazione. Origine al centro del corpo ottico."""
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

    for mat,w,h,y in [(wood,446,144,0),(gold,435,135,-6),(gun,429,129,-11),(wood,418,119,-15)]:
        panel(mat,0,y,0,w,h,8,12)
    for i in range(-7,8):
        for s in (-1,1):
            m.rod(gun,(28*i,-18,63*s),(28*i,-13,63*s),1.34,8)
            m.rod(gold,(28*i,-19,63*s),(28*i,-17.5,63*s),.64,6)
    for j in [-1,0,1]:
        x=j*136
        panel(gold,x,-21,2,123,94,5,14)
        panel(ink,x,-24,2,118,89,6,12)
        for i in range(4):
            for side in (-1,1):
                panel(gun,x+side*(42+4*i),-28,2,1.6,59,3,.6)
        if j:
            # Finestrini laterali, oscurati da veneziane inclinate.
            for k in range(11):
                m.box(gun,(x,-33,34-6*k),(73,8,1.55),2,.46,3,(24,0,0))
            for s in (-1,1):
                m.rod(wood,(x+27*s,-37,-30),(x+27*s,-37,37),.68,6)
            continue
        for i,(r,mat,y) in enumerate([(39,gun,-29),(36,gold,-32),(34,gun,-35),(30,wood,-38),
                                         (29,gun,-40),(26,gold,-43),(23,ink,-46),(21,enamel,-47),
                                         (17,gun,-48),(12,light,-49)]):
            m.rod(mat,(x,y+5,1),(x,y,1),r,48)
        # Godronatura della ghiera, doppia lente e paraluce aderente.
        m.collar(gold,(x,-49,1),(0,-1,0),16,13,2.2,64)
        m.collar(gun,(x,-50,1),(0,-1,0),20,17,5,64)
        for k in range(60):
            a=tau*k/60
            u,v=20.1*cos(a),1+20.1*sin(a)
            m.rod(gold,(u,-52.7,v),(u,-47,v),.52,6)
        for k in range(12):
            a=tau*k/12
            dx,dz=32*sin(a),32*cos(a)
            m.rod(gold,(x+dx,-34,1+dz),(x+dx,-36,1+dz),1.3,10)
        m.rod("MI_Avorio",(x-7,-48,8),(x-7,-50,8),3.3,24)
        m.rod("MI_Avorio",(x-3,-48,12),(x-3,-50,12),1.2,12)
        for s in [-1,1]:
            panel(gun,x,-21,s*52,115,3,4,1)
    panel(gun,0,-9,-137,366,68,6,7)
    for i in range(12):
        m.box(gold if i%4==0 else gun,(0,-14,-110-5*i),(349,9,2),3,.6,3,(24,0,0))
    for k in range(-3,4):
        panel(ink,k*51,-18,-137,2.5,61,5,1)
    m.collision((0,0,0),(430,25,136))
    return m.finish(name,39800)


if __name__ == "__main__":
    export_static(__file__,build)
