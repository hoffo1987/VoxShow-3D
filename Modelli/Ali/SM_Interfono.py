"""Postazione di chiamata da studio. Cuffia aperta, coppie di linea e cornetta di bachelite."""
from math import cos, sin, tau, pi, degrees, radians
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
sys.path.insert(0,str(Path(__file__).resolve().parent))

from banco_film import (Model, export_static, plate, turn, ring, disc, screw, tilt,
                        plaque, marking, rounded, knurl, faceted, cord, port,
                        NUT, OAK, DARK, BLACK, CHINA, ENAMEL, MESH, PAPER,
                        SILVER, TEAL, LACQUER)


def receiver(m):
    # La presa si allarga alle estremità e si raccorda ai gusci filettati
    # dei trasduttori. Sezioni schiacciate sul dorso, raggio pieno sul palmo.
    x=-48.
    path=[]
    for z,d,w,r in ((-27,24,4.2,3.8),(-22,26,6.1,4.3),(-19,28,5.61,4.31),
                    (-17,29.3,4.72,4.31),(-12,30,4.26,3.84),(0,30.6,4.44,3.43),
                    (12,30,4.26,3.84),(17,29.3,4.72,4.31),(19,28,5.61,4.31),
                    (22,26,6.1,4.3),(27,24,4.2,3.8)):
        path.append([(x+w*cos(t),-d+r*sin(t)*(.79+.21*sin(t)),151+z)
                     for t in (tau*k/28 for k in range(28))])
    m.loft(BLACK,path)
    # Pulsante di presa di linea con riscontro tattile sul dorso.
    plate(m,DARK,x,33,151,6.3,19,1.87,2.88,.63,5)
    plate(m,ENAMEL,x,34.21,151,4.83,16.41,1.61,2.31,.51,5)
    for k in range(-4,5):
        plate(m,MESH,x,35.04,151+1.23*k,3.61,.64,.41,.29,0,2)
    for s in (-1,1):
        z=151+27*s
        # Forcella in acciaio, fermi in gomma e pistone di sgancio.
        plate(m,MESH,x,13,z,24,24,4.13,5.63,.69,6)
        turn(m,DARK,x,z,[(14.81,10.38),(16.21,10.38),(16.83,9.21),
                         (17.41,8.58),(17.92,7.44)],32)
        turn(m,BLACK,x,z,[(17.68,8.51),(18.33,9.53),(19.64,9.87),(21,9.87),(22,9.63),
                           (24,9.41),(25,8.76),(27,7.84),(29,6.11),(30,5.13),
                           (30.55,3.53),(30.61,1.41)],40)
        knurl(m,DARK,x,z,19.5,10.12,2.82,36)
        ring(m,SILVER,x,22.58,z,9.87,9.33,.61,40)
        turn(m,DARK,x,z,[(30.23,4.42),(31,4.16),(31.32,3.41)],24)
        disc(m,BLACK,x,31.12,z,3.02,.37)
        for k in range(12):
            t=k*tau/12
            disc(m,MESH,x+2.32*cos(t),31.37,z+2.32*sin(t),.43,.24,7)
        ring(m,SILVER,x,31.6,z,1.32,.81,.41,18)
        for j in (-1,1):
            # Le due estremità gommate della forcella trattengono il guscio.
            cord(m,SILVER,1.29,[(x+9*j,-12,z-7),(x+9*j,-19,z-7),
                               (x+8*j,-24,z-6),(x+7*j,-26,z-4.1)],12)
            disc(m,DARK,x+7*j,25.44,z-4.1,1.74,2.6,14)
            screw(m,x+7*j,28.01,z-4.1,.94)
        if s>0:
            plate(m,SILVER,x,13,191,9.8,6.45,3.47,1.27,.41)
            plate(m,BLACK,x,15.2,190,6.61,5,4.24,1.16,.52)
            m.rod(SILVER,(x,-16,186),(x,-16,191),1.81)
    # La spirale a passo costante è avvolta lungo un arco semicircolare
    # raccordato a due tratti verticali. I capicorda coprono i giri terminali.
    path=[]
    base,r=86,22
    length=28+pi*r+12
    for i in range(817):
        p=i*length/816
        a=min(pi,max(0.,(p-28)/r))
        u=-26-r*cos(a)
        h=base-r*sin(a)+max(0.,28-p)+max(0.,p-28-pi*r)
        w=tau*43*p/length
        d=23-11*p/length
        path.append((u+1.72*cos(w)*cos(a),-d+1.72*sin(w),h+1.72*cos(w)*sin(a),.62))
    m.tube(BLACK,path,9)
    for u,d,z in ((x,23,111),(-4,12,95)):
        m.rod(BLACK,(u,-d,z),(u,-d,z+9),2.33,16)
        m.rod(SILVER,(u,-d,z+6),(u,-d,z+9),2.76,16)
        for k in range(4):
            m.rod(DARK,(u,-d,z+k*1.3),(u,-d,z+k*1.3+.81),2.6,16)


