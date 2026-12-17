"""Portamanifesti del cinema. Il traghetto al sorgere del sole e orari su tavolette."""
from math import sin, cos, pi, tau
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
sys.path.insert(0,str(Path(__file__).resolve().parent))

from banco_film import (Model, export_static, plate, turn, ring, frame, lining, screw,
                        faceted, star, NUT, OAK, GOLD, DARK, BLACK, LAMP, ENAMEL, TEAL,
                        PAPER, RED, YELLOW, CHINA, LACQUER)


def print_poster(m):
    # Ogni matrice in rilievo parte dalla carta. I fronti successivi
    # avanzano di otto decimi per evitare sovrapposizioni sullo schermo.
    def ink(slot, layer, *points):
        faceted(m,slot,10+layer*.08,points,.44+layer*.08)
    def strip(slot,layer,x,z,w,h,angle=0):
        plate(m,slot,x,9.78+layer*.04,z,w,h,.44+layer*.08,angle=angle)
    def dot(slot,layer,x,z,r,n=24):
        turn(m,slot,x,z,[(9.56,r),(10+layer*.08,r)],n)

    # Sole all'alba e lame di luce dai margini del manifesto.
    strip(RED,0,-44,139,116,102)
    edge = [(-102,144),(-102,156),(-102,171),(-102,190),(-84,190),
            (-68,190),(-54,190),(-42,190),(-30,190),(-13,190),(4,190),
            (14,190),(14,173),(14,153),(14,145)]
    for i,(a,b) in enumerate(zip(edge,edge[1:])):
        ink(YELLOW if i%2 else LACQUER,1,(-44,144),a,b)
    dot(PAPER,2,-44,144,36.8,96)
    dot(LAMP,3,-44,144,33.7,96)
    for x,z,w in ((-79,170,29),(-87,172,26),(-2,164,29),(-3,166,19),
                  (-60,163,14),(-54,160,20)):
        strip(RED,4,x,z,w,.87)
    for x,z,w in ((-47,175,8),(-34,181,5.9),(-26,173,3.8)):
        for s in (-1,1):
            ink(BLACK,5,(x,z-.96),(x+s*w*.42,z+.91),(x+s*w,z+2.55),
                (x+s*w*.43,z+2.11),(x,z+.63))
    # Promontori, case in collina, faro a fasce con lanterna sporgente.
    ink(ENAMEL,6,(-102,122),(-102,152),(-93,155),(-66,132),(-40,122))
    ink(TEAL,6,(-18,122),(14,146),(14,122))
    for k in range(7):
        x,z = -99+4.8*k,141-2.21*k
        strip(PAPER,7,x,z,4.14,6.)
        ink(RED,8,(x-2.2,z+3),(x+2.2,z+3),(x+1,z+5.33))
        strip(BLACK,9,x-.43,z+.45,1.08,1.66)
    for k in range(7):
        z=129+4*k
        a,b = 5-k*.4,4.6-k*.4
        ink(PAPER if k%2 else RED,8,(6-a,z),(6+a,z),(6+b,z+4),(6-b,z+4))
    strip(BLACK,9,6,157,8.5,1.4)
    strip(BLACK,9,6,160,5.91,5)
    strip(PAPER,10,6,160,3.4,3.36)
    ink(BLACK,11,(2,162),(10,162),(6,165))
    ink(PAPER,10,(4,159.6),(-21,157),(-21,162),(4,160.4))

    # Mare a due inchiostri, solcato dai riflessi dell'alba.
    strip(TEAL,10,-44,106,116,36)
    ink(ENAMEL,11,(-102,88),(-102,109),(-62,102),(14,118),(14,88))
    for j in range(8):
        x = -24+sin(j*3.1)*12
        z = 90+4*j
        strip(YELLOW,12,x,z,17+11*sin(j*2.35),1.21)
        strip(TEAL,12,-73+6*cos(1.43*j),z+1,19+8*cos(j*1.72),1.08)

    # Prua di tre quarti. Le due fiancate hanno punti di fuga distinti.
    ink(BLACK,13,(-91,130),(-23,137),(-6,128),(-19,104),(-65,110),(-83,116))
    ink(RED,14,(-23,137),(-6,128),(-19,104),(-23,107))
    ink(LACQUER,15,(-87,122),(-23,114),(-22,107),(-82,117))
    ink(PAPER,16,(-91,130),(-23,137),(-23,135),(-90,128))
    ink(PAPER,16,(-23,137),(-6,128),(-7,126),(-23,135))
    for k in range(10):
        dot(PAPER,16,-81+k*5.96,125.3+k*.46,1.06,12)
    for u,v in ((-14,126),(-18,128)):
        dot(BLACK,16,u,v,1.2,12)
    # Tre ponti a scalare, finestrini, fumaioli e bandiere.
    for j in range(3):
        a,b = -83+j*9,-28-j*5
        floor=132.+j*7.7
        ink(PAPER,17+j*2,(a,floor-1),(b,floor+4),(b,floor+12),(a,floor+6))
        n = 9-2*j
        for k in range(n):
            x = a+(b-a)*(k+.5)/n
            strip(BLACK,18+j*2,x,floor+2.52+5.3*(k+.5)/n,3.49,3.47)
        ink(RED,24,(a-1,floor+6),(b+1,floor+12),(b+1,floor+13),(a-1,floor+7))
    for x,z in ((-59,154),(-48,156)):
        strip(BLACK,25,x,z+5,6.11,12,-7)
        strip(RED,26,x-.32,z+7,6.23,3.48,-7)
    for x,z,low in ((-33,164,143),(-75,153,131)):
        strip(BLACK,25,x,(z+low)/2,.81,z-low)
        ink(RED,26,(x,z),(x-9,z-2.74),(x,z-5))
    # Lingue di schiuma ritagliate ai due lati della prua.
    for x,z,w in ((-72,111,25),(-78,107,39),(-58,105,24),(-38,104,30),(-8,105,32),
                  (-14,101,22.),(-33,100,14),(-60,98,28)):
        ink(PAPER,27,(x-w/2,z-.38),(x+w/2,z),(x+w*.15,z+1.52),(x-w*.25,z+.79))


