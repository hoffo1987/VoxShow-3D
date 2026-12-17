"""Sedute da banco, vassoi, servizio e accessori."""

from math import sin, cos, pi, tau
from pathlib import Path
import sys
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bar import (Bar, export_static, NUT, OAK, DARK, BLACK, SILVER, GOLD, TEAL, IVORY,
                 RUST, PAPER, HONEY, WEAVE, FELT)


def stool(m,x,y,angle,slot):
    # Piedistallo da bar con appoggiapiedi ad anello. Il fianco del cuscino
    # rientra in corrispondenza del cordoncino cucito.
    start=len(m.vertices)
    m.post(BLACK,x,y,[(0,20.87),(.71,21.43),(1.54,21.43)],36)
    m.post(DARK,x,y,[(1.51,21.51),(2.81,21.51),(4.33,20.41),(6.37,16.3),
                     (8.31,9.21),(10.7,6.51),(12.51,6.21)],36)
    m.wrap(GOLD,x,y,3.04,21.53,20.76,.86,36)
    m.post(SILVER,x,y,[(11,5.51),(14.31,5.61),(17.43,4.27),(61.81,4.27),
                       (65,6.74),(67,9.13)],24)
    m.post(TEAL,x,y,[(31.54,4.46),(57.71,4.46)],24)
    m.wrap(GOLD,x,y,30,6.47,4.,5.81)
    for k in range(3):
        t=tau*k/3+.28
        m.rod(DARK,(x,y,30),(x+18*cos(t),y+18*sin(t),29),1.43)
    section=[]
    for j in range(10):
        a=j*tau/10
        r=18.41+1.51*cos(a)
        section.append([(x+r*cos(t),y+r*sin(t),29+1.51*sin(a))
                        for t in (tau*i/48 for i in range(48))])
    m.loft(GOLD,section,closed=True)
    m.post(NUT,x,y,[(65.81,9.87),(66.76,16.21),(69.61,20.41),(71,20.81)],40)
    m.post(slot,x,y,[(70.61,20.17),(71.26,21.36),(73.23,21.73),(74.12,21.24),
                     (75.33,21.64),(77.13,21.31),(79.11,19.74),
                     (79.81,17.1),(80.14,12.41),(80.1,5.41)],48)
    m.wrap(NUT,x,y,74.18,21.69,21.26,.49,48)
    for k in range(53):
        a=k*tau/53
        b=a+.076
        m.rod(OAK,(x+20.41*cos(a),y+20.41*sin(a),78.47),
                 (x+20.41*cos(b),y+20.41*sin(b),78.47),.13,6)
    # Schienale in legno curvato e rivestito sul lato della seduta.
    for s in (-1,1):
        m.pipe(GOLD,1.51,[(x+s*11,y-9,68),(x+s*14,y-15,68),
                     (x+s*15,y-18,71),(x+s*14,y-18,86),(x+s*13,y-17,94)],12)
    def back(slot,profile):
        sections=[]
        for j in range(33):
            a=-1.05+2.1*j/32
            sections.append([(x+r*sin(a),y-r*cos(a),h-4.1*a*a)
                             for r,h in profile])
        m.loft(slot,sections)
    back(NUT,[(23,90),(22,88),(19,88),(19,106),(21.64,106),(23,104)])
    back(slot,[(20,90),(17,89.41),(15.11,92),(14.76,103),
               (16,105.71),(19.34,106.11),(20.36,103.41)])
    m.yaw(start,x,y,angle)


def espresso(m,x,y,angle,slot):
    # Piccola tazza con rosetta nel caffè, piattino e cucchiaino.
    start=len(m.vertices)
    m.post(IVORY,x,y,[(106,5),(106.41,6.76),(107.61,9.24),(107.86,9.31),
                      (108.17,8.93),(106.97,5.27),(106.81,3.74)],32)
    m.wrap(GOLD,x,y,107.94,9.33,9.01,.24,32)
    m.mug(x,y,106.8,slot,41,True,n=26)
    for i in range(5):
        h=2.57-i*.34
        for s in (-1,1):
            m.pipe(IVORY,.23,[(x,y+1.76-i*.74,111.81),
                  (x+s*h*.52,y+2.47-i*.77,111.81),
                  (x+s*h*.81,y+1.93-i*.75,111.81),
                  (x+s*h*.76,y+1.41-i*.75,111.81)],6)
    m.rod(IVORY,(x,y-2.71,111.84),(x,y+2.31,111.84),.21,6)
    m.rod(SILVER,(x-6.41,y-3.84,107.46),(x+8.81,y-6.11,108.81),.41,10)
    m.loft(SILVER,[[(x-5.31+r*2.11*cos(a),y-4.14+r*1.41*sin(a),z)
                    for a in (i*tau/16 for i in range(16))]
                   for r,z in ((.41,107.5),(1,108.31),(.97,108.42),(.48,107.72))])
    m.yaw(start,x,y,angle)