def earcup(m,s):
    # Accostamento ruotato: si vede la capsula esterna a destra, a sinistra
    # la guarnizione in similpelle, il fondo in rete e la cucitura interna.
    first=len(m.vertices)
    def oval(slot,profile,hollow=False,n=32):
        m.loft(slot,[[(w,r*cos(t),r*1.21*sin(t)) for t in
                      (tau*k/n for k in range(n))] for w,r in profile],True,closed=hollow)
    oval(MESH,[(-4.3,9),(-3.82,9.21),(-3.3,8.91)])
    oval(BLACK,[(-3.47,10),(-3.47,6),(-4.53,5.64),(-6.54,5.91),(-7.3,6.39),
                (-7.81,7.14),(-7.86,8.32),(-7.21,9.31),(-6,9.93),(-4.37,10.19)],True)
    oval(DARK,[(-3.62,10.21),(-2.31,10.41),(-2.,10.33)])
    oval(SILVER,[(-2.11,10.39),(-1.48,10.41)])
    oval(ENAMEL,[(-1.54,10.19),(-.75,10.31),(1.54,9.89),(3.36,8.61),(4.31,7.8)])
    oval(BLACK,[(4.21,7.66),(4.83,7.42),(5.16,6.62)])
    oval(MESH,[(5.07,6.46),(5.28,6.39)])
    for i in range(-5,6):
        w=(36-i*i)**.5
        m.rod(DARK,(5.37,-w,1.34*i),(5.37,w,1.34*i),.29,8)
    for i in range(36):
        a,b=i*tau/36,(i+.54)*tau/36
        m.rod(DARK,(-7.82,8.34*cos(a),10.02*sin(a)),(-7.82,8.34*cos(b),10.02*sin(b)),.124,6)
    for side in (-1,1):
        m.rod(SILVER,(0,side*9.41,0),(0,side*12.61,0),1.97,16)
        m.rod(BLACK,(0,side*11.88,0),(0,side*13.21,0),1.26,8)
    arc=[(0,11.31*cos(t),14.61*sin(t),1.12) for t in (pi*j/24 for j in range(25))]
    m.tube(SILVER,arc,12)
    # Passaggio alle coordinate della stazione senza riflessione.
    a=radians(-34 if s>0 else 146)
    for v in m.vertices[first:]:
        v.x,v.y,v.z=-101+15*s+v.x*cos(a)-v.y*sin(a),-23+v.x*sin(a)+v.y*cos(a),143+v.z


def headset(m):
    x=-101
    plate(m,NUT,x,4.8,157,48,92,9.6,3,1.43,5)
    plate(m,DARK,x,9.1,157,45,89,2.84,2.91,.51,4)
    plate(m,MESH,x,10.66,157,42.71,86.61,1.73,2.72,.44,5)
    for k in range(10):
        for j in range(9):
            disc(m,BLACK,x+(k-4.5)*3.95,11.44,145+3.32*j,.53,.27,8)
    for k in range(-4,5):
        h=2+5*cos(k*1.17)**2
        plate(m,SILVER if k else LACQUER,x+k*2.71,11.57,120,1.06,h,.48,.51)
    for s in (-1,1):
        m.box(DARK,(x+22*s,-6,121),(2.34,9,13),.84,.22)
        screw(m,x+21*s,10.46,120,1.04,s*31)
    disc(m,DARK,x,10,186,5.52,4.81)
    disc(m,SILVER,x,14,186,2.14,18.3)
    disc(m,DARK,x,31.31,186,4.38,1.87)
    for s in (-1,1):
        earcup(m,s)
        a=x+15*s
        m.rod(SILVER,(a,-23,156),(a,-23,172),1.46,12)
        m.box(DARK,(a,-23,164),(4.6,11.76,13),1.71,.41)
        plate(m,ENAMEL,a,28.86,164,3.8,9,.78,.87,.19)
        screw(m,a,29.21,165,1.08,s*41)
        for d in (19.8,26.2):
            cord(m,SILVER,.78,[(a,-d,165),(a+s*3,-d,176),(a+s*2,-d,184),
                               (a-s*4,-d,192),(x,-d,195)],9)
    # L'archetto imbottito è sospeso sotto il doppio nastro d'acciaio.
    def pad(t,a):
        return (x+16*cos(t)+2.21*cos(t)*sin(a),-23+6.6*cos(a),168+22*sin(t)+2.21*sin(t)*sin(a))
    m.loft(BLACK,[[pad(t,-j*tau/20) for j in range(20)] for t in
                  (pi*(.066+.868*i/32) for i in range(33))])
    for i in range(27):
        t=pi*(.12+.76*i/27)
        m.rod(SILVER,pad(t,pi),pad(t+.05,pi),.1,6)
    # Il cavo rientra sotto la plancia con uno spinotto a gomito.
    cord(m,BLACK,.74,[(-116,-23,134),(-117,-23,121),(-115,-22,96),
                     (-107,-20,75),(-91,-19,68),(-71,-18,71),(-58,-17,84),
                     (-56,-17,99)],10,7)
    for x,d,z in ((-116,23,125),(-56,17,94)):
        m.rod(DARK,(x,-d,z),(x,-d,z+10),1.43,14)
        for k in range(4):
            m.rod(SILVER,(x,-d,z+k*1.33),(x,-d,z+k*1.33+.52),1.51,14)
    disc(m,SILVER,-56,10.7,103,2.81,6.62,18)


