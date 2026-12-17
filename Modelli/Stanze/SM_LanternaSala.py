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
            # Battuta stagna. Le guidine sovrappongono soltanto i terminali
            # delle lamelle, che restano libere nella luce del vano.
            path = [(41,37,8,-26.4),(41,37,8,-33.5),(40.71,36.71,7.71,-34.34),
                    (39.58,35.58,6.58,-35.28),(37.63,33.63,4.63,-35.28),
                    (36.67,32.67,3.67,-34.82),(35.5,31.5,2.5,-33.91),(35.5,31.5,2.5,-26.4)]
            rings = []
            for w,h,r,y in path:
                row = []
                for i,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
                    for k in range(6):
                        a = (i+k/5)*pi*.5
                        row.append((x+sx*(w-r)+r*cos(a),y,4+sz*(h-r)+r*sin(a)))
                rings.append(row)
            first = len(m.faces)
            m.loft(gun,rings,closed=True)
            for k in range(24):
                m.surface[first+72+k] = gold,True
                m.surface[first+120+k] = ink,True
            for k in range(11):
                m.box(gun,(x,-33,34-6*k),(73,8,1.55),2,.46,3,(24,0,0))
            for s in (-1,1):
                u = x+27*s
                m.rod(wood,(u,-37,-28.3),(u,-37,36.3),.68,8)
                for side in (-1,1):
                    z = 4+33*side
                    panel(gun,u,-36,z,4.24,3.29,4.18,1.17)
                    m.rod(gold,(u,-37.76,z),(u,-38.62,z),1.12,12)
                    m.rod(ink,(u,-38.55,z),(u,-38.75,z),.51,6)
            continue
        for i,(r,mat,y) in enumerate([(39,gun,-29),(36,gold,-32),(34,gun,-35),(30,wood,-38),
                                         (29,gun,-40),(26,gold,-43),(23,ink,-46),(21,enamel,-47),
                                         (17,gun,-48),(12,light,-49)]):
            m.rod(mat,(x,y+5,1),(x,y,1),r,48)
        # Godronatura della ghiera, doppia lente e paraluce aderente.
        m.collar(gold,(x,-49,1),(0,-1,0),16,13,2.2,64)
        m.collar(gun,(x,-50,1),(0,-1,0),20,17,5,64)
        # Lente asferica schermata dall'anello filettato. La parte luminosa
        # ha un bordo in vetro fumé e un riflesso disposto sulla curvatura.
        m.tube(enamel,[(0,-47.86,1,13.43),(0,-49.67,1,13.24),
                       (0,-50.3,1,12.46),(0,-50.55,1,11.21)],64)
        m.tube(light,[(0,-49.7,1,11.92),(0,-50.59,1,11.72),(0,-51.33,1,9.65),
                      (0,-51.88,1,6.71),(0,-52.15,1,3.15),(0,-52.21,1,.95)],64)
        for i in range(3):
            m.collar(gun,(0,-50.13+i*.41,1),(0,-1,0),
                     16.61-i*.49,16.09-i*.49,.32,48)
        # Seconda corona con fresature più larghe e flangia con registro.
        for i in range(28):
            a = (i+.5)*tau/28
            x1,z1 = 24.16*cos(a),1+24.16*sin(a)
            m.box(gun,(x1,-43.1,z1),(1.72,3.35,1.62),.65,.22,1,(90,-a*360/tau,0))
        for k in range(60):
            a=tau*k/60
            u,v=20.1*cos(a),1+20.1*sin(a)
            m.rod(gold,(u,-52.7,v),(u,-47,v),.52,6)
        for k in range(12):
            a=tau*k/12
            dx,dz=32*sin(a),32*cos(a)
            m.rod(gold,(x+dx,-34,1+dz),(x+dx,-36,1+dz),1.3,10)
        m.tube("MI_Avorio",[(-7,-50.13,8,2.52),(-7,-51.54,8,2.2),(-7,-51.96,8,1.32)],24)
        m.rod("MI_Avorio",(x-3,-50.4,12),(x-3,-51.29,12),.88,12)
        for s in [-1,1]:
            panel(gun,x,-21,s*52,115,3,4,1)
    panel(gun,0,-9,-137,366,68,6,7)
    for i in range(12):
        m.box(gold if i%4==0 else gun,(0,-14,-110-5*i),(349,9,2),3,.6,3,(24,0,0))
    for k in range(-3,4):
        panel(ink,k*51,-18,-137,2.5,61,5,1)
    m.collision((0,0,0),(430,25,136))
    return m.finish(name,32000)


if __name__ == "__main__":
    export_static(__file__,build)
