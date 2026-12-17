"""Ferramenta della cabina. Quote in centimetri, profondità positive verso chi guarda."""

import sys
from math import cos, sin, pi, tau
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


MESH = "MI_Risvolto"


def slope(m,start,depth,height,angle):
    """Inclina un insieme nel piano sagittale intorno a un asse orizzontale."""
    c,s = cos(angle*pi/180),sin(angle*pi/180)
    for v in m.vertices[start:]:
        v.y,v.z = -depth+v.y*c+v.z*s, height+v.z*c-v.y*s


def rounded(m,slot,x,z,profile,n=4,hollow=False):
    """Cassa, guarnizione o cuffia ottica. Sezioni in ordine dal fondo."""
    sections=[]
    for d,w,h,r in profile:
        sections.append([(x+a*(w*.5-r)+r*cos(t),-d,z+b*(h*.5-r)+r*sin(t))
                         for k,(a,b) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
                         for t in ((k+j/n)*pi*.5 for j in range(n+1))])
    first=len(m.faces)
    m.loft(slot,sections,True,closed=hollow)
    for i,section in enumerate(profile if hollow else profile[:-1]):
        if section[0]==profile[(i+1)%len(profile)][0]:
            for j in range(4*(n+1)):
                m.surface[first+4*i*(n+1)+j]=(slot,False)


def cord(m,slot,r,points,n=8,steps=4):
    """Raccordo cubico passante per i centri dei pressacavi."""
    path=[]
    for j in range(len(points)-1):
        a,b,c,d=[points[min(len(points)-1,max(0,k))] for k in range(j-1,j+3)]
        for k in range(steps):
            t=k/steps
            p=[]
            for w,x,y,z in zip(a,b,c,d):
                p.append(x+.5*t*(y-w+t*(2*w-5*x+4*y-z+t*(3*x-3*y+z-w))))
            path.append((*p,r))
    m.tube(slot,path+[(*points[-1],r)],n)


def knurl(m,slot,x,z,d,r,h,count=24):
    """Ghiera a presa zigrinata, con facce piane sulle coste."""
    sections=[]
    for t,dr in ((0,-.17),(.21,0),(h-.21,0),(h,-.17)):
        sections.append([(x+rad*cos(a),-d-t,z+rad*sin(a))
                         for k in range(2*count)
                         for a,rad in [(k*pi/count,r+dr-(k%2)*.24)]])
    m.loft(slot,sections,False)


def port(m,x,d,z,r=1.6):
    """Presa audio a tre poli, flangia e contatti isolati."""
    disc(m,BLACK,x,d-.21,z,r,.79,16)
    ring(m,SILVER,x,d+.62,z,r*.97,r*.78,.59,16)
    for a in (pi/2,7*pi/6,11*pi/6):
        disc(m,SILVER,x+.44*r*cos(a),d+.41,z+.44*r*sin(a),.12*r,.39,7)
