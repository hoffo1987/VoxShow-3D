"""Moviola da banco. Piatti forati, trascinamento a rulli e giuntatrice."""
from math import cos, sin, tau, atan2, degrees, acos
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
sys.path.insert(0,str(Path(__file__).resolve().parent))

from banco_film import (Model, export_static, plate, turn, ring, disc, screw, grip,
                        plaque, marking, NUT, OAK, DARK, BLACK, LAMP, ENAMEL, FELT,
                        PAPER, RED, YELLOW, SILVER, TEAL)


def flange(m,cx,phase,d):
    # Sei settori con fori passanti. Il bordo di ciascun foro ha due
    # smussi da due millimetri. I lati radiali combaciano senza fessure.
    arc=tau/12
    for j in range(6):
        angle=phase+tau*j/6
        corners=[]
        for i in range(4):
            for k in range(9):
                f=k/9
                r,t=((33.,2*f-1),(33.-26*f,1),(7.,1-2*f),(7.+26*f,-1))[i]
                corners.append((r*cos(t*arc),r*sin(t*arc)))
        def loop(offset,radius=0):
            points=[]
            for x,z in corners:
                if radius:
                    t=atan2(z,x-20)
                    x,z = 20+radius*cos(t),radius*sin(t)
                points.append((cx+x*cos(angle)-z*sin(angle),-d-offset,
                               156+x*sin(angle)+z*cos(angle)))
            return points
        m.loft(SILVER,[loop(-.57),loop(.57),loop(.57,8.94),
                       loop(.34,8.71),loop(-.34,8.71),loop(-.57,8.94)],False,closed=True)
    ring(m,SILVER,cx,d,156,34.4,32.73,1.73,72)
    ring(m,DARK,cx,d+.87,156,33.96,33.56,.12,72)


def reel(m,cx,phase,fill):
    z=156
    turn(m,DARK,cx,z,[(7,14.4),(12,14.4),(13.5,12),(18,8),(26,7)],36)
    ring(m,BLACK,cx,12,z,15.4,14,2)
    turn(m,BLACK,cx,z,[(19,fill-.3),(19.31,fill),(25.03,fill),(25.36,fill-.32)],72)
    for k in range(5):
        r=fill-.71-k*1.35
        ring(m,DARK,cx,25.39,z,r,r-.18,.19,48)
    for d in (18.7,25.8):
        flange(m,cx,phase,d)
    turn(m,ENAMEL,cx,z,[(25.1,8.6),(27.1,8.61),(27.82,7.86),(28.1,6.1)],36)
    turn(m,SILVER,cx,z,[(28.,5.8),(31.61,5.6),(32.,4.7)],24)
    if cx<0:
        disc(m,DARK,cx,31.7,z,3.8,2.1,8)
        disc(m,SILVER,cx,33.6,z,2.43,.87)
        plate(m,BLACK,cx,34.5,z,3,.6,.18,angle=28)
    else:
        # Manovella, perno passante e impugnatura libera in noce tornito.
        plate(m,SILVER,cx+8,33,z-9,32,8,2.68,3.9,.86,6,angle=-48.36)
        disc(m,BLACK,cx,34.18,z,3.26,1.3,6)
        screw(m,cx,35.52,z,1.63)
        turn(m,DARK,cx+16,z-18,[(34.,3.4),(36.,3.4),(37.,2.08),(51.,2.08)])
        turn(m,NUT,cx+16,z-18,[(36.89,2.54),(37.7,3.35),(48.1,3.71),(50.66,3.41),(51.62,2.48)])
        screw(m,cx+16,51.57,z-18,1.28)


