"""Moviola da banco. Piatti forati, trascinamento a rulli e giuntatrice."""
from math import cos, sin, tau, atan2, degrees, acos
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
sys.path.insert(0,str(Path(__file__).resolve().parent))

from banco_film import (Model, export_static, plate, turn, ring, frame, lining, screw,
                        plaque, star, NUT, OAK, GOLD, DARK, BLACK, LAMP, ENAMEL, FELT,
                        PAPER, RED, YELLOW, SILVER, LACQUER)


def reel(m,cx,phase,fill):
    # Le flange trattengono il film fra le due facce. Le razze rastremate
    # lasciano luce fra il nastro e l'anello esterno sul lato di mandata.
    z = 156.
    turn(m,DARK,cx,z,[(7,14.4),(12,14.4),(13.5,12),(18,8),(36,7)],36)
    ring(m,BLACK,cx,12,z,15.4,14,2)
    turn(m,BLACK,cx,z,[(19,fill-.3),(19.31,fill),(25.03,fill),(25.36,fill-.32)],80)
    for k in range(6):
        r = fill-.71-k*1.29
        ring(m,DARK,cx,25.39,z,r,r-.15,.19,64)
    for d in (18.7,25.8):
        ring(m,SILVER,cx,d,z,34.4,29.,.82,84)
        ring(m,SILVER,cx,d,z,8.7,2.1,1.08,48)
        ring(m,GOLD,cx,d+.37,z,33.92,33.05,.27,84)
        ring(m,DARK,cx,d+.41,z,30.29,30.02,.16,84)
        for k in range(6):
            a = k*tau/6+phase
            def polar(r,t,h):
                return cx+r*cos(a+t),-d-h,z+r*sin(a+t)
            # Ogni razza si allarga dolcemente all'attacco degli anelli.
            side = [(7.6,.462),(8.2,.39),(9.8,.29),(14.6,.18),
                    (23,.122),(26.3,.14),(28.4,.21),(29.2,.318)]
            loop = [(r,-t) for r,t in side]+[(29.17,t) for t in (-.17,0,.17)]+side[::-1]
            m.loft(SILVER,[[polar(r,t,h) for r,t in loop] for h in (-.39,.39)],False)
            if d>20:
                q = polar(31.67,0,.4)
                screw(m,q[0],-q[1],q[2],.87,k*31)
                m.rod(GOLD,polar(11,0,.4),polar(27,0,.4),.41,8)
                for i in range(-2,3):
                    x,y,u=polar(31.81,.53+i*.055,.43)
                    disc = .28 if i else .54
                    turn(m,DARK,x,u,[(-y-.06,disc),(-y+.08,disc)],8)
    turn(m,GOLD,cx,z,[(26.32,8.6),(27.1,8.61),(27.82,7.86),(28.1,6.1)],48)
    turn(m,DARK,cx,z,[(28.,5.8),(31.61,5.6),(32.,4.7)],24)
    plate(m,GOLD,cx,32.4,z,7.48,2.68,1.7,1.21,.38,4,angle=28)


def splicer(m):
    # L'incudine poggia sulla mensola a 108. I due perni laterali
    # guidano il nastro, il braccio ruota sul perno in fondo alla piastra.
    m.box(DARK,(0,-29,110),(72,39,4),2.27,.64)
    m.box(ENAMEL,(0,-29,116),(69,37,9),3.7,1.08)
    m.box(SILVER,(0,-29,121),(68,36,1.52),2.65,.42)
    for s in (-1,1):
        turn(m,DARK,s*43,131,[(7,4.6),(20,4.6),(22,5.1),(26,5.1),(27,6.4),(28,6.4)])
        turn(m,GOLD,s*43,131,[(28,4.8),(28.5,4.8),(29.2,3.98)])
        screw(m,s*43,29.24,131,.91,s*31)
        m.box(DARK,(s*24,-28,123.51),(16,17,4.1),1.2,.46)
        m.box(GOLD,(s*24,-28,126.6),(11,6,3),1.2,.46)
        for x in range(3,29,3):
            m.box(BLACK,(s*x,-45,121.8),(.24,4.6 if x%2 else 2.8,.19))
        for x in (11,26):
            turn(m,GOLD,s*x,116,[(47.3,2.61),(49,2.61),(49.55,2.1)])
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
    turn(m,GOLD,-8,129,[(37,3.4),(38.2,3.4),(38.8,2.1)])
    plate(m,GOLD,10,32,144,48,5,4,2.3,.74,4,angle=39.8)
    plate(m,LACQUER,33,32,163,25,8,7.2,3.81,1.24,5,angle=39.8)
    for k in range(4):
        plate(m,DARK,31.+k*2.7,35.63,161.3+k*2.25,.78,5,.24,.31,angle=39.8)


def build(name):
    m=Model()
    # La console ha i fianchi curvi, con parti tornite dietro il vetro
    # e tre cassetti di ricambi sotto il banco.
    plate(m,NUT,0,3.5,160,262,137,7,30,1.48,10)
    plate(m,FELT,0,6.55,160,255,130,1.31,26,.42,9)
    frame(m,NUT,0,160,262,137,30,[(0,1.4),(0,49),(.7,51.3),(2,52.6),
          (2.5,52.6),(3.1,51.6),(4,51.6),(4.5,52.6),(6,52.6),(7,51),
          (7,6),(6,1.4)],8)
    lining(m,GOLD,0,160,254,129,26,52.91,1.54)
    lining(m,OAK,0,160,248,123,23,48.31,1.72)
    m.box(LAMP,(0,-41,220.66),(199,6,2.33),2.6,.51)
    for s in (-1,1):
        for z in (131,160,189):
            screw(m,s*126.7,52.9,z,1.13,s*39)
        star(m,72*s,7.6,203,5.88)
    # Il banco sporge di sei centimetri sotto le bobine.
    m.box(NUT,(0,-29.,90.5),(240,58,30.6),13.1,2.71,8)
    m.box(OAK,(0,-29.,106),(246,58,4),14.7,.76,8)
    m.box(GOLD,(0,-29.,104.1),(244,57.8,1.28),14.3,.42,8)
    for x in (-71,0,71):
        plate(m,DARK,x,57.95,89,69,21.5,1.7,3.42,.51)
        plate(m,OAK,x,58.8,89,67.1,19.5,1.61,3,.41)
        plaque(m,x,60.65,92,55,10)
        plate(m,GOLD,x,60.42,83.5,22,3.46,2.58,1.61,.62,4)
        for s in (-1,1):
            screw(m,x+s*9,61.59,83.5,.71)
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
    return m.finish(name,50000)


if __name__ == "__main__":
    export_static(__file__,build)
