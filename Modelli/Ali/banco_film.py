"""Ferramenta della cabina. Quote in centimetri, profondità positive verso chi guarda."""

import sys
from math import cos, sin, tau, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


NUT, OAK, GOLD, DARK = "MI_Noce", "MI_Legno", "MI_Ottone", "MI_Metallo"
BLACK, LAMP, PAPER, SILVER = "MI_Schermo", "MI_Opale", "MI_Avorio", "MI_Alluminio"
TEAL, RED, YELLOW = "MI_Smalto", "MI_Argilla", "MI_Miele"
FELT, WINE, ENAMEL = "MI_Tela", "MI_Parete", "MI_Petrolio"
CHINA, LACQUER, OCHRE = "MI_Ceramica", "MI_InOnda", "MI_Ocra"


def plate(m, slot, x, d, z, width, height, thickness, radius=0, roll=0, n=3, angle=0):
    m.box(slot, (x,-d,z), (width,height,thickness), radius, roll, n, (90,-angle,0))


def disc(m, slot, x, d, z, radius, length, n=24):
    m.rod(slot,(x,-d,z),(x,-d-length,z),radius,n)


def ring(m, slot, x, d, z, outer, inner, length, n=32):
    m.collar(slot,(x,-d,z),(0,1,0),outer,inner,length,n)


def turn(m, slot, x, z, profile, n=32):
    m.tube(slot, [(x,-d,z,r) for d,r in profile], n)


def screw(m, x, d, z, size=.7, angle=27):
    turn(m,GOLD,x,z,[(d-.12,size),(d+.22,size),(d+.34,size*.76)],12)
    plate(m,DARK,x,d+.341,z,size*1.14,size*.24,.046,angle=angle)


def frame(m, slot, x, z, width, height, corner, section, n=6):
    """Listello piegato sui quattro raccordi. Ogni coppia è rientro, profondità."""
    def rim(inset, depth):
        return [(x+sx*(width/2-corner)+(corner-inset)*cos(t),
                 -depth,z+sz*(height/2-corner)+(corner-inset)*sin(t))
                for i,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
                for t in ((i+j/n)*pi/2 for j in range(n+1))]
    start = len(m.faces)
    m.loft(slot,[rim(*p) for p in section],True,closed=True)
    for k,(a,b) in enumerate(section):
        if b==section[(k+1)%len(section)][1]:
            at = start+k*4*(n+1)
            m.surface[at:at+4*(n+1)] = [(slot,False)]*4*(n+1)


def lining(m, slot, x, z, width, height, radius, d, border=1.65):
    frame(m,slot,x,z,width,height,radius,[(0,d-.61),(0,d-.21),
          (.22,d),(border-.22,d),(border,d-.21),(border,d-.61)])


def plaque(m,x,d,z,w,h,body=PAPER):
    """Il piano del testo è a quota d verso il corridoio."""
    plate(m,GOLD,x,d-.73,z,w,h,1.34,1.86,.19)
    plate(m,body,x,d-.11,z,w-1.6,h-1.6,.22,1.21)
    for s in (-1,1):
        screw(m,x+s*(w/2-2.37),d,z,.52,29*s)


def faceted(m,slot,d,outline,thickness=.45):
    # Le figure della serigrafia sono piccoli solidi con il fronte verso −Y.
    if sum(u*z-v*x for (u,v),(x,z) in zip(outline[-1:]+outline[:-1],outline)) < 0:
        outline = outline[::-1]
    m.loft(slot,[[(x,-y,z) for x,z in outline] for y in (d-thickness,d)],False)


def star(m,x,d,z,r):
    faceted(m,GOLD,d,[(x+r*.74*cos(t)**3,z+r*sin(t)**3)
                       for t in (tau*i/20 for i in range(20))])
