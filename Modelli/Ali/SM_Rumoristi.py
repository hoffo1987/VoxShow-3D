"""Vetrina dei rumoristi. Scarpe da scena chiodate, ghiaia e serratura a leva."""
from math import cos, sin, tau, pi, copysign, radians
from random import Random
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
sys.path.insert(0,str(Path(__file__).resolve().parent))

from banco_film import (Model, export_static, plate, turn, ring, disc, screw,
                        plaque, tilt, marking, NUT, OAK, DARK, BLACK, LAMP, ENAMEL, WINE,
                        PAPER, RED, FELT, SILVER)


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
    m.box(SILVER,(0,-15,.36),(13.6,15.3,.72),2.28,.21)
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
            ring(m,SILVER,j*4,d-1,h,.91,.58,.64,10)
            m.tube(PAPER,[(4*j,d*-1+.79,h,.32),(0,-d-.63,h+.92,.32),
                          (-4*j,-d+1.23,h+1.62,.32)],6)
    for j in range(-9,10):
        a,b = j*.116,j*.116+.057
        m.rod(OAK,(s+.1+7.82*sin(a),-34.-6.9*cos(a),11.74-1.42*cos(a)),
              (s+.1+7.82*sin(b),-34.-6.9*cos(b),11.74-1.42*cos(b)),.21,6)
    # Tirante in cuoio e linguetta con risvolto a contrasto.
    m.box(NUT,(0,-8.92,31.73),(4.5,2.4,6.1),.85,.54)
    m.box(BLACK,(0,-24.72,29.3),(8.64,2.24,6.8),.93,.36)
    for k in range(2):
        m.tube(PAPER,[(4.32*sin(a)*(1 if k else -1),-26.63-1.42*sin(a),
                       28+2.03*sin(2*a),.37) for a in (pi*l/15 for l in range(16))],7)
        m.tube(PAPER,[(.1,-26,28,.32),(3-6*k,-27,25,.32),(3.8-7*k,-27.5,21-k*1.6,.32)],7)
    # Ogni scarpa ruota intorno alla sua suola.
    a = radians(22*s+7)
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
        m.box(SILVER,(0,-25+16.8*s,125.35),(65.8,2.72,.47),.76,.13)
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
            m.loft(rng.choice((DARK,BLACK,PAPER,NUT,OAK,DARK)),sections,False)
    # Paletta da scena con rinforzo sul manico.
    m.box(SILVER,(-17,-27,128),(17,13,1.6),2,.46,3,(0,0,-13))
    m.tube(OAK,[(-17,-27,128,1.32),(-7,-25,131,1.32),(22,-19,139,1.53),
                (26,-18,140,2.18),(30,-17,141,1.98)],14)
    m.rod(SILVER,(-13,-26,129),(-6,-24.83,131.35),1.68,14)


def latch(m):
    # Anta in miniatura con due cerniere, cilindro e maniglia in porcellana.
    plate(m,OAK,81,12,143,54,56,10,3.85,1.1)
    plate(m,ENAMEL,81,17,143,48,50,2,2.9,.61)
    for k in range(6):
        plate(m,NUT if k%2 else OAK,81+(k-2.5)*7.42,18.03,143,7.26,47,.82,.39,.2)
    for z in (123,163):
        plate(m,DARK,81,18.5,z,46,3.03,1.29,.43,.23)
    for z in (126,159):
        plate(m,SILVER,58,18.65,z,9,10,1.5,.87,.23)
        m.rod(SILVER,(54,-19,z-6),(54,-19,z+6),1.68,16)
        for k in (-1,1):
            screw(m,61,19.44,z+k*3,.72)
    plate(m,SILVER,91,19.1,143,13,39,2.3,6.41,.7,6)
    plate(m,DARK,91,20.23,143,11,37,.64,5.41,.23,5)
    for z in (128,158):
        screw(m,91,20.6,z,.74)
    turn(m,SILVER,91,136,[(20.5,4.7),(21,4.81),(21.72,4.51),(21.97,3.4)])
    turn(m,BLACK,91,137,[(21.9,1.47),(22.19,1.47)])
    plate(m,BLACK,91,22.1,135,1.46,4.54,.21)
    turn(m,SILVER,91,149,[(20.54,5.1),(21.41,5.26),(22,4.98),(22.5,3),
                         (23,2.67),(34,2.67),(35,3.44),(37,3.64),(38.9,2.43)])
    m.rod(SILVER,(91,-36,149),(64,-36,149),2.13)
    m.tube(PAPER,[(x,-36,149,r) for x,r in ((85,2.43),(84,3.3),(82,3.45),
                                             (69,3.04),(65,3.49),(63,2.77))],18)
    for x in (86.,63.):
        m.rod(SILVER,(x-.72,-36,149),(x+.72,-36,149),3.57,18)


