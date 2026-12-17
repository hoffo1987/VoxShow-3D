"""Ala ristoro. Sospensioni ad anello della sala, in scala per il passaggio."""

import sys
from math import cos, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from volta import (BLACK, CLAY, DARK, FELT, GOLD, INK, NUT, OPAL, SEAT,
                   ceiling, cloud, diffuser, export_static, finish, lead,
                   position, register, suspension)


def pendant(m, x, y, radius, drop, edge, phase):
    # Paraluce esterno ripiegato sui due bordi dell'opalina. Le distanze
    # sono riferite alla linea media della sospensione.
    def band(slot, section):
        n = 80 if radius>40 else 64
        start = len(m.faces)
        rings = [[(x+(radius+w)*cos(i*tau/n),y+(radius+w)*sin(i*tau/n),-drop-z)
                  for i in range(n)] for w,z in section]
        m.loft(slot,rings,closed=True)
        for k,(_,z) in enumerate(section):
            if z == section[(k+1)%len(section)][1]:
                j = start+n*k
                m.surface[j:j+n] = [(slot,False)]*n

    band(DARK,[(3.26,.45),(2.81,0),(-2.81,0),(-3.26,.45),(-3.26,4.27),
               (-2.96,4.61),(-2.33,4.61),(-2.33,3.8),(2.33,3.8),(2.33,4.61),
               (2.96,4.61),(3.26,4.27)])
    band(OPAL,[(2.34,3.66),(-2.34,3.66),(-2.34,4.79),(-2.09,5.1),
               (2.09,5.1),(2.34,4.79)])
    band(edge,[(3.43,.91),(3.18,.91),(3.18,3.47),(3.43,3.47)])
    band(GOLD,[(3.54,3.42),(3.2,3.42),(3.2,3.81),(3.54,3.81)])
    for k in range(3):
        t = phase+k*tau/3
        u,v = x+radius*cos(t), y+radius*sin(t)
        suspension(m,u,v,SEAT,drop)
    # Il pressacavo resta separato dalle tre funi portanti.
    t = phase+.21
    lead(m,x+radius*cos(t),y+radius*sin(t),-5.8*cos(t),-5.8*sin(t),drop)


def build(name):
    m = ceiling()
    # Dischi sfalsati nel piano e in altezza. L'anello più piccolo
    # è eccentrico e ha il proprio cavo di alimentazione.
    for x,y,a,b,d,mat in ((-122,3,84,76,SEAT,FELT),(295,-3,66,69,SEAT,INK),
                          (-226,96,44,47,10.5,CLAY),(-5,-73,42,61,13.8,INK),
                          (310,116,48,31,11.8,FELT),(236,-114,53,32,12.41,CLAY)):
        first = len(m.vertices)
        cloud(m,mat,a,b,d)
        if x == -5:
            register(m,d,True)
        position(m,first,x,y,0)
    diffuser(m,-330,-41,79,69,-12,True)
    diffuser(m,43,59,73,65,21,True)
    pendant(m,-126,0,50.7,30.36,NUT,.82)
    pendant(m,-130,4,30.5,36.69,BLACK,-.17)
    pendant(m,291,0,43.2,33.15,NUT,1.67)
    return finish(m,name)


if __name__ == "__main__":
    export_static(__file__,build)
