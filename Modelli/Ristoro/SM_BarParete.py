"""Fondale attrezzato, credenza e pensili illuminati."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bar import (Bar, export_static, NUT, OAK, DARK, BLACK, SILVER, GOLD, TEAL, SEA, IVORY, GLOW)


def sideboard(m):
    m.box(BLACK,(102,447,9),(480,66,18),2.71,.83)
    m.box(NUT,(102,445,49),(490,73,81),2.54,.71)
    m.front(DARK,102,407.84,49,478,76,3.54,1.31,.43)
    for k in range(8):
        x=-106.25+59.5*k
        for z,h in ((39,53),(76.5,20)):
            m.front(TEAL if h>40 else OAK,x,405.44,z,58.8,h,3.71,1.26,.34)
            m.handle(x,403.67,z+(.17*h),24)
    m.box(DARK,(102,441,89),(496,78,3),1.27,.38)
    m.box(IVORY,(102,441,92.5),(500,82,5),2.61,.71)
    m.box(NUT,(102,472,103),(496,14,18),1.31,.54)
    for x in (-65,18,142,201,321):
        m.front(DARK,x,464.46,102,24,10.33,2.77,1.61,.41)
        for u in (-5.61,5.61):
            m.wheel(SILVER,x+u,463.21,102,3.64,.74)
            m.wheel(BLACK,x+u,462.56,102,3.1,.71)
            for s in (-1,1):
                m.wheel(GOLD,x+u+s*1.14,461.92,102,.41,.21,8)


def wall(m):
    # Le spalle dei pensili portano il cielino fino al bordo del piano.
    m.box(NUT,(102,477,164),(498,10,199),1.33,.41)
    for x in (-143,-23,174,346):
        m.box(NUT,(x,446,177),(8,72,168),1.38,.42)
        m.box(OAK,(x,410,178),(7.81,1.61,165),.63,.19)
    for x,w in ((-83,111),(260,163)):
        m.front(DARK,x,471.36,180,w,153,2.51)
        for j in range(14):
            m.front(OAK if j%5==1 else NUT,x+(j-6.5)*w/14,470,180,w/14-.41,153,3.41,.63)
    m.front(TEAL,75.5,470,182,188,153,5,1.56)
    # Piastrelle di maiolica dietro il gruppo caffè.
    for j in range(6):
        w=186/9
        for k in range(9):
            m.front(SEA if (j*7+k*3)%11==1 else TEAL,75.5+(k-4)*w,466.71,
                    118.14+12.21*j,w-.41,11.86,2.31,.78,.28)
    # Doghe verticali e targa per il nome del locale.
    m.front(DARK,75.5,466.4,222,188,62,2.71)
    for k in range(24):
        m.front(OAK if k%4==0 else NUT,75.5+(k-11.5)*7.76,464.1,222,7.53,62,3.91,.54,.22)
    m.front(DARK,75.5,459,222,169,35,7.47,2.64,.86,0,4)
    for s in (-1,1):
        m.front(GOLD,75.5,455.27,222+14.9*s,160,.87,.71,.26)
        m.wheel(GOLD,75.5+s*77,455.41,222,3.17,.77)
        m.wheel(GLOW,75.5+s*77,454.71,222,2.31,.81)
    m.box(NUT,(102,441,261),(503,82,12),2.71,.71)
    m.box(DARK,(102,404,256),(499,9,4.81),1.01,.36)
    for x,w in ((-83,106),(75.5,183),(260,159)):
        m.box(GLOW,(x,411,254.76),(w,6,1.84),.76,.21)


def shelf(m,x,w,z):
    # Staffa in ottone e costa in noce con luce di servizio.
    m.box(NUT,(x,448,z-2.41),(w,43,4.82),1.24,.41)
    m.box(GLOW,(x,436,z-4.91),(w-8,4,1.27),.72,.24)
    m.box(GOLD,(x,426.48,z-2.11),(w,.89,.73),.23,.1)
    for s in (-1,1):
        u=x+s*(w/2-4)
        m.box(DARK,(u,449,z-5.67),(2.77,39,2.11),.41,.14)
        m.pipe(GOLD,1.11,[(u,466,z-16),(u,456,z-15),(u,439,z-6)])


def build(name):
    m=Bar()
    sideboard(m)
    wall(m)
    for z in (174,219):
        shelf(m,-83,113,z)
    for z in (144,190,228):
        shelf(m,260,165,z)
    return m.finish(name,70000)


if __name__ == "__main__":
    export_static(__file__,build)
