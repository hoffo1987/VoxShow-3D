"""Vetrina dei rumoristi. Scarpe da scena chiodate, ghiaia e serratura a leva."""
from math import cos, sin, tau, copysign, radians
from random import Random
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
sys.path.insert(0,str(Path(__file__).resolve().parent))

from banco_film import (Model, export_static, plate, turn, ring, frame, lining, screw,
                        plaque, star, NUT, OAK, GOLD, DARK, BLACK, LAMP, ENAMEL, WINE,
                        PAPER, RED, YELLOW, SILVER)


def boot(m,x,s):
    start = len(m.vertices)
    floor = 115
    def shape(material,sections):
        rings=[]
        for z,depth,half,length in sections:
            loop=[]
            for j in range(32):
                t = j*tau/32
                u,v = cos(t),sin(t)
                toe = max(0,-v)
                w = half*copysign(abs(u)**.68,u)*(1+.22*toe)
                loop.append((w+s*toe*.97,-depth+length*copysign(abs(v)**.71,v),z))
            rings.append(loop)
        m.loft(material,rings)

    # La piastra batte sul ponte insieme alla punta. Il guardolo
    # risale alla caviglia con una doppia cucitura sul bordo posteriore.
    m.box(DARK,(0,-15,1.35),(13,15,2.7),2.1,.37)
    m.box(GOLD,(0,-15,.36),(13.6,15.3,.72),2.28,.21)
    m.box(BLACK,(s*.8,-35,1.34),(14.6,14,2.68),4.6,.64)
    shape(BLACK,[(2.44,25,7.44,18.48),(2.67,25,8.29,18.94),(4.5,25,8.43,19.5)])
    shape(OAK,[(4.46,25,8.38,19.44),(5.3,25,8.43,19.47),(5.56,25,8.13,19.18)])
    shape(NUT,[(5.49,25,7.79,18.86),(6.1,25,8.15,19.02),
               (8.5,25,8.28,18.36),(11.3,24,7.88,17),(12.48,22,7.53,14.61),
               (13.5,19,7.36,11.56),(16.4,17.1,7.28,9.78),(20.3,16,6.94,8.93),
               (26,15.9,7.31,9.51),(30,16,7.82,9.97),(30.75,16,7.51,9.55),
               (30.82,16,6.86,8.9),(29.98,16,6.65,8.69),(17,16,6.11,7.73)])
    shape(BLACK,[(17.1,16,6.1,7.72),(22,16,6.53,8.15)])
    shape(RED,[(27.8,16,7.69,9.91),(29.84,16,7.98,10.05)])
    for k in range(5):
        h = 14.6+k*2.83
        d = (28.8,26.4,25.25,25.13,25.48)[k]
        for j in (-1,1):
            ring(m,GOLD,j*4,d-1,h,.91,.58,.64,10)
            m.tube(PAPER,[(4*j,d*-1+.79,h,.32),(0,-d-.63,h+.92,.32),
                          (-4*j,-d+1.23,h+1.62,.32)],6)
    for j in range(-9,10):
        a,b = j*.116,j*.116+.057
        m.rod(OAK,(s+.1+7.82*sin(a),-34.-6.9*cos(a),11.74-1.42*cos(a)),
              (s+.1+7.82*sin(b),-34.-6.9*cos(b),11.74-1.42*cos(b)),.21,6)
    # Ogni scarpa ruota intorno alla sua suola.
    a = radians(16*s+9)
    for v in m.vertices[start:]:
        u,w = v.x,v.y+25
        v.x = x+u*cos(a)-w*sin(a)
        v.y = -26+u*sin(a)+w*cos(a)
        v.z += floor


