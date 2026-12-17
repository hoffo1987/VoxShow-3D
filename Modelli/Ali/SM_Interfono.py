"""Postazione di chiamata da studio. Cuffia aperta, coppie di linea e cornetta di bachelite."""
from math import cos, sin, tau, pi, degrees, radians
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
sys.path.insert(0,str(Path(__file__).resolve().parent))

from banco_film import (Model, export_static, plate, turn, ring, disc, screw, tilt,
                        plaque, marking, rounded, knurl, faceted, cord, port,
                        NUT, OAK, GOLD, DARK, BLACK, CHINA, ENAMEL, MESH, PAPER,
                        SILVER, TEAL, LACQUER, OCHRE)
from cuffia_05 import headset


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
    plate(m,GOLD,x,33,151,6.4,20.2,1.89,2.9,.61,6)
    plate(m,DARK,x,33.38,151,5.96,19.41,1.86,2.85,.61,6)
    plate(m,ENAMEL,x,34.21,151,4.83,16.41,1.61,2.31,.51,5)
    for k in range(-4,5):
        plate(m,MESH,x,35.04,151+1.23*k,3.61,.64,.41,.29,0,2)
    # Il sottile profilo d'ottone segue il bordo dell'impugnatura.
    for s in (-1,1):
        cord(m,GOLD,.19,[(x+4.22*s,-30,136),(x+3.99*s,-31.12,143),
                          (x+4.17*s,-31.74,151),(x+3.99*s,-31.12,159),(x+4.22*s,-30,166)],7)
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
        # Fondello ventilato e ghiera del microfono, due disegni di foratura.
        ring(m,GOLD,x,30.96,z,4.06,3.8,.47,36)
        ring(m,GOLD,x,23.53,z,9.57,9.12,.34,40)
        for k in range(18):
            t=k*tau/18
            plate(m,MESH,x+5.88*cos(t),29.14,z+5.88*sin(t),.48,1.56,1.19,.224,
                  angle=degrees(t))
            if s==1 or k%2==0:
                disc(m,DARK,x+2.29*cos(t),31.28,z+2.29*sin(t),.31 if s>0 else .44,.29,7)
        ring(m,SILVER,x,31.48,z,1.46,1.07,.42,20)
        screw(m,x,31.41,z,.93,s*29)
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


def patchbay(m):
    # La piccola matrice laterale è separata dai comandi in bachelite.
    plate(m,NUT,102,4.14,143,54,123,8.28,4.71,1.54,6)
    plate(m,GOLD,102,7.88,143,52.4,121.4,1.41,3.8,.41,5)
    plate(m,DARK,102,8.3,143,51,120,2.52,3.2,.61,6)
    plate(m,ENAMEL,102,9.5,179,47,43,1.41,2.6,.38,5)
    plate(m,TEAL,102,10.06,164,45,9,.69,1.31,.21)
    for s in (-1,1):
        for z in (86,142,201):
            screw(m,102+s*23,9.48,z,.88,57+22*s)
        plate(m,GOLD,102+s*15,9.69,154.6,11,.47,.47)
        for k in range(4):
            plate(m,BLACK,102+s*(17.3-2.29*k),9.62,128,1.43,4.73,.63,.66)
    for k in range(4):
        x=87+10*k
        for z in (175,164):
            port(m,x,10.12,z,3.54)
        plate(m,CHINA,x,10.37,182.73,8.71,4,.54)
        for j in range(-5,6):
            a=.387*j
            plate(m,CHINA if j<4 else LACQUER,x+4.49*sin(a),10.32,192+4.49*cos(a),
                  .32,.9 if j%5==0 else .58,.46,angle=-degrees(a))
        knurl(m,BLACK,x,192,9.93,4.21,4.44,15)
        disc(m,SILVER,x,14.23,192,3.52,.61)
        a=(-.82,-.26,.56,1.21)[k]
        plate(m,DARK,x+1.79*sin(a),14.97,192+1.79*cos(a),.58,2.65,.43,.24,angle=-degrees(a))
        disc(m,GOLD,x,14.75,192,.74,.38,12)
        for z in (175,164):
            ring(m,GOLD,x,10.46,z,3.96,3.42,.51,24)
    for x,z,slot in ((87,175,LACQUER),(117,164,LACQUER),(97,164,BLACK),(107,175,BLACK)):
        disc(m,DARK,x,10.43,z,2.51,5.81)
        knurl(m,SILVER,x,z,12,2.74,2.79,13)
        ring(m,GOLD,x,15.56,z,2.64,2.26,.68,18)
        for j in range(3):
            ring(m,DARK,x,19.5+j*.67,z,1.61-j*.12,1.1,.42,14)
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
        if j==2:
            disc(m,LACQUER,9,d+.61,4,2.04,.26,16)
            ring(m,PAPER,9,d+.86,4,1.56,1.23,.19,16)
            plate(m,PAPER,9,d+.91,4,2.02,.52,.21,angle=21)
        tilt(m,start,99+4*j,0,112-2*j,8-7*j)
    outline=[(80,86),(124,86),(124,108)]
    outline.extend([(102+9.6*cos(a),108-7.5*sin(a)) for a in (k*pi/14 for k in range(15))])
    outline.append((80,108))
    faceted(m,ENAMEL,17.41,outline,3.61)
    for s in (-1,1):
        m.box(DARK,(102+21.64*s,-13,97),(1.6,8.3,22),.54,.21)
    m.box(DARK,(102,-13,86),(45,8.3,3),.87,.32)
    plate(m,GOLD,102,17.74,93,15.81,8.72,1.33,1.31,.42)
    plate(m,DARK,102,18.48,93,14.93,7.76,.86,1.07,.23)
    for s in (-1,1):
        screw(m,102+s*17.64,17.45,93,.83,19*s)
        plate(m,GOLD,102+16.14*s,17.45,107.53,12.41,.89,.73,.38,.14)