def trays(m):
    # Cassettina bassa con bustine di zucchero e salviette ripiegate.
    m.box(NUT,(62,271,107.13),(36,24,2.26),1.14,.42)
    for s in (-1,1):
        m.box(OAK,(62+17.36*s,271,110.81),(1.31,24,7),.41,.21)
        m.box(OAK,(62,271+s*11.51,110.81),(34,1.31,7),.41,.21)
    m.box(NUT,(62,271,111.61),(1.42,22,6.83),.54,.21)
    for i in range(12):
        y=261.76+i*1.63
        slot=(RUST,IVORY,TEAL)[i%3]
        m.box(slot,(54,y,115.81),(12.71,1.32,15.46),.46,.21,2,(-5,0,0))
        m.box(DARK,(54,y+.62,123.67),(13,.54,1.16))
        m.front(IVORY if slot!=IVORY else TEAL,54,y-.34,120,7.17,.71,.64)
    for i in range(18):
        m.box(PAPER,(70,271,108.52+i*.54),(13.61,19,.56),.31,.11,2,(0,0,3*cos(i)))
    m.box(DARK,(70,271,118.61),(1.14,21,1.14),.41,.19)
    m.rod(GOLD,(70,260,118.5),(70,260,110.42),.51)
    m.rod(GOLD,(70,282,118.5),(70,282,110.42),.51)


def citrus(m):
    # Agrume da interno nella giara di terracotta sulla testata del banco.
    x,y=311,356
    rng=Random(17037)
    m.post(RUST,x,y,[(106,11.31),(108,12.41),(111,12.41),
                     (132,17.71),(137,17.94),(137.41,16.61),(130,16)],32)
    m.wrap(IVORY,x,y,133,18,17.41,1.71,32)
    m.wrap(TEAL,x,y,135,18.16,17.44,2.21,32)
    m.post(NUT,x,y,[(132,16.74),(134,16.84)],28)
    m.tube(OAK,[(x,y,133,3.13),(x+2,y,146,2.54),(x-3,y+1,174,2.11),
                (x+1,y+1,196,1.42),(x-2,y+2,218,.67)],12)
    for k in range(13):
        t=2.4*k
        radius=23.71-8*(k/12)**2
        bx=x+radius*cos(t)
        by=y+radius*sin(t)
        h=166+3.81*k
        trunk=2-(h-167)*5/28 if h<=195 else -3+(h-195)*4/22
        m.tube(OAK,[(x+trunk,y+1,h-21,1.14),(x+.76*radius*cos(t),y+.76*radius*sin(t),h-8,.87),
                   (bx,by,h,.38)],8)
        if k%2==0:
            m.rod(OAK,(bx,by,h),(bx,by,h-6),.33,7)
            m.post(HONEY,bx,by,[(h-12,1.22),(h-11,3.11),(h-8,4.61),
                      (h-5,4.07),(h-3,1.83)],14)
        # Foglie piegate sulla nervatura centrale.
        for j in range(8):
            a=t+j*2.4
            l=rng.uniform(11,19)
            rise=rng.uniform(-7,13)
            rings=[]
            for f,w in ((0,.66),(.34,3.61),(.63,3.14),(.94,.79),(1,.61)):
                ring=[]
                for b,c in ((-1,-1),(0,-.41),(1,-1),(1,-.38),(0,.31),(-1,-.38)):
                    ring.append((bx+l*f*cos(a)-w*b*sin(a),
                                 by+l*f*sin(a)+w*b*cos(a),h+rise*f+4*sin(f*pi)+c*w*.24))
                rings.append(ring)
            m.loft('MI_Foglia' if j%3==0 else 'MI_Lamina',rings)


def build(name):
    m=Bar()
    stool(m,19,201,-8,WEAVE)
    stool(m,99,201,11,FELT)
    espresso(m,19,254,-13,TEAL)
    espresso(m,99,258,37,IVORY)
    trays(m)
    citrus(m)
    return m.finish(name,70000)


if __name__ == "__main__":
    export_static(__file__,build)