def gravel(m):
    m.box(OAK,(0,-25,116.7),(68,36,3.4),3.7,.54)
    for s in (-1,1):
        m.box(NUT,(32.71*s,-25,121.3),(2.56,35.6,8),.76,.27)
        m.box(NUT,(0,-25+16.8*s,121.3),(63.4,2.4,8),.76,.27)
        m.box(GOLD,(0,-25+16.8*s,125.35),(65.8,2.72,.47),.76,.13)
    # Ciottoli irregolari, appoggiati sul fondo.
    rng=Random(6036)
    for row in range(6):
        for i in range(12):
            cx = (i-5.5)*5.1+rng.uniform(-.72,.72)
            depth = -25+(row-2.5)*5+rng.uniform(-.33,.33)
            radius = rng.uniform(2.42,3.54)
            top = 7+rng.uniform(0,3.24)+2.4*(1-abs(cx)/32)
            sections=[]
            for height,scale in ((0,.45),(.61,1.),(.86,.82),(1.,.34)):
                sections.append([(cx+radius*scale*cos(t)*rng.uniform(.8,1.18),
                                  depth+radius*scale*sin(t)*rng.uniform(.8,1.18),
                                  118.34+top*height) for t in (tau*j/7 for j in range(7))])
            m.loft(rng.choice((DARK,BLACK,PAPER,NUT,OAK,RED)),sections,False)
    # Paletta da scena con rinforzo sul manico.
    m.box(SILVER,(-17,-27,128),(17,13,1.6),2,.46,3,(0,0,-13))
    m.tube(OAK,[(-17,-27,128,1.32),(-7,-25,131,1.32),(22,-19,139,1.53),
                (26,-18,140,2.18),(30,-17,141,1.98)],14)
    m.rod(GOLD,(-13,-26,129),(-6,-24.83,131.35),1.68,14)


def latch(m):
    # Anta in miniatura con due cerniere, cilindro e maniglia in porcellana.
    plate(m,OAK,81,12,143,54,56,10,3.85,1.1)
    plate(m,ENAMEL,81,17,143,48,50,2,2.9,.61)
    lining(m,GOLD,81,143,46,48,3.92,18.4,1.13)
    for z in (126,159):
        plate(m,GOLD,58,18.65,z,9,10,1.5,.87,.23)
        m.rod(GOLD,(54,-19,z-6),(54,-19,z+6),1.68,16)
        for k in (-1,1):
            screw(m,61,19.44,z+k*3,.72)
    plate(m,GOLD,91,19.1,143,13,39,2.3,6.41,.7,6)
    plate(m,DARK,91,20.23,143,11,37,.64,5.41,.23,5)
    for z in (128,158):
        screw(m,91,20.6,z,.74)
    turn(m,GOLD,91,136,[(20.5,4.7),(21,4.81),(21.72,4.51),(21.97,3.4)])
    turn(m,BLACK,91,137,[(21.9,1.47),(22.19,1.47)])
    plate(m,BLACK,91,22.1,135,1.46,4.54,.21)
    turn(m,GOLD,91,149,[(20.54,5.1),(21.41,5.26),(22,4.98),(22.5,3),
                         (23,2.67),(34,2.67),(35,3.44),(37,3.64),(38.9,2.43)])
    m.rod(GOLD,(91,-36,149),(64,-36,149),2.13)
    m.tube(PAPER,[(x,-36,149,r) for x,r in ((85,2.43),(84,3.3),(82,3.45),
                                             (69,3.04),(65,3.49),(63,2.77))],18)
    for x in (86.,63.):
        m.rod(GOLD,(x-.72,-36,149),(x+.72,-36,149),3.57,18)


def build(name):
    m=Model()
    plate(m,NUT,0,2.41,149,266,146,4.82,18,1.,8)
    plate(m,WINE,0,4.9,149,255,135,1.4,14,.62,8)
    frame(m,NUT,0,149,266,146,18,[(0,1.5),(0,52),(1.6,54),
          (2.1,54.29),(5.3,54.29),(6,53),(6,5),(5,1.5)],10)
    lining(m,GOLD,0,149,262,142,16,54.7,1.33)
    lining(m,OAK,0,149,253,133,11.5,50.,2.74)
    # Modanatura e luce indiretta sotto il cappello.
    m.box(OAK,(0,-29,216),(218,44,4),2.8,.72)
    m.box(LAMP,(0,-42,213.72),(206,6,.83),2.8,.21)
    for x in (-81,0,81):
        m.box(NUT,(x,-26,106),(75,42,14),4,1.6,4)
        m.box(OAK,(x,-26,114),(76,43,2),3.8,.43,4)
        plaque(m,x,48,106,65,11.45)
        for s in (-1,1):
            m.box(GOLD,(x+s*26,-14,93),(3,17,12),.65,.18)
            m.tube(GOLD,[(x+s*26,-6,87,1.43),(x+s*26,-24,87,1.43),
                         (x+s*26,-31,90,1.43),(x+s*26,-36,99,1.43)],12)
    for s in (-1,1):
        star(m,102*s,6,193,7)
        for z in (96,149,202):
            screw(m,s*129.91,54.72,z,.97)
        boot(m,-81+s*16,s)
    gravel(m)
    latch(m)
    return m.finish(name,50000)


if __name__ == "__main__":
    export_static(__file__,build)
