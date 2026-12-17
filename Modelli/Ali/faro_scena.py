"""Proiettore teatrale a lente di Fresnel, con bandiere apribili e forcella sul piede."""
from math import cos,sin,pi,tau
from banco_film import (disc, turn, ring, screw, cord, knurl, plate, tilt, faceted,
                        BLACK, DARK, TEAL, ENAMEL, SILVER, GOLD, OCHRE, CHINA, LAMP)


def shutter(m,k):
    """Cerniera in tre tratti. Le estremità della bandiera si allontanano dal vetro."""
    start=len(m.vertices)
    width=(20,21,20,19)[k]
    spread=(14,18,15,19)[k]
    for i in range(-1,2):
        m.rod(DARK if i else GOLD,(i*10-4.9,-21,29),(i*10+4.9,-21,29),1.46,12)
        plate(m,BLACK,i*10,20.72,26.8,7.99,4.71,1.31,.84,.32)
        screw(m,i*10,21.42,26.46,.86,i*27)
    m.rod(SILVER,(-16.5,-21,29),(16.5,-21,29),.72,12)
    # Piega della lamiera e risvolto del bordo libero.
    shape=[(-16,29),(16,29),(width,29+spread-2.65),(width-1.6,29+spread),
           (-width+1.6,29+spread),(-width,29+spread-2.65)]
    fold=len(m.vertices)
    faceted(m,BLACK,21.61,shape,1.14)
    faceted(m,DARK,22.03,[(a*.923,30+(b-29)*.859) for a,b in shape],.53)
    plate(m,BLACK,0,22.18,29+spread-1.31,2*width-2.64,1.9,1.45,.78,.39,4)
    for s in (-1,1):
        m.rod(BLACK,(s*14.14,-22,30),(s*(width-2.25),-22,27+spread),.72,10)
        screw(m,s*13,22.06,31.43,.68,k*13)
    for v in m.vertices[fold:]:
        v.y-=(v.z-29)*(.44 if k%2 else .54)
    tilt(m,start,0,0,73,k*90)


def exhibit(m):
    # Piede in ghisa smaltata con blocco a leva e ghiera di messa in bolla.
    for slot,z,d,w,h,r in ((BLACK,1.4,23.5,61,2.8,1.1),(ENAMEL,4.13,22.51,57,3.8,1.61),
                         (GOLD,6.12,19,51,1.13,.53),(DARK,7.31,18,44,2.21,.95)):
        m.box(slot,(0,-12.6,z),(w,d,h),3.29,r,5)
    for s in (-1,1):
        screw(m,20*s,23.94,4.1,1.23,s*31)
    for slot,a,b,r in ((BLACK,8,10,10),(DARK,9,17,7.71),(GOLD,16,19,8.2),
                       (SILVER,18.3,25,5.25),(BLACK,24,29,6.65),(ENAMEL,26,32,8.15)):
        m.rod(slot,(0,-12.6,a),(0,-12.6,b),r,32)
    disc(m,SILVER,0,19,13,3.93,2.84,20)
    knurl(m,BLACK,0,13,21.43,3.84,3.31)
    disc(m,GOLD,0,24.61,13,2.56,.74)
    # Scocca stampata e anelli di raffreddamento.
    turn(m,ENAMEL,0,73,[(1.31,24.83),(2.21,29.52),(4.36,31.22),
                       (10.81,31.22),(15.11,30.4),(16.63,28.44)],64)
    for d,slot,r in ((4.61,DARK,32.73),(6.56,GOLD,32.31),(9.82,TEAL,32.74),
                     (12.52,DARK,32.51),(15.85,SILVER,31.39)):
        ring(m,slot,0,d,73,r,28,1.61,64)
    for s in (-1,1):
        cord(m,ENAMEL,3.43,[(0,-12,32),(s*20,-12,32),(s*30,-12,35),
              (s*37,-12,45),(s*37,-12,73)],14,6)
        cord(m,GOLD,.66,[(0,-15.27,32),(s*20,-15.27,32),(s*30,-15.27,35),
              (s*37,-15.27,45),(s*37,-15.27,73)],8,6)
        m.rod(SILVER,(s*29,-12,73),(s*39,-12,73),3.91,20)
        m.rod(BLACK,(s*35,-12,73),(s*42,-12,73),6.2,24)
        m.rod(GOLD,(s*41,-12,73),(s*43,-12,73),4.8,18)
        m.rod(TEAL,(s*42,-12,73),(s*45,-12,73),3.36,18)
    # Fermo, otto viti e lente a gradini concentrici.
    disc(m,BLACK,0,15.46,73,30.11,2.1,72)
    for slot,d,r,a,h in ((TEAL,17,30.2,24.41,2.41),(GOLD,18.35,27.23,24.04,1.64),
                         (DARK,19.5,24.39,21.63,1.91),(SILVER,20.39,22.54,21.6,1.12)):
        ring(m,slot,0,d,73,r,a,h,80)
    for i in range(8):
        t=tau*(i+.5)/8
        screw(m,28.56*cos(t),18.21,73+28.56*sin(t),1.13,13*i)
    disc(m,OCHRE,0,17,73,21.8,1.6,72)
    for j in range(8):
        r=21.52-j*2.18
        d=18.94+j*.17
        ring(m,CHINA if j<3 else LAMP,0,d,73,r,r-1.94,1.24,72)
        ring(m,GOLD if j<4 else CHINA,0,d+.44,73,r-1.84,r-2.23,.62,72)
    turn(m,LAMP,0,73,[(18,4.52),(20.79,4.29),(21.72,3.13),(22.07,1.21)],48)
    for k in range(4):
        shutter(m,k)
    # Il cavo segue il gomito e si appoggia sulla mensola.
    disc(m,DARK,-28,8,55,3.7,6,16)
    cord(m,BLACK,1.18,[(-28,-11,56),(-38,-10,52),(-48,-12,35),(-48,-14,12),
                      (-42,-15,2.9),(-32,-13,1.91),(-26,-8,3)],12,9)
    for i in range(4):
        m.rod(DARK,(-36-i*1.14,-10,53.42-i),(-37-i*1.14,-10,52.73-i),1.91,14)
