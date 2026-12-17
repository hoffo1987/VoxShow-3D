"""Ala del ristoro. Due plafoniere ellittiche sotto il feltro petrolio."""

import sys
from math import cos, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from volta import (CENTRES, DARK, ENAMEL, GOLD, NUT, OAK, OPAL, STRIP,
                   export_static, finish, moulding, pad, rivet, vault)


def lantern(m, x, wide):
    # La prima è quasi circolare, la seconda ha il vetro più allungato.
    a,b = (88,56) if wide else (69,66)
    n = 72

    def turn(slot, profile, hollow=False):
        rings = [[(x+(a-inset)*cos(i*tau/n),(b-inset)*sin(i*tau/n),-d)
                  for i in range(n)] for inset,d in profile]
        moulding(m,slot,rings,hollow)

    # La corona retroilluminata resta visibile fra mensola e coppa.
    for sign in (-1,1):
        for k in (-1,0,1):
            length = (56 if k==0 else 41) - (8 if wide else 0)
            u = x+sign*(a-11+length/2)
            pad(m,NUT,u,10*k,4.92,length,7.34,2.93,3.54,.59,4)
            pad(m,GOLD,u,10*k,6.41,length-4,2.43,.83,1.17,.23,3)
    turn(NUT,[(1.4,7.17),(.42,6.88),(0,6.24),(0,4.39),(.54,3.46)])
    turn(GOLD,[(2,7.46),(1.57,7.22),(1.57,7.01)])
    turn(STRIP,[(6.32,9.19),(5.65,8.48),(5.65,7.65),(6.16,7.35)])
    turn(ENAMEL,[(8.62,12.41),(7.52,12.19),(6.91,11.46),(6.91,9.74),
                 (7.36,9.13),(8.44,8.91)])
    turn(GOLD,[(7.2,9.86),(8,9.86),(8,11.35),(7.1,11.35),
               (6.61,11.05),(6.61,10.19)],True)
    # La battuta interna è realmente forata. Il vetro esce dal collare.
    turn(GOLD,[(15.37,12.19),(17.58,12.19),(17.58,13.47),(17.04,13.96),
               (15.94,13.96),(15.37,13.62)],True)
    turn(OPAL,[(24.13,18.64),(21.72,18.41),(20.07,17.74),
               (18.71,16.62),(17.67,15.11),(17.32,13.43),(17.32,12.16)])
    for i in range(8):
        t = i*tau/8
        u,v = x+(a-11.82)*cos(t),(b-11.82)*sin(t)
        rivet(m,u,v,12.41,1.28,37*i+14)
    if wide:
        # Ponte con inserti di noce alle estremità e due nastri paralleli.
        for k in (-1,0,1):
            length = 88 if k else 115
            y = k*7.58
            pad(m,DARK,x,y,19.28,length,4.44,1.83,2.15,.42,4)
            pad(m,GOLD,x,y,20.18,length-2.9,2.92,.8,1.41,.24,4)
            pad(m,NUT,x,y,20.64,length-9.2,1.82,.64,.87,.21,3)
    else:
        # Due cerchi concentrici sospesi da quattro graffe. Il vetro piano
        # sotto il risvolto fornisce la battuta per tutte e quattro.
        for sign in (-1,1):
            for angle in (0,90):
                pad(m,DARK,x+(32*sign if not angle else 0),29*sign if angle else 0,
                    18.97,16,2.69,1.04,1.24,.32,angle=angle)
        for k in (31.7,39.16):
            turn(GOLD,[(k,19.21),(k+1.6,19.21),(k+1.6,20.28),
                       (k+1.29,20.6),(k+.36,20.6),(k,20.29)],True)
    m.tube(OAK if wide else NUT,
           [(x,0,-18.48,10.38),(x,0,-20.3,10.38),(x,0,-21.3,9.55)],32)
    m.tube(GOLD,[(x,0,-21.17,8.16),(x,0,-21.93,7.81),
                 (x,0,-22.47,6.41),(x,0,-22.64,5.08)],32)
    m.rod(ENAMEL,(x,0,-22.52),(x,0,-22.85),4.61,32)


def build(name):
    m = vault(False)
    for i,x in enumerate(CENTRES):
        lantern(m,x,i==1)
    return finish(m,name)


if __name__ == "__main__":
    export_static(__file__,build)