def splicer(m):
    # L'incudine poggia sulla mensola a 108. I due perni laterali
    # guidano il nastro, il braccio ruota sul perno in fondo alla piastra.
    m.box(DARK,(0,-29,110),(72,39,4),2.27,.64)
    m.box(ENAMEL,(0,-29,116),(69,37,9),3.7,1.08)
    m.box(SILVER,(0,-29,121),(68,36,1.52),2.65,.42)
    for s in (-1,1):
        turn(m,DARK,s*43,131,[(7,4.6),(20,4.6),(22,5.1),(26,5.1),(27,6.4),(28,6.4)])
        turn(m,SILVER,s*43,131,[(28,4.8),(28.5,4.8),(29.2,3.98)])
        screw(m,s*43,29.24,131,.91,s*31)
        m.box(DARK,(s*24,-28,123.51),(16,17,4.1),1.2,.46)
        m.box(SILVER,(s*24,-28,126.6),(11,6,3),1.2,.46)
        for x in range(3,29,3):
            m.box(BLACK,(s*x,-45,121.8),(.24,4.6 if x%2 else 2.8,.19))
        for x in (11,26):
            turn(m,SILVER,s*x,116,[(47.3,2.61),(49,2.61),(49.55,2.1)])
            screw(m,s*x,49.57,116,.98,x)
    plate(m,BLACK,0,47.51,116,14.37,5.71,.66,1.26)
    for j in range(4):
        plate(m,LAMP if j<2 else RED,3*j-4.5,47.91,116,1.58,2.76,.22,.33)
    # Piste ottiche e fori di avanzamento. Il nastro esce dalla seconda
    # guida di taglio esattamente sul rullo di richiamo.
    plate(m,BLACK,0,24,128.,86,6.32,.44)
    for i in range(-20,21):
        for z in (125.9,130.1):
            plate(m,PAPER,i*2.,24.26,z,1.08,.83,.14,.16,0,1)
        if i%3==0:
            plate(m,RED if i%2 else YELLOW,i*2.,24.31,128,4.53,2.64,.22)
    for s in (-1,1):
        m.box(SILVER,(s*8,-29,127.5),(7.7,9,12.41),1.23,.54)
        screw(m,8*s,33.52,129,1.65)
    turn(m,DARK,-8,129,[(32,5.4),(36,5.4),(37,4.88)])
    turn(m,SILVER,-8,129,[(37,3.4),(38.2,3.4),(38.8,2.1)])
    plate(m,SILVER,10,32,144,48,5,4,2.3,.74,4,angle=39.8)
    plate(m,RED,33,32,163,25,8,7.2,3.81,1.24,5,angle=39.8)
    for k in range(4):
        plate(m,BLACK,31.+k*2.7,35.63,161.3+k*2.25,.78,5,.24,.31,angle=39.8)


def counter(m):
    # Contafotogrammi ed arresto meccanico, fra le due bobine.
    plate(m,DARK,0,9.3,174,64,18,8,2.86,.94)
    plate(m,TEAL,0,13.4,174,63,17,3.46,2.3,.8)
    plate(m,BLACK,0,15.21,174,39,12,1.27,1.04,.36)
    for i,mask in enumerate(("abcdef","bc","abged","abcdefg")):
        x=(i-1.5)*8.55
        for code,u,v,w,h in (("a",0,4,4.2,.69),("b",2.4,2,.69,3.36),
                              ("c",2.4,-2,.69,3.36),("d",0,-4,4.2,.69),
                              ("e",-2.4,-2,.69,3.36),("f",-2.4,2,.69,3.36),
                              ("g",0,0,4.2,.69)):
            plate(m,LAMP if code in mask else DARK,x+u,15.92,174+v,w,h,.28)
    for x in (-25,25):
        turn(m,SILVER,x,174,[(15.,5.4),(16.,5.4),(16.5,4.5)])
        turn(m,DARK,x,174,[(16.3,4.43),(20.2,4.43),(20.76,3.98)])
        for k in range(18):
            a=k*tau/18
            disc(m,BLACK,x+4.41*cos(a),16.7,174+4.41*sin(a),.31,3.11,7)
        plate(m,PAPER,x,20.8,176,.51,3.16,.22)


def cans(m,x,z,count):
    # Scatole di latta, coperchi ribattuti e cartellini scritti sul bordo.
    for j in range(count):
        u=x+(1.71 if j%2 else 0)
        h=z+j*6.79
        slot=(SILVER,ENAMEL,SILVER,DARK)[j%4]
        m.rod(slot,(u,-33,h),(u,-33,h+6.01),17.6,36)
        m.rod(DARK,(u,-33,h+.2),(u,-33,h+.84),17.8,36)
        m.rod(slot,(u,-33,h+5.33),(u,-33,h+6.8),18.1,36)
        plate(m,PAPER,u,50.35,h+3.03,11.3,3.78,1.47,.31)
        marking(m,u,51.12,h+2.94,8)
        if j==count-1:
            for r in (9,12,14.1):
                m.collar(DARK,(u,-33,h+6.8),(0,0,1),r,r-.33,.21,32)
            m.box(PAPER,(u,-33,h+6.87),(11,6,.22),rotation=(0,0,17))


def bench(m):
    m.box(NUT,(0,-32,104.66),(270,64,6.68),2.6,.94)
    m.box(FELT,(0,-31,108.12),(132,56,.42),1.89,.1)
    m.box(BLACK,(0,-30,86.22),(249,57,31),1.13,.42)
    for x in (-71,0,71):
        plate(m,ENAMEL,x,58.8,86.9,70.2,27.7,1.7,.73,.32)
        plaque(m,x,60.65,92,55,10)
        grip(m,x,59.57,80.34,21)
    for x in (-93,93):
        m.box(BLACK,(x,-28,5.23),(64,52,10.46),1.42,.51)
        m.box(NUT,(x,-28,41),(72,56,68),1.37,.64)
        plate(m,DARK,x,55.57,40,67,61,1.32,.68)
        for k in range(3):
            z=20+k*20
            plate(m,ENAMEL if x<0 else OAK,x,57,z,65.2,19.41,3.94,.97,.24)
            grip(m,x+3,58.9,z,20)
            plaque(m,x-22,60.12,z,15,5.41)
            marking(m,x-22,60.16,z,11)
            disc(m,DARK,x+25,58.8,z,1.46,1.)
            screw(m,x+25,59.72,z,.75)
    m.rod(SILVER,(-65,-22,27),(65,-22,27),2.11,16)
    m.rod(BLACK,(-40,-22,27),(40,-22,27),2.76,16)
    for s in (-1,1):
        m.box(NUT,(116.5*s,-30,85.55),(20,58,31.54),1.21,.39)
        for k in range(6):
            plate(m,DARK,116.5*s,59,80.2+k*2.24,14.41,1.21,.58,.54,0,2)