def timetable(m):
    # Profilo mosso dell'orologio. I quattro tamburi hanno l'asse
    # in comune. Le palette coprono il perno tranne alle due estremità.
    plate(m,ENAMEL,66,8,150,78,147,4,19,.74,8)
    lining(m,GOLD,66,150,74,143,17,10.36)
    for s in (-1,1):
        star(m,66+s*28,10.41,202,4.1)
    for z in (175,126):
        plate(m,NUT,66,11.44,z,63,29,4.72,4.22,.63)
        lining(m,GOLD,66,z,61,27,3.47,14.01)
        m.rod(GOLD,(36,-14.13,z),(96,-14.13,z),.94,14)
        for k,x in enumerate((46,58,74,86)):
            for s in (-1,1):
                plate(m,BLACK,x,14.66,z+s*5.18,11.58,10.18,2.1,1.37,.38)
            for s in (-1,1):
                plate(m,DARK,x+s*5.22,15.78,z,1.09,3.4,.72,.44,.14)
        for s in (-1,1):
            turn(m,LAMP,66,z+s*2.49,[(13.58,.95),(15.92,.98),(16.12,.84)],14)
        for x in (34.,98.):
            turn(m,GOLD,x,z,[(9.8,3.2),(12.8,3.3),(14.6,2.41)])
            screw(m,x,14.64,z,.92,32)
    for k in range(11):
        x=66+(k-5)*4.81
        h=3+9*sin(k*1.31)**2
        plate(m,GOLD,x,10.35,89,1.21,h,.94,.55,.16)


def build(name):
    m=Model()
    plate(m,NUT,0,3.32,149,232,174,6.64,15,1.12,8)
    plate(m,BLACK,0,6.51,149,222,166,1.14,11,.46,8)
    frame(m,OAK,0,149,232,174,15,[(0,1.6),(0,14),(.7,15.6),(1.6,16.3),
          (2.9,16.3),(3.8,15.35),(4.5,14.2),(5,14.2),(6,15.6),(7,15.6),
          (8,14),(8,6),(7,1.6)],8)
    lining(m,GOLD,0,149,228,170,13,16.69,1.14)
    # Chiusure a vite e filetti sulle due teste della cassa.
    for s in (-1,1):
        for z in (99,149,199):
            plate(m,GOLD,s*112,16.61,z,7.92,16,1.67,2.1,.51)
            for q in (-1,1):
                screw(m,s*112,17.41,z+q*4.9,.97,q*24)
        for k in range(3):
            m.box(GOLD,(s*115.86,-4.32-k*3.28,149),(.76,1.56,133-k*14),.32,.1)

    plate(m,GOLD,-44,7.64,149,125,155,2.3,5.41,.63,6)
    plate(m,PAPER,-44,8.83,149,122,152,1.71,4,.32,6)
    plate(m,BLACK,-44,9.65,205,116,29,.61,1.64,.18)
    plate(m,BLACK,-44,9.65,81,116,12,.61,1.64,.18)
    for s in (-1,1):
        plate(m,LAMP,-44+s*60.11,10.,149,1.49,141,.81,.68,.21)
    print_poster(m)
    timetable(m)
    return m.finish(name,50000)


if __name__ == "__main__":
    export_static(__file__,build)
