"""Controluce. Locandina, orari delle due proiezioni e tagliandi superstiti."""
from math import sin, cos, pi, tau
from random import Random
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
sys.path.insert(0,str(Path(__file__).resolve().parent))

from banco_film import (Model, export_static, plate, turn, faceted, marking,
                        NUT, DARK, BLACK, LAMP, ENAMEL, TEAL, PAPER, RED, YELLOW,
                        WINE, LACQUER, FELT, SILVER)


def print_poster(m):
    # Serigrafia a rilievo. Ogni matrice si appoggia sulla carta. I passaggi
    # di colore sono separati da otto decimi verso l'esterno.
    def ink(slot, layer, *points):
        faceted(m,slot,10+layer*.08,points,.44+layer*.08)
    def strip(slot,layer,x,z,w,h,angle=0):
        plate(m,slot,x,9.78+layer*.04,z,w,h,.44+layer*.08,angle=angle)
    def dot(slot,layer,x,z,r,n=32):
        turn(m,slot,x,z,[(9.56,r),(10+layer*.08,r)],n)
    rng=Random(1708)
    strip(BLACK,0,-44,148,136,164)
    for k in range(89):
        x,z=rng.uniform(-110,22),rng.uniform(169,228)
        if z>194 and z<216 and -97<x<11:
            continue
        dot(PAPER,1,x,z,rng.uniform(.13,.41),6)
    # Ultimo quarto d'ora di luce, nubi trasversali e disco del sole.
    ink(FELT,2,(-112,181),(-22,190),(24,187),(24,104),(-112,104))
    ink(WINE,3,(-112,158),(11,183),(24,180),(24,108),(-112,108))
    ink(RED,4,(-112,142),(24,166),(24,108),(-112,108))
    dot(YELLOW,5,-11,156,22.34,92)
    dot(LAMP,6,-11,156,20.72,92)
    for x,z,w in ((-39,180,28),(-72,178,42),(11,169,22),
                  (-29,161,39),(-84,155,42),(4,148,27)):
        ink(PAPER,7,(x-w/2,z-.18),(x+w/2,z+.96),(x+w*.21,z+.14))

    # I tre crinali hanno colori progressivamente più freddi verso riva.
    # Le facce in luce e in ombra sono stampate separatamente.
    skyline=[(-112,149),(-99,143),(-88,145),(-80,138),(-74,143),(-54,126),
             (-42,135),(-36,133),(-23,149),(-10,135),(-2,144),(5,141),
             (19,154),(24,149)]
    ink(WINE,8,(-112,109),*skyline,(24,109))
    for j in (2,4,6,8,10,12):
        x,z=skyline[j]
        a,b=skyline[j-1]
        ink(PAPER,9.3,(a,b),(x,z),(x-.19*(x-a),z-.19*(z-b)-3.5),
            (x-.52*(x-a),z-.52*(z-b)-1.4),(a+1,b-2))
        ink(FELT,9,(x,z),(x+.76,z-6),(x-1,z-14),skyline[j+1])
    ink(FELT,10,(-112,109),(-112,136),(-103,128),(-86,137),(-74,126),(-63,129),
        (-58,126),(-53,129),(-41,118),(-20,134),(-9,125),(10,138),(24,123),(24,109))
    for x,z,w in ((-86,137,13),(-53,129,10),(-20,134,13),(10,138,14)):
        ink(ENAMEL,11,(x,z),(x+w*.18,z-8),(x-w*.1,z-11),(x+w,z-24),(x+w,z-13))
    ink(ENAMEL,12,(-112,101),(-112,116),(-78,124),(-70,118),(-56,123),(-43,115),
        (-33,122),(-14,117),(14,130),(24,129),(24,101))
    strip(TEAL,13,-44,100.25,136,28.5)
    ink(ENAMEL,14,(-112,86),(-112,115),(-56,100),(24,105),(24,86))
    ink(BLACK,15,(-112,85.5),(-112,102),(-37,91),(24,93),(24,85.5))
    for i in range(58):
        z=rng.uniform(90,113)
        x=-11+rng.uniform(-1,1)*(118-z)*.6
        strip(PAPER if i%4==0 else YELLOW,16.3 if i%4==0 else 16,x,z,rng.uniform(.67,7.37),rng.uniform(.24,.57))
    for i in range(56):
        x=rng.uniform(-107,17)
        if abs(x+11)>18:
            strip(TEAL,16,x,rng.uniform(91,109),rng.uniform(2,8),.47)
    # Il faro e la casa del guardiano si stagliano in primo piano.
    ink(BLACK,17,(-112,101),(-112,119),(-96,122),(-81,116),(-68,112),
        (-63,109),(-44,104))
    ink(PAPER,17,(-91,115),(-87,138),(-83,138),(-79,114))
    ink(RED,18,(-85,137),(-83,137),(-79,114),(-85,114))
    strip(BLACK,18,-85,137,12,1.66)
    strip(BLACK,18,-85,140,8,5)
    strip(LAMP,19,-85,140,6.6,3.8)
    ink(BLACK,19,(-91,143),(-85,147),(-79,143))
    strip(BLACK,19,-85,145,1,7)
    for z in range(119,134,5):
        strip(BLACK,19,-86.39,z,1.22,2.4)
    for x in (-89,-86,-83,-81):
        strip(BLACK,20,x,140,.41,5)
    ink(PAPER,20.5,(-81,140),(-45,139),(-45,136),(-81,139))
    strip(BLACK,18,-102,121,18,11)
    ink(BLACK,18,(-112,126),(-103,132),(-97,132),(-91,126))
    for x in range(-109,-93,4):
        strip(LAMP,19,x,122,1.51,2)
    for x,z,w in ((-49,114,11),(0,116,7),(15,116,12)):
        for i in range(w):
            strip(PAPER,18,x+i*1.35-w*.65,z+rng.uniform(1,3),.82,.9)

    # Biplano su scarponi. Una leggera salita diagonale separa le ali dalla
    # linea di cresta. Lo scarto dei due galleggianti indica la virata.
    def point(u,v):
        return (-55+u*.983-v*.185,158+u*.185+v*.983)
    def plane(slot,k,*points):
        ink(slot,21+k,*(point(*p) for p in points))
    def stroke(slot,k,a,b,r):
        x,z=point(*a)
        u,v=point(*b)
        x1,z1=v-z,x-u
        f=r*.5/(x1*x1+z1*z1)**.5
        dx,dz=f*x1,f*z1
        ink(slot,21+k,(x-dx,z-dz),(u-dx,v-dz),(u+dx,v+dz),(x+dx,z+dz))
    for dx,dz in ((5,2),(0,0)):
        for i in (-8,13):
            stroke(BLACK,0,(i-1,-3),(i+dx,-13+dz),1.25)
        stroke(BLACK,0,(-9,-12+dz),(13,-3),.43)
        plane(BLACK,1,(-24+dx,-12+dz),(19+dx,-12+dz),(26+dx,-10+dz),
              (23+dx,-14+dz),(11+dx,-16+dz),(-13+dx,-15+dz))
        stroke(YELLOW,2,(-19+dx,-12.65+dz),(20+dx,-12.65+dz),.83)
    plane(BLACK,3,(-43,5),(-40,16),(-34,16),(-23,7),(24,7),(33,4),(33,-4),
          (17,-7),(-8,-5),(-40,2))
    plane(YELLOW,4,(-42,5),(-39,15),(-34,15),(-23,6),(26,6),(32,4),(32,-3),
          (17,-5),(-8,-3),(-39,3))
    plane(LACQUER,5,(-40,4),(18,1),(32,1),(32,-2),(17,-4),(-8,-2))
    stroke(PAPER,6,(-41,5),(30,1),.87)
    stroke(RED,5,(-39,13),(-32,13),2.13)
    stroke(BLACK,6,(-49,5),(-25,5),2.2)
    stroke(YELLOW,7,(-48,5.46),(-27,5.46),1.)
    plane(BLACK,6,(-13,6),(-6,13),(11,13),(17,6))
    for x in (-7,0,7):
        plane(TEAL,7,(x-2,7),(x,11.76),(x+4,11.76),(x+5,7))
    for i in range(4):
        stroke(BLACK,6,(23+i*1.64,4.24),(23+i*1.64,2),.73)
    for i in (-14,15):
        stroke(BLACK,8,(i,16),(i+6,-3),1.35)
        stroke(BLACK,8,(i+8,16),(i+6,-3),.88)
        stroke(BLACK,8,(i+8,16),(i-11,-3),.42)
    for z in (15,-3):
        plane(BLACK,9,(-27,z),(21,z+2),(32,z+1),(24,z-2),(-17,z-3))
        plane(YELLOW,10,(-25,z),(21,z+1.6),(30,z+1),(23,z-.24),(-16,z-1.6))
        stroke(PAPER,11,(12,z+.47),(24,z+.72),.58)
    plane(BLACK,11,(31,5),(35,4),(38,0),(35,-4),(31,-4))
    stroke(SILVER,12,(36,-11),(34,12),1.02)
    stroke(BLACK,13,(35,-10),(34,11),.78)
    dot(YELLOW,35,*point(35,0),2.44,20)
    dot(LACQUER,36,*point(36,0),1.32,16)