def tools(m):
    # A destra del taglierino, rulli di nastro con anima di cartone e
    # tappetino quadrettato per allineare le due metà della giunta.
    for k in range(6):
        x=37+5*k
        for s in (-1,1):
            m.box(ENAMEL,(x*s,-30,108.36),(.21,48,.21))
            m.box(ENAMEL,(50*s,-6-5*k,108.37),(27,.21,.23))
            m.box(ENAMEL,(50*s,-34-5*k,108.37),(27,.21,.23))
    for k in range(3):
        h=110.83+k*4.86
        m.collar(PAPER if k!=1 else RED,(53,-45,h),(0,0,1),9-.95*k,4.76,4.91,36)
        m.collar(OAK,(53,-45,h),(0,0,1),4.84,4.31,5.,24)
    # Matite grasse e pennelli nel bicchiere d'alluminio.
    m.rod(DARK,(119,-46,108),(119,-46,109.3),7.14,24)
    m.collar(SILVER,(119,-46,116.3),(0,0,1),6.8,6.24,14.4,28)
    for k in range(6):
        a,b=cos(k*tau/6),sin(k*tau/6)
        top=136.+4*cos(2.6*k)
        m.tube((NUT,TEAL,YELLOW,DARK,RED,OAK)[k],[(119+a,-46+b,109,.93),
               (119+6.84*a,-46+6.84*b,top,.93)],8)
        m.tube(PAPER,[(119+6.82*a,-46+6.82*b,top-.12,.94),
                       (119+7.61*a,-46+7.61*b,top+3,.22)],8)
    # La lente è sostenuta da tre griffe sopra lo spezzone di prova.
    for i in range(-5,6):
        m.box(BLACK,(-52+i*2.7,-45,108.63),(2.69,4.73,.42))
        m.box(TEAL,(-52+i*2.7,-45,108.85),(2.3,3.54,.12))
        for s in (-1,1):
            m.box(PAPER,(-52+i*2.7,-45+s*2.06,108.87),(1.2,.36,.15))
    for k in range(3):
        x,y=5*cos(k*tau/3),5*sin(k*tau/3)
        m.rod(SILVER,(-52+1.5*x,-45+1.5*y,108.9),(-52+x,-45+y,117),.76)
    m.collar(DARK,(-52,-45,109.57),(0,0,1),8.43,6.91,1.98,24)
    m.collar(DARK,(-52,-45,117.47),(0,0,1),6.7,4.62,3.3,36)
    m.rod(TEAL,(-52,-45,118.1),(-52,-45,119),4.81,24)
    for k in range(21):
        a=k*tau/21
        x,y=-52+6.72*cos(a),-45+6.72*sin(a)
        m.rod(SILVER,(x,y,116.36),(x,y,118.71),.21,6)


def build(name):
    m=Model()
    bench(m)
    plate(m,BLACK,0,1.5,168,254,123,3)
    for k in range(-13,14):
        plate(m,OAK if k%4==0 else NUT,k*9.39,3.89,168,9.15,123,2.71,.32,0,2)
    plate(m,DARK,0,6.2,203,137,19.8,2.01,.71,.3)
    # Carter dei due motori sullo stesso traverso.
    plate(m,ENAMEL,0,6.35,149,238,63,2.81,5.62,.76,6)
    for s in (-1,1):
        plate(m,DARK,79*s,8,154,53,56,2,4.41,.63,6)
    counter(m)
    cans(m,-95,108,2)
    cans(m,95,108,1)
    m.box(BLACK,(0,-10,224),(247,19,6),.82,.38)
    m.box(LAMP,(0,-14,220.91),(241,7,.98),.67,.21)
    reel(m,-79,.25,17.)
    reel(m,79,.62,28.5)
    for s,r in ((-1,17.),(1,28.5)):
        # Piano tangente alla bobina e al rullo inferiore.
        theta = atan2(-25,36)+acos((r+5.1)/(36**2+25**2)**.5)
        nx,nz = cos(theta),sin(theta)
        x,z = s*(79-r*nx),156+r*nz
        u,v = s*(43+5.1*nx),131-5.1*nz
        length = ((x-u)**2+(z-v)**2)**.5
        plate(m,BLACK,(u+x)*.5,22.,(z+v)*.5,length,1.21,5.8,
              .41,0,2,degrees(atan2(z-v,x-u)))
    splicer(m)
    tools(m)
    return m.finish(name,65000)


if __name__ == "__main__":
    export_static(__file__,build)