def level(m):
    # La scala segue il perno reale a quota 154. Lo zero separa la lacca dal nero.
    x=-8
    rear=len(m.vertices)
    plate(m,DARK,x,11.52,165,40.5,23.93,1.93,3.8,.66,6)
    stop=max(-p.y for p in m.vertices[rear:])
    rounded(m,GOLD,x,165,[(12.6,40.1,23.51,3.6),(14.16,39.32,22.64,3.16),
            (14.16,38.17,21.52,2.64),(12.64,37.88,21.3,2.5)],6,True)
    rounded(m,BLACK,x,165,[(12.34,38.15,21.61,2.7),(14.28,38.13,21.49,2.72),
            (14.88,37.2,20.72,2.3),(14.88,35.88,19.5,1.96),
            (12.52,34.41,18.43,1.33)],6,True)
    dial=len(m.vertices)
    plate(m,PAPER,x,12.41,165,36,19.61,1.12,1.71,.42)
    if max(-p.y for p in m.vertices[dial:])-stop<.4:
        raise ValueError("Il fondo scuro può affiorare sul quadrante avorio")
    for j in range(-18,19):
        t=.043*j
        slot=LACQUER if j>6 else BLACK
        l=2.41 if j%3==0 else .95
        r=19.26-l*.5
        plate(m,slot,x+r*sin(t),13.01,154+r*cos(t),.27 if j%3 else .38,l,.19,angle=-degrees(t))
    for j in range(-19,19):
        t=.043*(j+.5)
        r=19.75
        plate(m,LACQUER if j>=6 else BLACK,x+r*sin(t),13.02,154+r*cos(t),.89,
              .71 if j>=6 else .27,.23,angle=-degrees(t))
    # La lancetta a riposo entra sotto la calotta della bobina.
    faceted(m,LACQUER,13.69,[(x+.53,154.6),(x-.51,154.2),(x-15.56,166.47),(x-15.43,166.86)],.44)
    plate(m,BLACK,x,13.49,156.1,13.5,3.94,1.61,1.84,.44,5)
    disc(m,DARK,x,13.77,157,2.05,.72,24)
    screw(m,x,14.48,157,1.36,-32)
    for s in (-1,1):
        for j in (155.98,174.12):
            screw(m,x+18.28*s,14.06,j,.62,41*s)


