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
                knob(led if k else red,x+17,-33.39,z+2,.41,.24,10)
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
    # Lettura delle posizioni. Le tacche dei cursori stanno sulla sommità
    # degli slittini e gli indici dei potenziometri ruotano indipendentemente.
    for i in range(10):
        x=-38+6.05*i
        y=-9+9*sin(i*1.73)
        m.box(silver,(x,y,97.821),(3.62,.35,.08),.16,steps=1)
        for k in range(2):
            a=1.44+1.04*cos(5*i+2*k)
            h=11+k*8
            m.rod(black,(x,h,99.93),(x,h,100.16),1.46,12)
            m.rod(light,(x+.53*cos(a),h+.53*sin(a),100.17),
                  (x+1.38*cos(a),h+1.38*sin(a),100.17),.109,6)
    # Volantino di ricerca, invito del dito e controscala a intervalli regolari.
    for y,r in ((-9,11.3),(14,7.25)):
        m.collar(teal,(-54,y,100.4),(0,0,1),r-2.41,r-3.13,.37,32)
        m.rod(iron,(-54,y,100.36),(-54,y,100.52),r-3.08,32)
        for i in range(24):
            a=i*tau/24
            if i==18:
                continue
            d=r-(.93 if i%3==0 else 1.31)
            m.rod(iron,(-54+d*cos(a),y+d*sin(a),100),
                  (-54+(r-1.9)*cos(a),y+(r-1.9)*sin(a),100),.107,5)
    m.collar(silver,(-54,-14.16,100.54),(0,0,1),2.01,1.63,.32,20)
    m.rod(black,(-54,-14.16,100.49),(-54,-14.16,100.56),1.68,20)

    # Monitor di ritorno, altoparlanti da controllo e ponte degli indicatori.
    for x in (-44,44):
        m.box(iron,(x,29,152),(6,6,131),2,.5)
        for h in (144,184,207):
            m.box(black,(x,25,h),(9,6.48,6),1.12,.46)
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
            # Sospensione toroidale, cono in carta e cupola parapolvere.
            # L'ultimo bordo del cono torna dentro il cestello scuro.
            profile=[(.98,8.85),(.98,8.21),(.904,7.84),(.846,7.42),(.76,7.39),
                     (.69,7.87),(.67,8.25),(.54,7.98),(.35,7.38),(.313,7.04),
                     (.24,6.64),(.11,6.4)]
            base=len(m.faces)
            m.loft(black,[[(x+q*r*cos(a*tau/32),y,z+q*r*sin(a*tau/32))
                           for a in range(32)] for q,y in profile])
            for i in range(5*32,8*32):
                m.surface[base+i]=iron,True
            for i in range(4):
                a=tau*(i+.5)/4
                knob(black,x+(r-.15)*cos(a),8.43,z+(r-.15)*sin(a),.214,.22,8)
        panel(oak,x,22,117,18,37,18,2,.61)
        m.box(iron,(x,21.4,96.91),(18.83,20.44,4.19),2.42,.74)
        m.box(silver,(x,21.4,98.41),(19.08,20.69,.75),2.44,.27)
        panel(black,x,22,135.52,19.18,1.13,18.42,.51,.28)
        panel(iron,x,12.83,116,7.87,26.8,1.24,3.8,.51)
        panel(black,x,12.12,116,5.17,23.91,.73,2.51,.29)
    panel(teal,0,19,207,136,16,10,2.31,.91)
    for x in (-56,56):
        knob(iron,x,14,207,4.4,1.33,24)
        knob(red if x<0 else led,x,13,207,2.71,1.47,20)
        m.collar(silver,(x,12.67,207),(0,1,0),3.94,3.55,.47,28)
    # Selettori sotto la cornice, esterni al piano del ritorno di sala.
    panel(black,32,12.87,134.58,28,2.39,.86,1.04,.34)
    for i in range(6):
        x=21+3.16*i
        knob(iron,x,12.47,134.58,.9,.57,14)
        knob(silver,x,11.97,134.58,.69,.19,14)
    knob(iron,42.5,12.43,134.58,.94,.33)
    knob(led,42.5,12.17,134.58,.56,.26)
    # Dima di centraggio dei cursori e richiamo cromatico del canale.
    for i in range(10):
        x=-38+6.05*i
        m.box(iron,(x,-24,95.7),(4.36,1.91,.37),.42,steps=2)
        m.box(red if i==9 else led,(x,-24,95.91),(2.18,.66,.17),.25,steps=2)
    for x,y in ((-64.41,-23.43),(64.41,-23.43),(-44.68,22.17),(44.68,23.12)):
        m.rod(silver,(x,y,95.59),(x,y,95.98),.77,14)
        m.rod(iron,(x,y,95.93),(x,y,96.04),.39,6)
    m.collision((0,0,48),(141,64,96))
    m.collision((0,20,155),(145,27,118))
    return m.finish(name, 62000)

if __name__ == "__main__":
    export_static(__file__,build)
