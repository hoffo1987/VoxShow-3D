"""Centralino da parete, cornetta di bachelite e cavo spiralato con fermacavo."""
from math import sin, cos, tau, pi
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
sys.path.insert(0,str(Path(__file__).resolve().parent))

from banco_film import (Model, export_static, plate, turn, ring, disc, plaque, marking,
                        tilt, NUT, OAK, DARK, BLACK, SILVER, CHINA, ENAMEL, LACQUER,
                        PAPER, RED)


def meter(m):
    # Vetro inclinato suggerito dal doppio bordo della mascherina.
    plate(m,DARK,-7,12.12,166,35,20,2.38,1.83,.41)
    plate(m,PAPER,-7,13.27,166,32,16.9,.26,.7)
    for i in range(-10,11):
        a=i*.074
        color=LACQUER if i>5 else BLACK
        x,z=-7+18.28*sin(a),151+18.28*cos(a)
        plate(m,color,x,13.46,z,.26,2.94 if i%5==0 else 1.28,.19,angle=-a*180/pi)
        plate(m,color,-7+20.18*sin(a),13.56,151+20.18*cos(a),1.61,.39,.34,angle=-a*180/pi)
    plate(m,LACQUER,-11.5,13.74,163.54,.56,13.27,.52,angle=31)
    plate(m,DARK,-7,13.87,158.4,11,3.7,1.03,1.21,.23)
    plate(m,DARK,-7,11.86,138.6,35,31,2.32,2.32,.42)
    plate(m,BLACK,-7,13,138.6,32.94,28.22,.51,1.84)
    for i in range(-4,5):
        h=28.99-abs(i)**2*.38
        plate(m,SILVER,-7,13.16,138.6+2.94*i,h,1.42,1.77,.67,.34,5)


def handset(m):
    x = -46
    # La presa curva si raccorda ai due padiglioni. I supporti sono parte
    # dell'apparecchio, compreso il piccolo pistone di sgancio in alto.
    m.tube(DARK,[(x,-d,z,r) for d,z,r in ((23,120,5),(26,125,5.6),(28,132,4.2),
            (29,140,3.8),(29.45,150,4.27),(29,160,3.8),(28,168,4.2),
            (26,175,5.6),(23,180,5))],24)
    for s in (-1,1):
        z = 150+s*30
        plate(m,DARK,x,14,z,22,22,6,8,1.4,6)
        turn(m,DARK,x,z,[(16,8),(16.65,10.15),(18.1,10.86),(20.22,10.86),(21,10.3),
                 (22,8.8),(24,7.23),(27,6.65),(29.7,5.32),(30.45,3.84),(30.8,1.3)],32)
        ring(m,SILVER,x,19.34,z,11.02,10.4,.69)
        for k in (-1,1):
            m.tube(SILVER,[(x+k*9,-11,z-8,1.47),(x+k*9,-21,z-8,1.47),
                         (x+k*8,-23,z-6,1.47),(x+k*6.4,-24,z-3,1.84)],14)
        turn(m,SILVER,x,z,[(30.43,3.55),(30.98,3.42),(31.27,2.77)],24)
        turn(m,DARK,x,z,[(31.24,2.28),(31.48,2.1)],24)
        ring(m,SILVER,x,31.5,z,1.65,1.22,.31,18)
    # La spirale segue il proprio piano normale anche nel ritorno a U.
    path=[]
    for i in range(577):
        u=i/576
        if u<.25:
            a,b,nx,nz = -46,110-80*u,1,0
        elif u<.75:
            t = (u-.25)*tau
            a,b,nx,nz = -25-21*cos(t),90-21*sin(t),cos(t),sin(t)
        else:
            a,b,nx,nz = -4,90+38*(u-.75),-1,0
        length = 80*u if u<.25 else 20+21*tau*(u-.25) if u<.75 else 20+21*pi+38*(u-.75)
        t = 36*tau*length/(29.5+21*pi)
        d = 22-10*u
        path.append((a+1.81*nx*cos(t),-d-1.81*sin(t),b+1.81*nz*cos(t),.67))
    m.tube(BLACK,path,8)
    for x,d,z in ((-46,22,109),(-4,12,95)):
        m.rod(DARK,(x,-d,z),(x,-d,z+7),2.7)
        for k in range(3):
            m.rod(SILVER,(x,-d,z+1.4*k),(x,-d,z+1.4*k+.61),2.88)