def patchbay(m):
    # La piccola matrice laterale è separata dai comandi in bachelite.
    plate(m,NUT,102,4.14,143,54,123,8.28,1.52,.47)
    plate(m,DARK,102,8.3,143,51,120,2.52,1.11,.41)
    plate(m,ENAMEL,102,9.5,179,47,43,1.41,.84,.21)
    for k in range(4):
        x=87+10*k
        for z in (175,164):
            port(m,x,10.12,z,3.54)
        plate(m,CHINA,x,10.37,182.73,8.71,4,.54)
        marking(m,x,10.71,182.54,6)
        knurl(m,BLACK,x,192,9.93,4.21,4.44,15)
        disc(m,SILVER,x,14.23,192,3.52,.61)
        plate(m,DARK,x,14.97,192,.51,5.51,.34,angle=k*31)
    for x,z,slot in ((87,175,LACQUER),(117,164,LACQUER),(97,164,BLACK),(107,175,BLACK)):
        disc(m,DARK,x,10.43,z,2.51,5.81)
        knurl(m,SILVER,x,z,12,2.74,2.79,13)
        turn(m,slot,x,z,[(16.11,2.48),(17.,2.46),(19.33,1.43),(21,1.24)],14)
    cord(m,LACQUER,.83,[(87,-21,175),(87,-24,172),(85,-25,146),
         (88,-25,138),(101,-24,134),(116,-24,139),(117,-25,158),(117,-21,164)],9)
    cord(m,BLACK,.78,[(97,-21,164),(97,-28,159),(97,-29,145),
         (102,-29,141),(108,-29,146),(108,-27,170),(107,-21,175)],9)
    # Schede di assegnazione infilate nella tasca di lamiera.
    for j in range(3):
        start=len(m.vertices)
        d=10.63+1.12*j
        plate(m,PAPER,0,d,0,31,34,1.21,.41)
        plate(m,TEAL if j else LACQUER,0,d+.67,13,29,5.62,.21)
        marking(m,-4,d+.84,13,16,PAPER)
        for k in range(3):
            marking(m,-6,d+.67,7-4*k,14)
            marking(m,8,d+.67,7-4*k,7)
        for k in range(4):
            plate(m,BLACK,10+k,d+.85,13,.4,3.3,.24)
        tilt(m,start,99+4*j,0,112-2*j,8-7*j)
    outline=[(80,86),(124,86),(124,108)]
    outline.extend([(102+9.6*cos(a),108-7.5*sin(a)) for a in (k*pi/14 for k in range(15))])
    outline.append((80,108))
    faceted(m,ENAMEL,17.41,outline,3.61)
    for s in (-1,1):
        m.box(DARK,(102+21.64*s,-13,97),(1.6,8.3,22),.54,.21)
    m.box(DARK,(102,-13,86),(45,8.3,3),.87,.32)


