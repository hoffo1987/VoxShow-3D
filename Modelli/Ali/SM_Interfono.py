"""Centralino da parete, cornetta di bachelite e cavo spiralato con fermacavo."""
from math import sin, cos, tau, pi
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
sys.path.insert(0,str(Path(__file__).resolve().parent))

from banco_film import (Model, export_static, plate, turn, ring, frame, lining, screw,
                        plaque, star, NUT, OAK, GOLD, DARK, BLACK, CHINA, LAMP, ENAMEL, LACQUER)


def grille(m):
    # Le bocche svasate lasciano effettivamente vedere il diaframma nero.
    plate(m,BLACK,-7,11,151,35,48,3,7,.6)
    frame(m,GOLD,-7,151,39,52,6,[(0,10),(0,13.3),(.64,14),(3.8,14),(4,13.7),(4,10)])
    for i in range(-4,5):
        for j in range(-6,7):
            x,z = -7+i*3.48,151+j*3.43
            def contour(d,r):
                points=[]
                for k in range(12):
                    t = tau*k/12
                    u,v = cos(t),sin(t)
                    edge = max(abs(u),abs(v))
                    points.append((x+(r*u if r else 1.736*u/edge),-d,
                                   z+(r*v if r else 1.712*v/edge)))
                return points
            m.loft(GOLD,[contour(*p) for p in ((12.44,0),(13.85,0),(13.85,1.4),
                        (13.47,1.12),(12.44,1.12))],False,closed=True)


def handset(m):
    x = -46
    # La presa curva si raccorda ai due padiglioni. I supporti sono parte
    # dell'apparecchio, compreso il piccolo pistone di sgancio in alto.
    m.tube(CHINA,[(x,-d,z,r) for d,z,r in ((23,120,5),(26,125,5.6),(28,132,4.2),
            (29,140,3.8),(29.45,150,3.7),(29,160,3.8),(28,168,4.2),
            (26,175,5.6),(23,180,5))],24)
    for s in (-1,1):
        z = 150+s*30
        plate(m,DARK,x,14,z,22,22,6,8,1.4,6)
        turn(m,CHINA,x,z,[(16,8),(16.65,10.15),(18.1,10.86),(20.22,10.86),(21,10.3),
                 (22,8.8),(24,7.23),(27,6.65),(29.7,5.32),(30.45,3.84),(30.8,1.3)],32)
        ring(m,GOLD,x,19.34,z,11.02,10.4,.69)
        for k in (-1,1):
            m.tube(GOLD,[(x+k*9,-11,z-8,1.47),(x+k*9,-21,z-8,1.47),
                         (x+k*8,-23,z-6,1.47),(x+k*6.4,-24,z-3,1.84)],14)
        turn(m,GOLD,x,z,[(30.43,3.55),(30.98,3.42),(31.27,2.77)],24)
        turn(m,DARK,x,z,[(31.24,2.28),(31.48,2.1)],24)
        star(m,x,31.76,z,1.8)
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
            m.rod(GOLD,(x,-d,z+1.4*k),(x,-d,z+1.4*k+.61),2.88)


def build(name):
    m=Model()
    plate(m,NUT,0,3.5,154,146,128,7,24,1.23,9)
    plate(m,OAK,0,6.68,154,143,125,2.4,22.5,.75,9)
    plate(m,ENAMEL,0,8.88,154,136,118,4.9,19,1.31,9)
    lining(m,GOLD,0,154,139,121,20.5,8.31)
    for s in (-1,1):
        plate(m,GOLD,s*69.7,7.84,154,1.,67,.6,.41,.13)
        for k in range(3):
            plate(m,OAK,s*(71.5-.14*k),3.37,145+9*k,3.18,3.,6.4,1.14,.42)
        for z in (110,198):
            screw(m,s*56,11.31,z,.96,s*33)
    plate(m,DARK,9,12.85,205,78,4.5,4,2,.75,6)
    plate(m,LAMP,9,14.75,204.58,72,1.53,.61,.72,.23)
    grille(m)
    handset(m)
    for j in range(3):
        z=169-18*j
        plaque(m,32,12.56,z,33,11.8)
        turn(m,GOLD,56,z,[(11.18,6.7),(12.1,6.82),(13.01,6.04),(13.22,5.1)])
        ring(m,DARK,56,13.3,z,5.49,4.48,1.27)
        turn(m,CHINA,56,z,[(13,4.33),(15.1,4.33),(16.22,3.71),(16.62,2.1)],24)
    plaque(m,18,12.65,111,67,13,BLACK)
    turn(m,GOLD,-23,111,[(11.25,4.29),(13,4.18),(13.31,3.51)])
    turn(m,LACQUER,-23,111,[(13.25,3.21),(14.8,3.17),(15.45,2),(15.71,.66)])

    return m.finish(name,50000)


if __name__ == "__main__":
    export_static(__file__,build)
