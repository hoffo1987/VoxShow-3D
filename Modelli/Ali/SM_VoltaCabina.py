"""Ala della cabina. Plafoniere a vetri affiancati e feritoie da proiettore."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from volta import (CENTRES, DARK, GOLD, NUT, OAK, OPAL, STRIP,
                   export_static, finish, frame, pad, rivet, vault)


def lens(m, x, y, length, width, radius, depth):
    # La battuta in bronzo arriva fino alla piega del vetro.
    pad(m,DARK,x,y,13.55,length+7,width+7,3.8,radius+3.5,.71,6)
    pad(m,GOLD,x,y,15.48,length+3.2,width+3.2,1.52,radius+1.6,.41,6)
    pad(m,OPAL,x,y,(16+depth)/2,length,width,depth-16,radius,2.1,7)


def projector(m, x, long):
    # Piastra a gradini. Le spalle lignee si allungano in direzione
    # del corridoio e nascondono l'attacco del corpo lampada.
    length,width,radius = (179,109,18) if long else (147,121,22)
    for sign in (-1,1):
        for k in (0,1,2):
            l = 34.8 if k==2 else 11.8
            u = x+sign*(length/2+45-12*k-l/2)
            pad(m,NUT,u,0,4.92,l,21+22*k,3.12,3.8,.62,3)
            pad(m,OAK,u,0,6.62,l-4,16+22*k,1.06,3.15,.27,3)
            pad(m,GOLD,u+sign*(l/2-5.9),0,7.26,1.81,10+22*k,.66,.82,.22,2)
    pad(m,DARK,x,0,5.68,length,width,4.41,radius,.81,8)
    pad(m,STRIP,x,0,8.46,length-9,width-9,1.68,radius-4.5,.51,8)
    pad(m,NUT,x,0,10.96,length-6,width-6,3.82,radius-3,.62,8)
    frame(m,GOLD,x,length-8,width-8,radius-4,[(0,12.37),(2.21,12.37),
          (2.21,13.31),(1.81,13.68),(.44,13.68),(0,13.34)],7)
    pad(m,DARK,x,0,13.37,length-13,width-13,1.69,radius-6.5,.46,7)
    if long:
        # Tre vetri paralleli, sfalsati come le tre lame di un otturatore.
        for k in (-1,0,1):
            lens(m,x,k*27,127-22*abs(k),19.33,9.54,22.72-1.86*abs(k))
        for sign in (-1,1):
            u = x+sign*72.92
            pad(m,NUT,u,0,14.61,10.56,68,1.73,5.2,.45)
            for k in range(-3,4):
                pad(m,STRIP,u,k*8.15,15.38,4.12,5.36,.97,1.17,.23,2)
            for k in (-1,1):
                rivet(m,u,k*36.46,14.21,1.38,23+sign*k*35)
    else:
        # Doppia finestra trasversale. Il ponte nel mezzo è ispezionabile.
        for sign in (-1,1):
            lens(m,x+sign*27.52,0,39.12,89,13.55,22.14)
            u = x+sign*58.56
            for k in range(-3,4):
                pad(m,OAK,u,9.17*k,14.93,10.56,6.59,2.36,2.14,.62,2)
                pad(m,STRIP,u,9.17*k,16.18,7.92,4.03,.96,1.1,.26,2)
            for k in (-1,1):
                rivet(m,x+sign*56.1,41.08*k,14.21,1.34,17+41*k)
        pad(m,NUT,x,0,15.41,12.04,91,3.26,5.89,.81,5)
        for k in (-1,0,1):
            pad(m,GOLD,x+k*3.35,0,17.19,1.46,71-11*abs(k),.92,.66,.26)
        for sign in (-1,1):
            rivet(m,x,sign*40.46,17.04,1.37,sign*27)


def build(name):
    m = vault(True)
    for i,x in enumerate(CENTRES):
        projector(m,x,i==1)
    return finish(m,name)


if __name__ == "__main__":
    export_static(__file__,build)