def phones(m):
    # La cuffia appesa al gancio ha due archi flessibili e due cuscinetti
    # ellittici. Il cavetto torna al jack sul lato inferiore del centralino.
    x=-97
    plate(m,DARK,x,6.1,181,13,16,5.3,1,.28)
    disc(m,SILVER,x,7.9,181,2.1,19)
    disc(m,DARK,x,25.8,181,3.8,2.4)
    for d in (16,22):
        m.tube(SILVER,[(x+14.2*cos(t),-d,164+20.1*sin(t),.67)
                       for t in (pi*(j/24*1.22-.11) for j in range(25))],10)
    path=[]
    for j in range(17):
        t=(.23+.54*j/16)*pi
        a,b=x+14.2*cos(t),164+20.1*sin(t)
        path.append([(a+2.01*sin(u)*cos(t),-19+5.73*cos(u),b+2.01*sin(u)*sin(t))
                     for u in (-i*tau/16 for i in range(16))])
    m.loft(BLACK,path)
    for s in (-1,1):
        cx=x+s*13.8
        m.box(DARK,(cx,-19,160),(4,9,10),1.2,.35)
        m.rod(SILVER,(cx,-19,162),(cx,-19,145),1.05,12)
        for slot,shape in ((BLACK,[(5,5),(5.5,8),(7.7,9),(10.1,8.7),(11.7,7.5)]),
                           (ENAMEL,[(11,8),(12,9),(14.6,8.3),(16,7),(17,4.16)]),
                           (SILVER,[(10.6,8.68),(11.5,8.7)])):
            m.loft(slot,[[(x+s*w,-19+radius*cos(a),145+1.23*radius*sin(a))
                          for a in (s*tau*j/24 for j in range(24))] for w,radius in shape])
        disc(m,DARK,cx,24.5,145,3.2,3.2)
        disc(m,SILVER,cx,27.5,145,1.47,.5)
    points=[(-110,-19,138,.69),(-110,-19,131,.69)]
    for k in range(31):
        a=k*pi/30
        points.append((-82-28*cos(a),-19+6*k/30,105-38*sin(a),.69))
    points.extend([(-54,-13,110,.69),(-54,-13,115,.69)])
    m.tube(BLACK,points)
    m.rod(SILVER,(-54,-13,103),(-54,-13,113),1.67)


def logbook(m):
    # Portablocco e matita, richiamo al foglio di chiamata.
    start=len(m.vertices)
    plate(m,NUT,0,7,0,41,58,4.6,1.5,.51)
    for i in range(3):
        plate(m,PAPER,-.51*i,9.52+.48*i,-1,35.6,51,.59,.22,angle=2-i)
    plate(m,SILVER,0,10.96,25,18,6,1.64,.76,.35)
    m.rod(DARK,(-8,-12,22),(8,-12,22),.68)
    plate(m,ENAMEL,0,10.91,16,31,5,.44)
    marking(m,-4,11.16,16,18,PAPER)
    for i in range(6):
        z=9-5*i
        plate(m,DARK,0,10.83,z-2.37,30,.19,.19)
        plate(m,RED if i==2 else ENAMEL,-13,10.86,z,2,2,.29)
        marking(m,-1,10.84,z,14+(i%3)*1.32)
        marking(m,12,10.84,z,5)
    plate(m,DARK,19,10.58,-.5,3.1,15,3.35,.8,.44)
    m.tube(RED,[(19,-12.47,-9,.19),(19,-12.47,-6,.9),(19,-12.47,13,.9)],7,smooth=False)
    m.rod(SILVER,(19,-12.47,12),(19,-12.47,14),.98)
    tilt(m,start,97,0,151,-4)
    disc(m,BLACK,99,4.5,185,3.5,5)
    disc(m,SILVER,99,8,183,1.3,6)
    plate(m,SILVER,99,12,180,4.2,7,1.13,.77,.3)


def build(name):
    m=Model()
    # Canalina e assorbitori dietro le tre parti della postazione.
    plate(m,BLACK,0,1.5,153,243,104,3,1)
    for k in range(-10,11):
        plate(m,NUT if k%4 else OAK,k*11.52,3.65,153,11.23,104,3.2,.56,.14,2)
    for z in (103,201):
        plate(m,DARK,0,5.43,z,243,3.58,1.24,.43,.18)
    plate(m,DARK,0,6.37,152,138,109,3.82,5.2,.71,6)
    plate(m,ENAMEL,0,8.85,152,136,107,4.96,4.7,1.38,7)
    plate(m,BLACK,0,11.14,180,128,1,.69,.32)
    plate(m,BLACK,0,11.14,121,128,1,.69,.32)
    for x in (-61,-31,60):
        disc(m,DARK,x,11.1,192,3.62,1.11)
        turn(m,CHINA if x!=60 else LACQUER,x,192,[(12.,2.46),(12.77,2.43),(13.28,1.56)],20)
    meter(m)
    handset(m)
    for j in range(3):
        z=169-18*j
        plaque(m,32,12.76,z,33,12.51)
        plate(m,DARK,56.6,12.05,z,14.4,14.4,2.3,2.06,.51,4)
        plate(m,BLACK,56.6,13.3,z,12.8,12.8,1.1,1.61,.38)
        plate(m,CHINA,56.6,14.3,z,11.13,11.27,4.27,1.52,1.24,4)
        plate(m,DARK,56.6,16.56,z+2,7.27,1.11,.36,.33)
    # Il cartello di guasto è trattenuto da due spezzoni di nastro.
    plaque(m,18,12.65,111,66,12.86,BLACK)
    for s in (-1,1):
        plate(m,RED,18+31*s,12.93,111,4.35,15.48,.29,angle=s*8)
    for x in (-30,-20,59):
        disc(m,DARK,x,11.1,111,4.1,1.24)
        disc(m,SILVER,x,12,111,3.2,1.22)
        disc(m,LACQUER if x==59 else BLACK,x,13,111,2.31,1.65)
    for s in (-1,1):
        plate(m,SILVER,-66.8*s,10.51,151,1.97,84,1.93,.62,.34)
    phones(m)
    logbook(m)
    return m.finish(name,65000)


if __name__ == "__main__":
    export_static(__file__,build)