def microphone(m):
    # Piede serrato al piano, braccio a parallelogramma e molle di bilanciamento.
    m.box(BLACK,(-115,-18,116.7),(11,19,3.4),1.26,.52)
    m.rod(SILVER,(-115,-18,118),(-115,-18,139),2.22,18)
    for s in (-1,1):
        m.rod(DARK,(-115,-18+s*2.7,136),(-85,-18+s*2.7,174),1.01,12)
        m.rod(SILVER,(-85,-18+s*2.7,174),(-55,-18+s*2.7,167),1.03)
        m.rod(DARK,(-58,-18+s*2.7,167.7),(-8,-18+s*2.7,156),1.31)
    for x,z in ((-115,136),(-85,174),(-8,156)):
        disc(m,DARK,x,14,z,3.67,8.)
        disc(m,SILVER,x,21,z,2.11,1.5)
        disc(m,BLACK,x,22,z,1.12,1.,6)
    for row in (0,1):
        x,z=(-114,143) if row==0 else (-112,151)
        end=(-100,155) if row==0 else (-89,169)
        # Molla di richiamo in acciaio.
        end_x,end_z = end
        m.rod(DARK,(x,-22,z),(end_x,-22,end_z),.52)
        m.rod(SILVER,(end_x,-22,end_z),(end_x,-20,end_z),.76)
        if row:
            m.rod(SILVER,(x,-22,z),(-106,-21,147),.56)
        else:
            m.rod(SILVER,(x,-22,z),(-109,-21,144),.56)
        m.tube(SILVER,[(x+(end_x-x)*t+.62*sin(t*16*tau),-22+.84*cos(t*16*tau),
                        z+(end_z-z)*t-.62*sin(t*16*tau),.19)
                       for t in (i/128 for i in range(129))],6)
    m.tube(BLACK,[(-115,-17,116,.62),(-121,-17,136,.62),(-121,-17,148,.62),
                  (-111,-17,161,.62),(-90,-17,179,.62),(-83,-17,179,.62),
                  (-41,-17,169,.62),(-24,-17,168,.62),(-19,-17,168.7,.62),
                  (-17,-17.4,168,.62),(-15,-18,166,.62)])
    # Corpo in metallo nero, cuffia e feritoie del microfono direzionale.
    first=len(m.vertices)
    m.tube(DARK,[(0,0,z,r) for z,r in ((-14,3.4),(-12,3.74),(-5,3.74),
                                            (-3,2.3),(9,2.3),(10,1.83),(13,1.72))],24)
    m.rod(SILVER,(0,0,-12.7),(0,0,-5),3.91,24)
    for i in range(5):
        m.rod(BLACK,(0,0,-12.1+1.31*i),(0,0,-11.33+1.31*i),4.,24)
    m.rod(SILVER,(0,0,9),(0,0,10.02),2.55,24)
    m.rod(RED,(0,0,3.8),(0,0,4.9),2.41,24)
    tilt(m,first,-8,-18,156,34)


def storage(m):
    # Piani di prova rimovibili in doghe, gomma e moquette.
    for s in (-1,1):
        for d in (7,44):
            x=s*124
            m.box(DARK,(x,-d,50),(5,5,96),.71,.26)
            m.box(BLACK,(x,-d,2),(6,6,4),.84,.22)
    for s in (-1,1):
        m.rod(SILVER,(s*122,-10,20),(s*72,-10,82),1.26)
    for z in (16,83):
        m.box(DARK,(0,-26,z),(245,44,4),.51,.21)
        m.box(NUT,(0,-26,z+2.9),(245,44,2.47),.51,.14)
    for i in range(3):
        h=20.1+5*i
        m.box((OAK,BLACK,WINE)[i],(-68,-26,h+2.47),(89,39,4.98),.87,.32)
        plate(m,SILVER,-68,45.68,h+2.45,17,2.58,.71,.39)
        for k in (-1,1):
            plate(m,BLACK,-68+k*33,45.57,h+2.45,12,2.41,.4,1.15)
    for x,slot,base in ((-67,FELT,35.),(36,NUT,20.1),(93,OAK,20.1)):
        width=42
        m.box(slot,(x,-24,base+12.6),(width,39,25.2),.73,.27)
        m.box(DARK,(x,-24,base+25.8),(width+1,40,1.5),.58,.18)
        plate(m,DARK,x,43.53,base+18,15,4,.51,1.97)
        plaque(m,x,44.38,base+9,21,6.3)
        marking(m,x,44.47,base+9,17)
    # Rotoli di moquette e tappeto anticalpestio in fondo allo scaffale.
    for i,(x,z) in enumerate(((34,54.33),(50,54.33),(42,67.1))):
        disc(m,WINE if i else FELT,x,8,z,7.75,35.,32)
        for r in (3.8,5.67,7.34):
            ring(m,DARK,x,43.04,z,r,r-.23,.16)
        disc(m,OAK,x,43,z,2.94,.37)
        disc(m,BLACK,x,43.3,z,2,.22)
    # Verso il fondo, battuta per non far scivolare le casse.
    plate(m,NUT,0,2.1,53,248,67,3.97,.41,.19)
    for k in range(-10,11):
        plate(m,OAK,k*11.52,4.14,53,10.84,66,.73,.32,0,2)


def build(name):
    m=Model()
    storage(m)
    plate(m,BLACK,0,1.46,157,256,135,2.92)
    for k in range(8):
        plate(m,FELT if k not in (0,7) else WINE,(k-3.5)*32,3.29,157,31.48,135,2.43,.68,.44)
    plate(m,DARK,0,4.87,193,194,21.52,1.46,.74,.23)
    # Barra frangiluce con riflettore.
    for x in (-99,99):
        m.box(SILVER,(x,-13,220),(3,21,4),.6,.19)
    m.box(DARK,(0,-25,220),(222,14,6),1.1,.37)
    m.box(LAMP,(0,-25,216.76),(214,12,1.6),.86,.34)
    for k in range(13):
        m.box(DARK,((k-6)*17,-25,216.06),(.62,14,.86))
    m.box(NUT,(0,-26,98),(266,51,5),1.91,.73)
    for x in (-81,0,81):
        m.box(OAK,(x,-25,106),(79,43,11.38),1.06,.43)
        m.box(DARK,(x,-25,112.96),(79.5,44,4.08),.86,.43)
        plaque(m,x,47.91,106,65,10.43)
    boot(m,-95,-1)
    boot(m,-66,1)
    gravel(m)
    microphone(m)
    latch(m)
    return m.finish(name,65000)


if __name__ == "__main__":
    export_static(__file__,build)
