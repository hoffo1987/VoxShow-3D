"""Ferramenta della cabina. Quote in centimetri, profondità positive verso chi guarda."""

import sys
from math import cos, sin, pi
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
    turn(m,SILVER,x,z,[(d-.12,size),(d+.22,size),(d+.34,size*.76)],12)
    plate(m,DARK,x,d+.341,z,size*1.14,size*.24,.046,angle=angle)


def plaque(m,x,d,z,w,h,body=PAPER):
    """Cartellino infilato nel regolo, piano della scritta alla profondità d."""
    plate(m,DARK,x,d-.78,z,w,h,1.37,.52,.16)
    plate(m,body,x,d-.15,z,w-.78,h-.63,.3,.28)
    for s in (-1,1):
        plate(m,SILVER,x,d+.02,z+s*(h*.5-.3),w,.54,.39,.14)


def grip(m,x,d,z,length,slot=NUT):
    """Maniglia tubolare di un cassetto, montata su due boccole."""
    for s in (-1,1):
        a=x+s*length*.5
        disc(m,DARK,a,d-.24,z,1.88,.84,14)
        disc(m,SILVER,a,d+.42,z,1.05,3.8,14)
        m.rod(DARK,(a-1.11,-d-4,z),(a+1.11,-d-4,z),1.46,14)
    m.rod(slot,(x-length*.5,-d-4,z),(x+length*.5,-d-4,z),1.22,16)


def marking(m,x,d,z,width,slot=BLACK):
    """Righe corte per schede di archivio e appunti."""
    for k,f in enumerate((.52,.94,.71)):
        plate(m,slot,x+width*(f-.93)*.5,d,z+1.01-k*.92,width*f,.32 if k else .56,.15)


def faceted(m,slot,d,outline,thickness=.45):
    # Le figure della serigrafia sono piccoli solidi con il fronte verso −Y.
    if sum(u*z-v*x for (u,v),(x,z) in zip(outline[-1:]+outline[:-1],outline)) < 0:
        outline = outline[::-1]
    m.loft(slot,[[(x,-y,z) for x,z in outline] for y in (d-thickness,d)],False)


def tilt(m, start, x, y, z, angle):
    """Posa un gruppo locale inclinato sul piano frontale."""
    c,s = cos(angle*pi/180),sin(angle*pi/180)
    for v in m.vertices[start:]:
        v.x,v.y,v.z = x+v.x*c-v.z*s,y+v.y,z+v.x*s+v.z*c