def loudspeaker(m):
    # Corone concentriche e razze piegate davanti al diaframma e al tessuto acustico.
    x,z=-8,136.42
    turn(m,DARK,x,z,[(11.13,15.78),(12.43,15.88),(13.88,15.19),(14.37,14.33)],64)
    disc(m,MESH,x,14.21,z,14.06,.37,64)
    ring(m,GOLD,x,14.12,z,15.36,14.69,1.11,64)
    ring(m,SILVER,x,14.65,z,14.44,14.1,.84,64)
    for r in (6.64,8.95,11.19,13.4):
        ring(m,BLACK,x,14.66,z,r+.33,r-.32,.73,48)
    for j in range(32):
        a=tau*j/32
        # Quattro sezioni danno ad ogni aletta un bordo bombato e una piccola torsione.
        rows=[]
        for r,q,d,w in ((4.73,.34,15.88,.18),(7.81,.2,15.64,.27),
                        (11.43,.063,15.32,.37),(14.28,0,14.81,.53)):
            c,s=cos(a+q),sin(a+q)
            rows.append([(x+r*c-u*s,-d+v,z+r*s+u*c)
                         for u,v in ((-w,.56),(-w,-.23),(-w*.54,-.54),
                                     (w*.54,-.54),(w,-.22),(w,.56))][::-1])
        m.loft(GOLD if j%4==0 else SILVER,rows)
    turn(m,BLACK,x,z,[(14.38,4.83),(15.77,5.63),(16.41,5.36)],36)
    ring(m,GOLD,x,16.33,z,5.41,4.78,.74,40)
    turn(m,ENAMEL,x,z,[(16.13,4.8),(16.83,4.74),(17.16,4.32)],36)
    for k,h in enumerate((2.3,4.22,6.6,3.61,2.61)):
        plate(m,CHINA,x+(k-2)*1.23,17.26,z,.61,h,.43,.28,.11)
    for j in range(4):
        a=(j+.5)*pi*.5
        screw(m,x+14.91*cos(a),14.63,z+14.91*sin(a),.73,45+23*j)


def service_card(m):
    # Targhetta appesa ai due occhielli, con punzone a chiave inglese e bordo laccato.
    plate(m,DARK,18,11.67,111,63.8,14.58,1.22,1.1,.34)
    for x in (-9,45):
        disc(m,GOLD,x,11.24,119.16,1.51,1.46,18)
        screw(m,x,12.67,119.16,.85)
    plate(m,LACQUER,18,12.84,111,61.42,12.37,1.34,.87,.38)
    plate(m,PAPER,18,13.68,111,59.86,10.81,.68,.59,.19)
    for x in (-9,45):
        ring(m,GOLD,x,14.07,114.3,1.21,.68,.52,16)
        disc(m,BLACK,x,14.01,114.3,.65,.24,12)
        cord(m,SILVER,.27,[(x,-12.69,119.16),(x,-14.5,118.6),
                          (x,-14.84,116.3),(x,-14.22,114.3)],7)
    plate(m,LACQUER,-.97,14.05,111,.34,8.8,.23)
    plate(m,DARK,-5.7,14.09,110.26,1.34,6.11,.41,.62,angle=-38)
    ring(m,DARK,-7.46,14.24,107.94,1.12,.52,.45,16)
    faceted(m,DARK,14.36,[(-5.4,112),(-5.68,113.21),(-4.68,114.8),(-4.53,113.03),
           (-3.47,112.61),(-2.31,113.71),(-2.21,112.28),(-3.79,111.22)],.39)