def level(m):
    # Le barre graduate seguono il centro di rotazione della lancetta.
    x=-8
    rounded(m,DARK,x,165,[(10.81,39,23,2.9),(13.1,39,23,2.91),
            (14.,37.4,21.4,2.4),(14.,35.6,19.5,1.74),(13.,34,18,1.14),
            (10.91,34,18,1.14)],hollow=True)
    plate(m,PAPER,x,12,165,36,19.61,1.71,1.71,.42)
    for j in range(-18,19):
        t=.042*j
        slot=LACQUER if j>9 else BLACK
        for r,l,w in ((20.31,1.33 if j%3 else 3.2,.26),(22.58,.61,.92)):
            plate(m,slot,x+r*sin(t),13.01,149+r*cos(t),w,l,.41,angle=-degrees(t))
    for j in range(8):
        plate(m,BLACK,x+j*.71-2.6,13.04,173,.34,.8+1.21*sin(j)**2,.43)
    plate(m,LACQUER,x-4.11,13.54,162.63,.43,16.3,1.46,angle=16.78)
    plate(m,BLACK,x,13.32,156.71,16,3.71,1.41,1.39,.51)
    screw(m,x,14.11,157,1.21)
    # Il traforo di protezione è davanti alla tela scura del diffusore.
    disc(m,DARK,x,10.9,137,15,2.33,52)
    disc(m,MESH,x,13,137,13.81,.61,52)
    ring(m,SILVER,x,13.67,137,14.26,13.48,.76,52)
    for j in range(-9,10):
        w=(13.21**2-(1.4*j)**2)**.5
        plate(m,BLACK,x,13.73,137+j*1.4,2*w,.92,1.04,.42,.26,2)
    for i in range(-6,7):
        a=i*1.76
        h=(13.77**2-a*a)**.5
        plate(m,SILVER,x+a,14.17,137,.71,2*h,1.14,.32,.14,2)
    disc(m,DARK,x,14.34,137,5.23,1.12,24)
    disc(m,ENAMEL,x,15.31,137,4.51,.83,24)
    for k,h in enumerate((2.3,4.22,6.6,3.61,2.61)):
        plate(m,PAPER,x+(k-2)*1.23,16.21,137,.59,h,.26,.24)


def build(name):
    m=Model()
    # Telaio a muro, traverse in rovere e piastra frontale smontabile.
    for z in (116,181):
        m.box(OAK,(0,-2.16,z),(247,4.32,12.41),.61,.22)
    plate(m,BLACK,0,2.25,151,143,110,4.5,4.11,.76,5)
    rounded(m,DARK,0,151,[(3,146,111,5),(8,145,111,6),(9.41,143,109,6)],7)
    plate(m,ENAMEL,0,10.12,151,139,105,2.42,3.52,.66,6)
    plate(m,TEAL,-48,11.44,151,31.42,98,.87,2.32,.31)
    plate(m,MESH,13,11.23,181,99,1,.6)
    for s in (-1,1):
        for k in range(17):
            plate(m,BLACK,67*s,11.3,119+k*4,2.13,1.23,.54,.56,0,2)
        for z in (104,199):
            screw(m,s*65,11.31,z,1.14,19*s)
        x=15+43.5*s
        disc(m,BLACK,x,11.12,192,3.7,1.24)
        disc(m,SILVER,x,12.19,192,3.06,1.18)
        turn(m,LACQUER if s>0 else CHINA,x,192,[(13,2.54),(14.,2.51),(15.26,1.33)],16)
    for k in range(3):
        z=169-18*k
        # La targhetta è allineata al tasto di chiamata a molla.
        plaque(m,32,12.76,z,33.6,12.96)
        plate(m,DARK,56.61,12.62,z,13.64,14.63,3.07,1.34,.51)
        plate(m,BLACK,56.61,14.31,z,12.41,13.01,1.31,1.16,.41)
        rounded(m,CHINA,56.61,z,[(14.31,11.41,12.3,1.2),(17.,10.72,11.36,1.34),
                (17.87,10.11,10.81,1.31),(18.22,9.23,9.9,1.04)],5)
        plate(m,DARK,56.61,18.3,z+2,7.23,1.51,.44,.67)
        for j in range(k+1):
            plate(m,BLACK,56.61+(j-k*.5)*1.63,18.32,z-1.6,.67,2.16,.37,.31)
    for x in (-27,-18):
        port(m,x,11.24,111,3.23)
    knurl(m,DARK,58,111,11.,5.46,4.13)
    disc(m,SILVER,58,15.01,111,4.69,.67)
    plate(m,BLACK,58,15.71,111,.71,7.46,.24,angle=-27)
    # Cartoncino trattenuto il tempo della riparazione.
    plate(m,BLACK,18,11.98,111,63.4,12.6,1.34,.71,.29)
    for s in (-1,1):
        plate(m,LACQUER,18+s*30.54,12.61,111,3.41,15.1,.71,angle=s*8)
    level(m)
    receiver(m)
    headset(m)
    patchbay(m)
    return m.finish(name,95000)


if __name__ == "__main__":
    export_static(__file__,build)
