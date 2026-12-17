"""Ala cabina. Lampade lineari su due isole fonoassorbenti inclinate."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from volta import (BLACK, CLAY, DARK, FELT, GOLD, GREEN, INK, OPAL, SEAT,
                   SILVER, ceiling, cloud, diffuser, export_static, finish,
                   lead, pad, position, register, suspension)


def pendant(m, x, angle, length, drop, casing, cells):
    first = len(m.vertices)
    cloud(m, INK if casing==GREEN else FELT, length/2+22,50,SEAT,18)
    # Il cavo di alimentazione entra nell'estruso attraverso un pressacavo.
    half = length/2
    for s in (-1,1):
        suspension(m,s*(half-12),0,SEAT,drop)
    lead(m,-half+19,0,1.2,-8.6,drop)
    pad(m,BLACK,0,0,drop+.69,length-1.6,11.8,1.38,1.2,.34,4)
    pad(m,casing,0,0,drop+4.5,length,14.4,7.23,1.78,.74,5)
    pad(m,DARK,0,0,drop+8.08,length-.81,13.51,1.22,1.8,.39,4)
    pad(m,OPAL,0,0,drop+8.93,length-3.52,11.31,2.38,3.47,.84,5)
    # Diaframmi antiabbagliamento ricurvi: sul bordo della lente rientrano
    # nella sede metallica. Rimane il bianco continuo visto di sbieco.
    for k in range(1,cells):
        u = -(half-2.65)+(length-5.3)*k/cells
        m.tube(DARK,[(u,v,-drop-z,.224) for v,z in
                     ((-5.85,8.48),(-5.84,9.42),(-5.6,9.96),(-5.06,10.24),
                      (5.06,10.24),(5.6,9.96),(5.84,9.42),(5.85,8.48))],8)
    for s in (-1,1):
        # Sportello di ispezione, viti a filo e feritoie di raffreddamento.
        u = s*half
        pad(m,BLACK,u,0,drop+4.39,.68,11.46,5.79,.32,.13,2)
        for k in range(-2,3):
            pad(m,DARK,u+s*.36,1.14*k,drop+4.39,.28,.46,3.51,.124,.08,2)
        for j in (-1,1):
            m.rod(SILVER,(u,j*4.38,-drop-4.39),(u+.54*s,j*4.38,-drop-4.39),.52,12)
            pad(m,BLACK,u+.56*s,j*4.38,drop+4.39,.13,.61,.09)
            pad(m,GOLD,s*(half-2.3),j*7.21,drop+4.47,.56,.14,5.42)
    position(m,first,x,0,angle)


def build(name):
    m = ceiling()
    diffuser(m,-328,-45,79,67,13,False)
    diffuser(m,53,55,64,76,-14,False)
    for x,y,a,b,d,angle,mat in ((-245,96,33,49,12,17,CLAY),
                                (-34,-85,32,52,10.2,-8,INK),
                                (246,-126,60,21,13,-4,CLAY),
                                (338,127,61,21.5,9.9,2,INK)):
        first = len(m.vertices)
        cloud(m,mat,a,b,d,11)
        if x == -34:
            register(m,d,False)
        position(m,first,x,y,angle)
    pendant(m,-126,74,164,29.3,GREEN,25)
    pendant(m,291,-68,122,26.24,DARK,17)
    return finish(m,name)


if __name__ == "__main__":
    export_static(__file__,build)
