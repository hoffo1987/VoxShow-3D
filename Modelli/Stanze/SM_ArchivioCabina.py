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
                knob(iron,x+9*s,-26.44,z-5,2.1,.42,12)
                knob(brass,x+9*s,-26.77,z-5,1.68,.54,12)
                # Clip di ritegno laterale per la scheda estraibile.
                panel(brass,x+11.5*s,-27.72,z+3.1,.54,4.83,.24)
            u=x+27.1
            knob(iron,u,-26.42,z+5.23,1.84,.36)
            knob(silver,u,-26.71,z+5.23,1.46,.48)
            panel(black,u,-27.23,z+5.23,.42,1.76,.11)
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
                # Rinforzo in tela sul dorso e scheda con codice di sezione.
                panel(iron,xx,yy-.13,z+2.36,7.14,2.46,.35)
                panel((teal,iron,red)[(j+i)%3],xx,yy-.49,z+h-5.06,5.7,1.44,.16)
                for b in range(3):
                    w=4.83-1.08*((b+j)%3)
                    panel(iron,xx-2.42+w/2,yy-.49,z+h-8.32-1.57*b,w,.39,.14)
                knob(brass,xx,yy,z+7,1.44,.68)
                knob(black,xx,yy-.65,z+7,1.06,.21)
            continue
        for k in range(number):
            cx=x+2.6*sin(i+5*k)
            cy=-.9+.5*cos(i*4+k)
            h=z+7.82*k
            mat=(grey,silver,teal,iron)[(i+k//3)%4]
            # Un solo profilo tornito. Il piede dell'una si appoggia all'anello
            # superiore della successiva. Sul coperchio libero si vede il risvolto.
            band=brass if k==1 else silver
            section=[(23.62,0,mat),(24.13,.18,band),(24.39,.51,band),(24.39,.91,mat),
                     (24.19,1.13,mat),(24.19,5.86,iron),(23.98,6.09,iron),
                     (24.52,6.38,mat),(24.66,6.62,mat),(24.66,7.39,mat),
                     (24.39,7.73,mat),(23.81,7.82,mat)]
            if k==number-1:
                section.extend([(22.38,7.82,mat),(21.93,7.48,mat),(20.28,7.48,mat),
                                (19.9,7.72,mat),(19.36,7.72,mat),(18.94,7.51,mat)])
            base=len(m.faces)
            m.loft(mat,[[(cx+r*cos(tau*j/36),cy+r*sin(tau*j/36),h+d)
                         for j in range(36)] for r,d,_ in section])
            for row,(_,_,metal) in enumerate(section[:-1]):
                for j in range(36):
                    m.surface[base+36*row+j]=metal,True

            # Etichetta e segni tipografici con la stessa curvatura della latta.
            def label(slot,offset,dz,w,height,depth,n=5):
                m.loft(slot,[[(cx+r*sin(a),cy-r*cos(a),h+dz+v*height/2)
                              for r,v in ((depth-.22,1),(depth,1),(depth,-1),(depth-.22,-1))]
                             for j in range(n+1) for a in [(offset+w*(j/n-.5))/24.25]])
            label(paper,0,3.54,12.85,4.31,24.27,7)
            label((red,teal,iron)[(k+i)%3],-4.9,3.54,2.47,3.65,24.39,2)
            for b in range(2):
                label(iron,.9-b,4.36-b*1.35,7.72-b*2,.41,24.39,3)
    m.collision((0,-1,121),(291,55,242))
    return m.finish(name, 72700)

if __name__ == "__main__":
    export_static(__file__,build)
