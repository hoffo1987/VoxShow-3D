"""Vassoi di pasticceria e alzate da banco."""

from math import sin, cos, pi, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bar import (Bar, export_static, NUT, OAK, DARK, BLACK, SILVER, GOLD, TEAL, IVORY,
                 OCHRE, PAPER, RED, HONEY, GLOW)


def croissant(m,x,y,z,angle):
    # La pasta avvolta intorno al cuore forma piccole coste sovrapposte.
    # Le punte convergono senza oltrepassare il bordo del vassoio.
    start=len(m.vertices)
    profile=((-1,.33),(-.95,.76),(-.83,1.31),(-.72,1.51),(-.69,1.26),
             (-.64,1.71),(-.52,2.38),(-.46,2.11),(-.39,2.81),(-.28,3.04),
             (-.23,2.73),(-.17,3.51),(0,3.92),(.21,3.51),(.24,2.89),
             (.34,3.04),(.43,2.81),(.46,2.09),(.54,2.38),(.65,1.77),
             (.68,1.32),(.72,1.58),(.86,1.14),(.95,.74),(1,.31))
    sections=[]
    for f,r in profile:
        t=1.38*f
        u,v=x+7.61*sin(t),y-6.12+7.31*cos(t)
        h=z+1.31+1.61*(1-f*f)
        loop=[]
        for i in range(12):
            a=i*tau/12
            w=r*cos(a)
            loop.append((u+w*sin(t),v+w*cos(t),max(z,h+.91*r*sin(a))))
        sections.append(loop)
    first=len(m.faces)
    m.loft(OCHRE,sections)
    for k in range(len(profile)-1):
        for j in range(12):
            if j in (1,2,3,4) and k in (3,6,9,13,16,19):
                m.surface[first+k*12+j]=(HONEY,True)
            if j in (0,5) and 2<k<20:
                m.surface[first+k*12+j]=(OAK,True)
    m.yaw(start,x,y,angle)


def tart(m,x,y,z,slot):
    # Fondo festonato, crema pasticcera e tre frutti glassati.
    m.loft(OCHRE,[[(x+(r+.27*(i%2))*cos(t),y+(r+.27*(i%2))*sin(t),z+h)
                   for i,t in enumerate(tau*k/28 for k in range(28))]
                  for h,r in ((0,3.91),(.61,4.21),(2.81,5.51),(3.11,5.16),(1.3,4.11))],False)
    m.post(IVORY,x,y,[(z+1,4.11),(z+2.63,4.91),(z+3.46,3.34)],16)
    for k in range(3):
        a=k*tau/3+.21
        u,v=x+2*cos(a),y+2*sin(a)
        m.post(slot if k else RED,u,v,[(z+3,1.31),(z+3.81,1.76),
               (z+4.71,1.51),(z+5.33,.87),(z+5.51,.35)],10)


def bun(m,x,y,z):
    # Maritozzo aperto e farcito. La parte superiore della panna resta
    # a vista fra le due metà, con piccoli ciuffi sulla cresta.
    for s in (-1,1):
        m.loft(HONEY,[[(x+s*1.94+r*cos(a),y+r*1.97*sin(a),h+z)
                       for a in (k*tau/16 for k in range(16))]
                      for h,r in ((0,1.54),(.71,2.54),(3.1,2.91),(5.67,2.23),(6.1,.94))])
    m.loft(IVORY,[[(x+r*cos(a),y+r*3.86*sin(a),z+h)
                   for a in (k*tau/16 for k in range(16))]
                  for h,r in ((1.24,1.21),(5.4,1.51),(6.71,1.27),(7.11,.61))])
    for j in range(-2,3):
        m.post(IVORY,x,y+j*1.54,[(z+6.11,.94),(z+6.97,.81),(z+7.23,.29)],8)


