"""Alzata del tavolo di montaggio. X e Z sul fronte, profondità verso −Y."""
import sys
from pathlib import Path
from math import cos, sin, tau, pi

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static

oak, walnut, brass = "MI_Legno", "MI_Noce", "MI_Ottone"
iron, black, steel = "MI_Metallo", "MI_Tela", "MI_Alluminio"
teal, felt, ivory = "MI_Petrolio", "MI_Parete", "MI_Avorio"
opal, red, blue = "MI_Opale", "MI_InOnda", "MI_Smalto"
out = (0,-1,0)


def build(name):
    m = Model()

    def panel(mat,x,z,y,w,h,t,r=.8,b=.15):
        m.box(mat,(x,y,z),(w,h,t),r,b,3,(90,0,0))

    def pin(mat,x,z,y,r,t,n=16):
        m.rod(mat,(x,y,z),(x,y-t,z),r,n)

    def screw(x,z,y):
        pin(steel,x,z,y,.69,.32)
        pin(iron,x,z,y-.28,.32,.11,6)

    # Traversi solidali al telaio e appoggi disaccoppiati.
    panel(iron,0,187,36,344,154,6,5,.9)
    panel(walnut,0,187,32.6,340,150,3.8,4,.72)
    for x,w in ((-113,102),(0,119),(113,102)):
        panel(black,x,185,30.1,w,112,3.3,2.4,.51)
        panel(felt,x,185,28.5,w-2.6,109.4,1.88,2.2,.72)
        for dx in (-1,1):
            for dz in (-1,1):
                screw(x+dx*(w*.5-3.1),185+dz*51.84,27.7)
    for x in (-167,-60.72,60.72,167):
        panel(steel,x,186,27.6,1.38,112,1.33,.54,.31)
    for j in range(34):
        x=-161.7+9.8*j
        panel(oak if j%4 else walnut,x,252,29,7.99,18.79,4.7,.74,.33)
    for z in (136,214.65):
        panel(iron,0,z,26.8,329,5.32,2.11,1.24,.51)
        for d in (-1,1):
            panel(steel,0,z+2*d,25.38,327,.76,1.48,.29,.12)
        for k in range(-23,24):
            panel(black,k*6.79,z,25.69,4.32,1.12,.31,.52,.094)
    # Carter piegato con barra luminosa schermata.
    m.box(walnut,(0,19,239.82),(348,35,7.36),4.8,1.2,5)
    m.box(iron,(0,16,236.27),(343,30,3.47),3.7,.84,4)
    for x in (-114,0,114):
        m.box(steel,(x,8,234.71),(109,10,2.4),2.81,.61)
        m.box(opal,(x,8,233.72),(106,7.17,2.53),2.1,.72)
        for i in range(-6,7):
            m.box(iron,(x+i*7.63,8,233.7),(.43,8.35,3.18),.18,.08)
    panel(teal,0,225.18,26.3,324,13.3,4,2.74,.94)
    panel(iron,0,225.18,24,321,11.38,1.26,1.7,.41)
    for s in (-1,1):
        for x in (51,150):
            screw(s*x,225,23.41)
        panel(brass,s*57,225,23.24,.86,8.77,.57,.31,.14)
    # Due rulli di coda e uno di nastro adesivo
    # con supporti, nuclei, flange e spire a vista.
    for j,(x,r,mat) in enumerate(((-137,14.4,ivory),(-102,15.2,teal),(-74,8.6,walnut))):
        z=192
        panel(iron,x,205,23,4.18,22.72,5.28,1.72,.49)
        screw(x,211.5,20.23)
        pin(steel,x,z,26.8,1.79,18)
        m.collar(mat,(x,15,z),out,r,5,6.83,56)
        m.collar(black,(x,15,z),out,5.19,3.57,7.34,48)
        for dr in (.37,1.12,2.08):
            m.collar(brass if j==1 else oak,(x,11.55,z),out,r-dr,r-dr-.15,.19,64)
        pin(iron,x,z,10.06,2.94,1.93,24)
        pin(brass,x,z,8.29,1.74,1.47,12)
        screw(x,z,6.91)
        m.box(mat,(x+r-.16,15,z-8.73),(.32,6.81,17.8),.13,.061)
    # Visore a parete. Scala dei grigi e tre tacche di registro sul vetro
    # diffusore, sotto la barra dei nastri. Il carter è fissato al pannello.
    for mat,w,h,y,d in ((walnut,89,20,25.89,4.6),(iron,87.9,18.86,23.54,2.4),
                         (steel,85,16.58,22.37,1.51),(black,84.2,15.87,21.59,1.4),
                         (ivory,78.44,12.58,20.86,1.1)):
        panel(mat,-113,155.5,y,w,h,d,2.1,.42)
    for i,mat in enumerate((black,iron,felt,steel,ivory,opal,brass,teal,blue)):
        x=-145+i*8
        panel(mat,x,155.5,20.22,7.91,8.48,.57,.17,.082)
        if i in (0,4,8):
            mark=black if i==4 else ivory
            m.collar(mark,(x,19.92,155.5),out,2.83,2.69,.2,32)
            for w,h in ((.17,6.99),(6.99,.17)):
                panel(mark,x,155.5,19.84,w,h,.14,.065,.037)
        for j in range(4):
            for s in (-1,1):
                panel(iron,x+(j-1.5)*2,155.5+5*s,20.24,.98,.69,.34,.19,.09)
    for x in (-153.33,-72.67):
        for z in (150.3,160.7):
            screw(x,z,20.93)
    # Ganci per gli attrezzi. Due forbici da giunta con occhielli aperti.
    for k in (-1,1):
        x=k*44
        panel(steel,x,213,22,4.37,8.07,6.99,1.22,.54)
        for j in (-1,1):
            cx=x+j*3.86
            m.rod(iron,(x,22,210),(cx,22,207.61),1.03,12)
            pin(iron,cx,207.61,22,1.03,12)
            pin(brass,cx,207.61,10,1.68,1.25)
            m.collar(iron,(cx,14-j*.38,206),out,4.16,2.78,1.29,32)
            m.collar(brass,(cx,14-j*.38,206),out,3.06,2.67,1.49,32)
            m.tube(steel,[(cx,14-j*.38,202.4,.88),(x+j*.34,14-j*.38,192.6,.96),
                          (x-j*1.04,14-j*.38,181.6,.69),(x-j*1.31,14-j*.38,177.4,.14)],10)
        pin(brass,x,192.6,15,1.42,2.08)
        screw(x,192.6,12.95)
    # Rastrelliera dei punzoni.
    panel(walnut,0,180.7,21.13,53.42,10,10.45,2.18,.66)
    panel(iron,0,181,15.84,50.7,6.91,1.08,1.31,.41)
    for i in range(-3,4):
        x=i*7.1
        z=197+2*cos(i*2.83)
        m.rod(steel,(x,20,169),(x,20,z),.73,12)
        m.tube((oak,teal,black)[i%3],[(x,20,z+d,r) for d,r in
               ((-8,1.48),(-7,1.95),(-2,1.77),(1,2.64),(3,2.23),(3.62,1.78))],14)
        m.collar(brass,(x,20,z-7),(0,0,1),2.07,1.37,1.19,16)
        pin(brass,x,181,15.56,1.24,.77)
    # Schede di lavorazione infilate sotto due clip a molla, con battute
    # per il metraggio e linguette colorate per riconoscere le copie.
    for j,x in enumerate((89,134)):
        panel(oak,x,186,25,40.5,53.7,2.6,2.43,.57)
        for i in range(3):
            panel(ivory,x+.4*i,185+.42*i,23.34-.28*i,36,46,.31,.48,.073)
        panel(blue if j else teal,x+.8,204.4,22.57,34.21,6.7,.24,.52,.081)
        for i in range(7):
            z=199-i*4.77
            panel(iron,x+.8,z,22.56,32,.16,.17,.05,.028)
            if i<6:
                panel(teal if i!=2 else walnut,x-14,z-2.11,22.52,1.34,1.24,.19,.16,.047)
                # La descrizione e la sigla di ciascuna riga sono testo in gioco.
                panel(iron,x+13.8,z-2.37,22.53,1.93,1.91,.25,.28,.078)
                panel(ivory,x+13.8,z-2.37,22.41,1.48,1.51,.19,.26,.074)
                if i<5-j:
                    m.rod(teal,(x+13.14,22.31,z-2.35),(x+13.64,22.31,z-2.99),.15,8)
                    m.rod(teal,(x+13.64,22.31,z-2.99),(x+14.76,22.31,z-1.44),.15,8)
        for dx in (4,11):
            panel(iron,x+dx,184.69,22.55,.14,28.5,.18,.052,.03)
        panel(iron,x,211.71,21.33,15.7,6.36,3.1,1.23,.59)
        m.rod(steel,(x-8,19.7,211.2),(x+8,19.7,211.2),.87,16)
        for s in (-1,1):
            screw(x+5.73*s,213.25,19.78)
    m.collision((0,35,188),(339,3,146))
    return m.finish(name,95000)


if __name__ == "__main__":
    export_static(__file__,build)
