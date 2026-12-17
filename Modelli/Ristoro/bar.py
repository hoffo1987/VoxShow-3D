"""Ferramenta e porcellane del bar. Quote in centimetri, fronte verso −Y."""

from math import cos, sin, tau, radians
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static

NUT, OAK, GOLD = "MI_Noce", "MI_Legno", "MI_Ottone"
DARK, BLACK, SILVER = "MI_Metallo", "MI_Schermo", "MI_Alluminio"
TEAL, SEA, RUST = "MI_Petrolio", "MI_Smalto", "MI_Argilla"
OCHRE, HONEY, RED = "MI_Ocra", "MI_Miele", "MI_InOnda"
IVORY, PAPER, GLOW = "MI_Ceramica", "MI_Avorio", "MI_Opale"
WEAVE, FELT = "MI_Parete", "MI_Tela"


class Bar(Model):
    def front(self,slot,x,y,z,w,h,d,r=0,b=0,a=0,n=2):
        self.box(slot,(x,y,z),(w,h,d),r,b,n,(90,-a,0))

    def wheel(self,slot,x,y,z,r,d,n=20):
        self.rod(slot,(x,y,z),(x,y-d,z),r,n)

    def knob(self,slot,x,z,profile,n=20):
        self.tube(slot,[(x,y,z,r) for y,r in profile],n)

    def post(self,slot,x,y,profile,n=20):
        self.loft(slot,[[(x+r*cos(a),y+r*sin(a),h)
                         for a in (i*tau/n for i in range(n))] for h,r in profile])

    def pin(self,x,y,z,size=.71,angle=28):
        self.knob(SILVER,x,z,[(y+.12,size),(y-.21,size),(y-.32,size*.83)],12)
        self.front(DARK,x,y-.34,z,1.32*size,.29*size,.09,a=angle)

    def wrap(self,slot,x,y,z,outer,inner,h,n=24):
        self.collar(slot,(x,y,z),(0,0,1),outer,inner,h,n)

    def yaw(self,start,x,y,angle):
        a=radians(angle)
        for v in self.vertices[start:]:
            u,w=v.x-x,v.y-y
            v.x,v.y=x+u*cos(a)-w*sin(a),y+u*sin(a)+w*cos(a)

    def pipe(self,slot,r,path,n=8):
        self.tube(slot,[(*p,r) for p in path],n)

    def mug(self,x,y,z,slot=IVORY,angle=0,coffee=False,n=18):
        # Bordo risvoltato, smalto interno e manico a sezione tonda.
        start=len(self.vertices)
        self.post(slot,x,y,[(z,2.4),(z+.74,2.59),(z+1.6,3.54),(z+3,4.11),
                 (z+5.73,4.56),(z+6.01,4.47),(z+6.08,4.16),(z+5.7,3.91),
                 (z+2.67,3.42),(z+1.14,2.26)],n)
        self.wrap(TEAL if slot==IVORY else IVORY,x,y,z+4.96,4.54,4.21,.43,n)
        self.pipe(slot,.53,[(x+dx,y,z+h) for dx,h in ((3.91,4.61),(5.23,4.91),
                  (6.2,4.62),(6.51,3.91),(6.42,3.2),(5.61,2.31),(3.36,1.68))])
        if coffee:
            self.post(OCHRE,x,y,[(z+4.67,3.87),(z+4.9,3.91)],24)
            self.post(NUT,x,y,[(z+4.85,3.47),(z+4.97,3.34)],24)
        self.yaw(start,x,y,angle)

    def handle(self,x,y,z,w):
        for s in (-1,1):
            self.wheel(DARK,x+s*w/2,y+.46,z,1.67,1.21,12)
            self.wheel(GOLD,x+s*w/2,y-.46,z,1.02,3.61,12)
        self.rod(GOLD,(x-w/2-1.11,y-3.68,z),(x+w/2+1.11,y-3.68,z),1.21,12)