def display(m):
    # Alzata a due gradini con telaio in tubolare cromato, aperta sul
    # lato del servizio. La luce è schermata per non abbagliare chi entra.
    m.box(NUT,(258,275,109),(125,57,6),4.61,.91,4)
    m.box(TEAL,(258,275,112.51),(123,55,2.14),3.81,.61)
    m.box(DARK,(258,288,119),(117,25,11),1.71,.32)
    for x in (200,316):
        for y in (254,296):
            m.post(DARK,x,y,[(112,2.71),(115,2.71),(116,1.74)],16)
            m.rod(SILVER,(x,y,115),(x,y,151),1.14,16)
            for z in (118,146):
                m.wrap(GOLD,x,y,z,1.51,.99,1.,14)
    m.box(TEAL,(258,275,151.5),(126,55,5),4.11,1.41,4)
    m.box(IVORY,(258,275,154.41),(124,53,1.64),3.41,.63,4)
    m.box(GLOW,(258,254,148.48),(110,5.51,1.61),1.91,.54)
    for col in range(3):
        x=222+36*col
        for row in (0,1):
            y=264+24*row
            z=(113.56,124.47)[row]
            m.box(SILVER,(x,y,z+.51),(35.41,21,1.1),2.11,.34)
            m.box(PAPER,(x,y,z+1.16),(34.67,20.44,.24),1.34)
            h=z+1.28
            if (col+row)%3==0:
                for k in (-1,1):
                    croissant(m,x+8.54*k,y,h,12*k)
            elif (col+row)%3==1:
                for k in range(3):
                    bun(m,x+(k-1)*11.3,y,h)
            else:
                for k in range(3):
                    tart(m,x+(k-1)*11.5,y,h,RED if k==1 else NUT)
                    m.post(RED,x+(k-1)*11.5,y+7.47,[(h,1.21),(h+1.41,1.36),(h+2.51,.47)],9)
    for x in (223,258,293):
        m.front(DARK,x,246.26,109,26,4.61,.74,.66)
        m.front(PAPER,x,245.71,109,25.3,3.97,.47,.29)


def wedge(m,slot,x,y,z,h,start,end,radius,n):
    shell=[(x,y)]
    for i in range(n+1):
        t=start+(end-start)*i/n
        shell.append((x+radius*cos(t),y+radius*sin(t)))
    m.loft(slot,[[(u,v,w) for u,v in shell] for w in (z,z+h)],False)


def cake(m,x,y):
    # Torta al cacao e ciliegie con due fette già tagliate. Le sezioni
    # lasciano visibili pan di Spagna, crema e copertura.
    m.post(IVORY,x,y,[(106,9.41),(107.61,9.71),(109,7.41),(111,3.9),
                     (117,3.11),(119,8.74),(121,17.41),(122.54,18.42),
                     (123.41,18.41),(123.51,17.71),(122.43,16.58)],36)
    m.wrap(GOLD,x,y,122.91,18.59,18.16,.47,36)
    z=122.44
    for slot,h,r in ((NUT,2.71,15.7),(IVORY,1.11,15.6),(OAK,2.11,15.8),
                     (IVORY,1.21,15.7),(NUT,2.36,15.72),(BLACK,.61,15.81)):
        wedge(m,slot,x,y,z,h,-pi*.37,pi*1.27,r,40)
        z+=h
    for i in range(12):
        t=-pi*.31+i*pi*.137
        u,v=x+12.67*cos(t),y+12.67*sin(t)
        m.post(IVORY,u,v,[(z-.11,1.91),(z+.74,2.17),(z+1.71,1.71),
                         (z+2.31,.83)],12)
        m.post(RED,u,v,[(z+1.64,.77),(z+2.74,1.31),(z+3.61,.84),
                       (z+3.84,.39)],10)


def bell(m):
    # Una piccola campana da banco meccanica, con battente e base tornita.
    x,y=121,257
    m.post(NUT,x,y,[(106,7.61),(107.21,7.61),(108.21,6.91)])
    m.post(GOLD,x,y,[(108,5.11),(109.21,6.31),(110.8,6.26),(112.7,5.53),
                    (114.12,3.64),(114.76,1.74)],28)
    m.post(BLACK,x,y,[(114.6,.81),(116.4,.81),(116.87,1.66),(117.41,1.57)])


def build(name):
    m=Bar()
    display(m)
    cake(m,167,272)
    bell(m)
    return m.finish(name,70000)


if __name__ == "__main__":
    export_static(__file__,build)