def console(m):
    # La battuta in ottone rimane visibile tra la scocca smaltata e il telaio di noce.
    for z in (116,181):
        m.box(OAK,(0,-2.16,z),(247,4.32,12.41),.61,.22)
    plate(m,BLACK,0,2.25,151,143,110,4.5,7.11,1.41,6)
    rounded(m,NUT,0,151,[(2,145,111,7),(4.1,147,111,8),(8,146,110,8),(9.41,143,109,7)],7)
    plate(m,GOLD,0,9.21,151,143.71,109.18,1.96,6.63,.69,7)
    plate(m,DARK,0,9.97,151,142.09,107.56,1.54,6.31,.53,7)
    plate(m,ENAMEL,0,10.12,151,139,105,2.42,5.54,.66,7)
    plate(m,GOLD,-48,11.27,151,32.61,99.21,.89,4.36,.34,6)
    plate(m,TEAL,-48,11.68,151,31.42,98,.87,3.98,.31,6)
    # Cartiglio in smalto scuro e filetti decrescenti ai lati del nome.
    plate(m,GOLD,15,11.78,192,73.2,15.64,1.43,7.63,.5,8)
    plate(m,BLACK,15,12.52,192,71.9,14.32,1.36,6.96,.5,8)
    for s in (-1,1):
        for j in range(-1,2):
            w=8.3-3.98*abs(j)
            plate(m,GOLD,15+s*(33.46-w*.5),13.3,192+2.36*j,w,.72,.54,.31,.16)
        for k in range(17):
            plate(m,DARK,67*s,11.31,119+k*4,2.63,1.67,.67,.81,0,3)
            plate(m,BLACK,67*s,11.62,119+k*4,2.04,1.03,.24,.46,0,2)
        for z in (104,199):
            disc(m,DARK,s*64,11.26,z,1.91,.56,16)
            screw(m,s*64,11.79,z,1.32,19*s)
        x=15+43.5*s
        disc(m,BLACK,x,11.12,192,4.13,1.24)
        knurl(m,GOLD,x,192,12.13,3.63,1.51,23)
        disc(m,DARK,x,13.54,192,2.99,.53)
        turn(m,LACQUER if s>0 else CHINA,x,192,[(13.98,2.54),(14.6,2.51),
             (15.24,2.21),(15.75,1.46),(15.98,.71),(16.01,.31)],28)
        for j in range(-1,2):
            plate(m,GOLD,x+1.81*j,11.46,185,.67,2.21-abs(j)*.81,.48,.28)
    plate(m,GOLD,15,11.42,181,96,.49,.59)
    for k in range(3):
        z=169-18*k
        # Le linguette della slitta trattengono il cartoncino. La spia è a riposo.
        plate(m,BLACK,38,11.52,z,51.47,15.93,1.76,2.02,.58,5)
        plaque(m,32,12.76,z,33.6,12.96)
        for s in (-1,1):
            plate(m,GOLD,32+15.74*s,12.84,z,1.54,12.73,.63,.36,.19)
            screw(m,32+15.74*s,13.11,z,.58,s*33)
        plate(m,GOLD,56.61,12.62,z,13.64,14.63,3.07,1.68,.56,5)
        plate(m,DARK,56.61,14.31,z,12.41,13.01,1.31,1.45,.41,5)
        rounded(m,CHINA,56.61,z,[(14.31,11.41,12.3,1.2),(17.,10.72,11.36,1.34),
                (17.87,10.11,10.81,1.31),(18.22,9.23,9.9,1.04)],5)
        plate(m,DARK,56.61,18.3,z+2,7.23,1.81,.44,.84)
        plate(m,(TEAL,OCHRE,LACQUER)[k],56.61,18.57,z+2,5.94,.97,.31,.46,.12)
        for j in range(k+1):
            plate(m,BLACK,56.61+(j-k*.5)*1.63,18.32,z-1.6,.67,2.16,.37,.31)
    for x in (-27,-18):
        port(m,x,11.24,111,3.23)
        ring(m,GOLD,x,11.79,111,3.79,3.21,.88,24)
    for j in range(-7,8):
        t=.31*j
        plate(m,CHINA,57+6.6*sin(t),11.53,111+6.6*cos(t),.4,1.26 if j%7==0 else .7,
              .48,angle=-degrees(t))
    knurl(m,DARK,57,111,11.,5.46,4.13)
    ring(m,GOLD,57,15.04,111,5.21,4.4,.84,36)
    disc(m,SILVER,57,15.01,111,4.48,.67)
    plate(m,BLACK,58.03,15.71,113,.71,3.46,.24,angle=-27)
    disc(m,DARK,57,15.64,111,1.21,.46,18)


def build(name):
    m=Model()
    console(m)
    service_card(m)
    level(m)
    loudspeaker(m)
    receiver(m)
    headset(m)
    patchbay(m)
    return m.finish(name,125000)


if __name__ == "__main__":
    export_static(__file__,build)
