"""Postazione di controllo della proiezione. Ritorno video separato dal telaio."""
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


    # Piano di multistrato con fianchi rastremati, vano dei finali e feritoie.
    m.box(iron,(0,3,5),(132,56,10),4,1.8)
    m.box(walnut,(0,2,47),(137,61,79),5,1.5)
    for x in (-32.4,32.4):
        panel(iron,x,-28,46,63.4,69,2.1,2.8,.47)
        for k in range(5):
            z=19.6+k*13.42
            panel(teal if k<3 else silver,x,-29.3,z,60.9,12.88,2.91,1.16,.41)
            for s in (-1,1):
                for h in (-4.2,4.2):
                    knob(black,x+s*28.6,-30.73,z+h,.67,.29,8)
                for h in (-2.9,2.9):
                    knob(iron,x+s*25.5,-30,z+h,.91,4.32)
                m.rod(silver,(x+s*25.5,-34,z-3.68),(x+s*25.5,-34,z+3.68),.85)
            if k<3:
                for h in range(-2,3):
                    panel(black,x-6,-30.91,z+h*1.63,31,.91,.56,.4,.16)
                knob(iron,x+17,-30,z,3.98,2.49,28)
                knob(silver,x+17,-32,z,3,1.44,28)
                knob(led if k else red,x+17,-33.5,z+2,.41,.13,10)
            else:
                panel(black,x,-30.87,z,43,9.73,.65,.82,.22)
                for j in range(13):
                    for h in (-1,1):
                        on=j<9+int(2*sin(x+k+h))
                        panel((led if j<9 else red) if on else iron,x+(j-6)*2.89,-31.32,z+1.74*h,1.83,1.88,.51)
    m.box(oak,(0,0,87),(149,68,6),4,1.21)
    m.box(iron,(0,1,92),(142,60,6),4,1.43)
    m.box(grey,(0,1,95),(138,55,1.29),3.7,.52)
    # Piste dei cursori e manopole. I colori sono limitati ai riferimenti.
    for i in range(10):
        x=-38+6.05*i
        m.box(black,(x,-8,95.76),(1.54,28,.32),.58,.11)
        for j in range(15):
            w=1.38 if j%7==0 else .78
            m.box(iron,(x+1.94,-21.6+1.95*j,95.68),(w,.14,.15))
        m.box(teal,(x,-9+9*sin(i*1.73),96.74),(4.53,3.17,2.15),.77,.45)
        for k in range(2):
            y=11+k*8
            m.rod(iron,(x,y,95.5),(x,y,99.54),2.13,16)
            m.rod(brass,(x,y,99.5),(x,y,99.98),1.84,16)
    for i in range(4):
        for j in range(5):
            x,y=27+i*8.46,-18+j*8.7
            m.box(iron,(x,y,96.2),(7.7,7.53,1.5),1.15,.42)
            m.box((led if j==2 else light if i==0 else teal),(x,y,97.3),(6.37,6.37,1.75),.99,.53)
    for y,r in ((-9,11.3),(14,7.25)):
        m.rod(iron,(-54,y,95.4),(-54,y,99),r,36)
        m.rod(silver,(-54,y,98.8),(-54,y,100),r-.74,36)
        m.rod(black,(-54,y,99.9),(-54,y,100.38),r-2,36)
        m.rod(brass,(-54,y-r+.9,99.8),(-54,y-r+.9,100.2),.48)
    # Monitor di ritorno, altoparlanti da controllo e ponte degli indicatori.
    for x in (-44,44):
        m.box(iron,(x,29,152),(6,6,131),2,.5)
    panel(iron,0,19,164,103,63,12,4,1.38)
    panel(black,0,12.6,164,96,55,2,1.71,.44)
    panel(black,0,11.52,164,92.63,52.4,.51,1.12,.15)
    for s in (-1,1):
        x=63*s
        panel(walnut,x,22,163,21,57,20,3.41,1.39)
        panel(iron,x,11.5,163,19.5,55,3.81,3.5,1.42)
        for z,r in ((150,8.52),(168,7.7),(182,4.59)):
            knob(black,x,10,z,r,1.3,36)
            m.collar(silver,(x,8.61,z),(0,1,0),r+.15,r-.48,.45,32)
            knob(iron,x,9,z,r*.67,1.4,28)
            knob(black,x,8,z,r*.34,1.24,24)
        panel(oak,x,22,117,18,37,18,2,.61)
    panel(teal,0,19,207,136,16,10,2.31,.91)
    for x in (-56,56):
        knob(iron,x,14,207,4.4,1.33,24)
        knob(red if x<0 else led,x,13,207,2.71,1.47,20)
    m.collision((0,0,48),(141,64,96))
    m.collision((0,20,155),(145,27,118))
    return m.finish(name, 62000)

if __name__ == "__main__":
    export_static(__file__,build)
