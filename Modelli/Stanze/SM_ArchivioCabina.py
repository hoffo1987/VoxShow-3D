"""Scaffalatura per copie positive da 35 mm. Scatole stampate su tre piani e schedario a otto cassetti."""
from pathlib import Path
from math import cos, sin, tau, pi
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static

black, iron, silver, brass = "MI_Tela","MI_Metallo","MI_Alluminio","MI_Ottone"
teal, grey, oak, walnut, light = "MI_Petrolio","MI_Parete","MI_Legno","MI_Noce","MI_Opale"
paper, led, red, glass = "MI_Avorio","MI_Schermo","MI_InOnda","MI_Smalto"
front = (90,0,0)


def build(name):
    m=Model()

    def panel(mat,x,y,z,w,h,d,r=0,b=0):
        m.box(mat,(x,y,z),(w,h,d),r,b,3,front)

    def knob(mat,x,y,z,r,d,n=16):
        m.rod(mat,(x,y,z),(x,y-d,z),r,n)


    m.box(iron,(0,1.2,5),(279,49,10),2,.5)
    panel(walnut,0,25.9,123,290,232,3,1,.4)
    for x in (-144,-72,0,72,144):
        m.box(oak,(x,0,123),(3.8,53,230),1.2,.53)
        panel(brass,x,-26.3,124,.59,223,.68)
    for z in (10,71,124,177,230):
        m.box(walnut,(0,0,z),(291.8,54,3.8),1.52,.62)
        panel(oak,0,-26.91,z,291.7,3.17,.73,.32,.16)
        if z>72:
            panel(light,0,-23,z-2.24,285,1.1,1.92,.4,.21)
    # Paraluce delle etichette superiori.
    panel(teal,0,-25,237.4,291.8,11.8,6,1.4,.51)
    for j in range(4):
        x=72*j-108
        panel(iron,x,-28,237.4,53,8.86,1,.89,.31)
        panel(brass,x,-28.61,237.4,51,7.23,.54,.67,.22)
        panel(black,x,-28.91,237.4,50,6.35,.27,.54,.1)
        for k in range(2):
            z=26.23+k*28.62
            panel(teal,x,-24,z,67.63,27.87,5,1.61,.6)
            panel(iron,x,-26.7,z+3.1,26,6.6,1.61,.7,.25)
            panel(paper,x,-27.5,z+3.1,23,4.54,.4,.27,.1)
            for s in (-1,1):
                knob(silver,x+9*s,-26,z-5,1.18,4.8)
            m.rod(brass,(x-10,-30.45,z-5),(x+10,-30.45,z-5),.88,16)
    # Lamiera stampata, coperchio ribattuto, fascia e portacartellino.
    for i,number in enumerate((5,3,6,4,0,5,4,3,4,6,0,5)):
        x=72*(i%4)-108
        z=72.9+53*(i//4)
        if not number:
            for j in range(7):
                xx=x-26.2+j*8.46
                h=(37,44,43,41,43,39,42)[j]
                yy=-18-(j*5%7)
                mat=(iron,grey,walnut,teal)[(j+i)%4]
                panel(mat,xx,yy+18,z+h/2,7.96,h,36,.87,.34)
                panel(paper,xx,yy-.2,z+h-9,6.18,11,.5,.38,.16)
                knob(brass,xx,yy,z+7,1.44,.68)
                knob(black,xx,yy-.65,z+7,1.06,.21)
            continue
        for k in range(number):
            cx=x+2.6*sin(i+5*k)
            cy=-.9+.5*cos(i*4+k)
            h=z+7.82*k
            mat=(grey,silver,teal,iron)[(i+k//3)%4]
            for mat2,lo,hi,r in ((mat,0,6.07,24.26),(iron,6.04,6.48,24.42),
                                 (mat,6.47,7.82,24.64),(brass if k==1 else silver,.34,.92,24.4)):
                m.rod(mat2,(cx,cy,h+lo),(cx,cy,h+hi),r,36)
            panel(paper,cx,cy-24.17,h+3.45,12.85,4.33,.57,.45,.18)
            panel((red,teal,iron)[(k+i)%3],cx-4.9,cy-24.5,h+3.45,2.77,3.65,.24)
            for b in range(2):
                panel(iron,cx+1,cy-24.48,h+4.29-b*1.4,7-b*2,.45,.17)
    m.collision((0,-1,121),(291,55,242))
    return m.finish(name, 63700)

if __name__ == "__main__":
    export_static(__file__,build)