def timetable(m):
    # La piccola cassa degli orari è avvitata a muro indipendentemente
    # dalla locandina. Due coppie di ruote dentate comandano i cartellini.
    plate(m,NUT,74,3.8,151,87,148,7.6,1.66,.47)
    plate(m,DARK,74,8.48,151,84,145,3.04,1.04,.36)
    for z in (175,126):
        plate(m,ENAMEL,66,11.44,z,63,29,4.72,1.32,.63)
        plate(m,SILVER,66,13.21,z,59,25,1.91,.73,.32)
        m.rod(DARK,(36,-14.13,z),(105,-14.13,z),.94,14)
        for x in (46,58,74,86):
            for s in (-1,1):
                plate(m,BLACK,x,14.66,z+s*5.18,11.58,10.18,2.1,.83,.33)
                plate(m,DARK,x+s*5.22,15.78,z,1.09,3.4,.72,.44,.14)
        for s in (-1,1):
            turn(m,LAMP,66,z+s*2.49,[(13.58,.95),(15.92,.98),(16.12,.84)],14)
        turn(m,BLACK,105,z,[(9.83,6.41),(14,6.41),(15.1,5.93)])
        turn(m,SILVER,105,z,[(14.92,5.51),(16.,5.46),(16.76,4.98)])
        turn(m,DARK,105,z,[(16.5,4.16),(19.21,4.12),(19.64,3.47)])
        for k in range(24):
            a=k*tau/24
            turn(m,BLACK,105+4.05*cos(a),z+4.05*sin(a),[(16.42,.34),(19.05,.34)],6)
        plate(m,PAPER,105,19.65,z+1.79,.61,2.67,.24)
    for z in (194,159,111,95):
        plate(m,BLACK,74,10.21,z,78,.69,.7)
    for z in (202,151,103):
        turn(m,BLACK,105,z,[(9.81,3.44),(11,3.44),(11.51,2.86)],24)
        turn(m,YELLOW if z==103 else PAPER,105,z,[(11.22,2.21),(12.32,2.11),(13.17,1.29)],20)
    # Linguette staccabili, ghigliottina e fessura della stampante.
    plate(m,BLACK,74,10.87,88,69,6.8,2.26,.78,.28)
    plate(m,SILVER,74,12.12,88,63,1.39,.58,.47)
    for i in range(4):
        x=54+i*13
        plate(m,PAPER,x,12.41,81,12.92,14,.62)
        plate(m,LACQUER,x,12.76,84.22,11.14,1.65,.24)
        marking(m,x,12.78,81.21,9.96)
        for j in range(7):
            plate(m,DARK,x+(j-3)*1.71,12.81,78.37,.68,.24,.21)
        for j in range(9):
            plate(m,BLACK,x+(j-4)*1.11,12.8,76.26,.22+.39*(j%3==0),1.83,.19)


def build(name):
    m=Model()
    # Staffe e riflettore del cassonetto. I quattro lembi non condividono
    # le viti della meccanica degli orari.
    plate(m,BLACK,-44,3.43,148,142,171,6.86,1.7,.64)
    plate(m,SILVER,-44,6.81,148,140,168,2.12,.86,.37)
    plate(m,PAPER,-44,8.62,148,138,166,2.02,.37,.11)
    for s in (-1,1):
        plate(m,DARK,-44+s*70,8,148,2.63,171,5.31,.41,.19)
    for z in (64.,232.):
        plate(m,DARK,-44,9,z,142,3,7,.54,.32)
    for x in (-100,12):
        m.box(DARK,(x,-12,235.34),(4,24,3.72),.58,.22)
    m.box(DARK,(-44,-22,235.),(145,10,5.14),.88,.41)
    m.box(LAMP,(-44,-22,232.29),(141,7,1),.42,.21)
    print_poster(m)
    timetable(m)
    return m.finish(name,65000)


if __name__ == "__main__":
    export_static(__file__,build)
