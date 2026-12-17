"""Rivestimenti interni e orologio della cabina. Y positiva verso il banco."""
import sys
from pathlib import Path
from math import cos, sin, tau

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static

oak, walnut, brass = "MI_Legno", "MI_Noce", "MI_Ottone"
iron, black, steel = "MI_Metallo", "MI_Tela", "MI_Alluminio"
fabric, liner, ivory = "MI_Petrolio","MI_Parete","MI_Avorio"


def clock(m):
    # Il perno accoglie le tre lancette mobili disposte in VoxBooth.
    x,y,z = -292.1,154,183
    def disc(mat,d,r,h):
        m.rod(mat,(x+d,y,z),(x+d+h,y,z),r,84)
    disc(black,-2,32,2)
    for d,outer,inner,thick,mat in ((.1,32,29.8,2.4,walnut),(1,30.5,26,2,iron),
                                    (2.24,30.6,29.46,.72,brass),(2.32,27.56,26.26,.39,steel)):
        m.collar(mat,(x+d,y,z),(1,0,0),outer,inner,thick,84)
    disc(black,.5,26.67,.88)
    for i in range(60):
        a = i*tau/60
        major = i%5==0
        length = 3.63 if major else 1.31
        r = 24.9-length*.5
        m.box(ivory if major else steel,(x+1.53,y-r*sin(a),z+r*cos(a)),
              (.34,1.31 if major else .4,length),rotation=(6*i,0,0))
    for r in (16.9,17.42,25.56):
        m.collar(steel,(x+1.41,y,z),(1,0,0),r,r-.17,.13,96)
    for j in range(8):
        a=(j+.5)*tau/8
        u,v=y+28.54*sin(a),z+28.54*cos(a)
        m.rod(steel,(x+1.9,u,v),(x+2.67,u,v),.77,14)
        m.rod(black,(x+2.5,u,v),(x+2.76,u,v),.37,6)
    disc(iron,1.22,2.22,1.96)
    disc(brass,3.,1.4,.51)


def build(name):
    m = Model()
    def face(slot,y,z,width,height,x,depth,r=.78,roll=.31):
        m.box(slot,(x,y,z),(width,height,depth),r,roll,2,(90,0,90))
    # I ritorni a lato dell'anta lasciano 138 cm liberi anche in apertura.
    # Il pannello dietro il monitor è a filo del fondo degli strumenti.
    for s in (-1,1):
        for j in range(4):
            y = s*(103+68*j)
            face(fabric if j in (0,3) else liner,y,155,67.31,300,-298.52,2.78)
            face(walnut,y,41,67.22,62,-296.77,1.9)
            for k in range(-3,4):
                face(oak,y+k*9.29,41,6.86,60,-295.38,1.69,.55,.18)
            for z in (81,274):
                face(iron,y,z,65.3,3.8,-296.5,1.56)
        for z,h,mat in ((7,13,iron),(76,7.56,walnut),(280,7,walnut),(297,20,iron)):
            face(mat,205*s,z,271,h,-295.9,3.58)
        for z in (12.64,77.4,280.6):
            face(brass,205*s,z,270,.83,-293.86,.78,.28,.13)
        face(black,71*s,152,5.9,303,-295,6)
        face(brass,71*s,152,.97,299,-291.68,.74,.35,.17)
    # Imposte fonoassorbenti sopra la porta e presa d'aria a lamelle.
    face(iron,0,265,135,68,-297,4.2,2.33,.75)
    face(walnut,0,265,132,64,-294.36,2.3,1.84,.69)
    face(black,0,265,123,54,-292.64,2,1.56,.54)
    for k in range(-6,7):
        m.box(iron,(-290.98,0,265+k*3.94),(4.18,121,1.9),.67,.31,2,(0,24,0))
    for s in (-1,1):
        face(steel,42*s,265,1.3,53,-288.74,1.13,.53,.26)
    clock(m)
    # Terminale di servizio accanto alla porta. Colonne di interruttori
    # con levette protette e sportellino del portafusibili.
    face(walnut,228,151,61.92,84,-293.65,7,5.63,1.4)
    face(iron,228,151,58.8,81,-289.65,3,4.71,.89)
    face(fabric,228,151,55.7,78,-287.93,2.13,3.98,.63)
    for z in (138,161):
        face(black,228,z,49,17,-286.2,2.33,1.73,.91)
        for i in range(-3,4):
            y=228+i*6.53
            face(ivory,y,z,5.95,14.4,-284.83,2.32,.93,.34)
            face(iron,y,z,4.11,7.84,-283.4,1.04,.8,.44)
            m.box(brass if i==-2 else steel,(-282.2,y,z+1.27),
                  (2.31,4.36,3.19),.66,.35,3,(0,24,0))
    for i in range(4):
        face(black,228,114+i*2.39,43,.96,-286.74,.65,.41,.21)
    face(black,228,179,47,10.66,-286.1,1.69,1.06,.39)
    for s in (-1,1):
        m.rod(iron,(-294,228+s*13,191),(-294,228+s*13,276),1.83,14)
        for z in (199,229,264):
            m.collar(steel,(-294,228+s*13,z),(0,0,1),2.28,1.67,2.68,16)
    # Due nicchie cieche scanalate sulle testate del locale. Le listellature
    # terminano prima della finestra del vano scala. Dietro l'archivio
    # restano a vista anche la fascia superiore e il taglio d'ombra.
    for sign,lo,hi in ((-1,24,134),(1,-289,-246)):
        width = hi-lo
        y = 341.22*sign
        m.box(black,((lo+hi)*.5,y,148),(width,2,263),.77,.33)
        count = round(width/6)
        for i in range(count):
            x = lo+width*(i+.5)/count
            d = (3.4,4.3,5.71,4.8,3.7,3.1,3.91)[i%7]
            m.box(oak if i%5 else walnut,(x,y-sign*d*.5,148),
                  (width/count*.75,d,259),1.01,.31)
        for z in (20,91,276):
            m.box(iron,((lo+hi)*.5,y-6*sign,z),(width+1,2.49,4.55),.66,.25)
            m.box(brass,((lo+hi)*.5,y-7.31*sign,z),(width-.7,.62,.86),.25,.12)
    # Battuta superiore continua, con pannelli di ispezione e scuretti.
    for s in (-1,1):
        for k in range(12):
            m.box(fabric,(-280+36.33*k,342.8*s,301.76),(35.5,2.9,13.4),.84,.38)
        m.box(steel,(-80,341*s,294.5),(433,1.37,1.18),.4,.12)
    # Scatola di derivazione del banco con prese e interruttori.
    face(iron,98,125,34.8,19.4,-294.7,6,2.4,1.34)
    face(steel,98,125,32,17,-291.3,1.87,1.48,.67)
    for k in (-1,0,1):
        face(black,98+10*k,125,8.1,13,-290.1,1.78,.78,.53)
        m.box(ivory,(-288.85,98+10*k,125),(2.02,6.66,10.43),.57,.33,2,(0,9*k,0))
    m.collision((-299.,185,148),(1,186,245))
    return m.finish(name,68000)


if __name__ == "__main__":
    export_static(__file__,build)
