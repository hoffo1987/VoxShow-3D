"""Terminale della regia. Monitor da 27 pollici, appoggi e cablaggio integrati."""

import sys
from math import cos, sin, tau
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import export_model
from regia import DARK, GOLD, PAPER, RUBBER, WOOD
from terminale import HIDE, Terminal, generate
from telaio_pc import faceplate, outline, support
from prese_pc import housing


def seam(m,cx,cy,w,d,r,level,radius):
    """Impuntura a due aghi. Il filo entra nella pelle a entrambe le estremità."""
    portions=(w-2*r,tau*r/4,d-2*r,tau*r/4)*2
    length=sum(portions)
    def xy(t):
        t=t%length
        for i,k in enumerate(portions):
            a=i//2*tau/4
            if t<=k:
                x,y=cos(a),sin(a)
                if i%2==0:
                    u,v=t-k*.5,-(d if i%4==0 else w)*.5
                else:
                    u=(w if i%4==1 else d)*.5-r+r*sin(t/r)
                    v=-(d if i%4==1 else w)*.5+r-r*cos(t/r)
                return u*x-v*y,v*x+u*y
            t-=k
    count=round(length/.43)
    for j in range(count):
        stitch=[]
        for f,h in ((.05,-.055),(.16,.003),(.48,.017),(.79,.002),(.9,-.055)):
            x,y=xy((j+f)*length/count)
            stitch.append((x+cx,y+cy,level(x,y)+h,radius))
        m.tube(PAPER,stitch,6)


def cushions(m):
    # La corona del cuscinetto sporge dal noce al centro e scende sul bordo.
    x,y=-4,-30.08
    m.box(RUBBER,(x,y,.11),(36.14,6.32,.22),1.22,.082,9)
    m.box(WOOD,(x,y,.677),(36.53,6.81,1.128),1.42,.344,10)
    m.box(DARK,(x,y,1.214),(35.16,5.921,.222),1.159,.105,9)
    def crown(u,v):
        return 1.818-.232*(v/2.87)**2-.074*(u/17.51)**8
    layers=[]
    for a,h in ((0,1.176),(.031,1.42),(.136,1.52),(.28,0),(.466,0),(.79,0),
                (1.376,0),(1.872,0),(2.423,0),(2.765,0)):
        layers.append([(x+u,y+v,h or crown(u,v)) for u,v in
                       outline(34.991-2*a,5.763-2*a,max(.076,1.152-a),14)])
    m.loft(HIDE,layers)
    seam(m,x,y,33.947,4.729,.718,crown,.0342)
    m.collision((x,y,.9),(36.53,6.81,1.8))
    # Tappetino con costa tinta e filetto ripiegato all'esterno.
    x,y=24.7,-17.243
    m.box(RUBBER,(x,y,.113),(16.3,19.193,.226),2.43,.092,14)
    m.box(DARK,(x,y,.209),(16.275,19.174,.159),2.4,.071,14)
    m.box(HIDE,(x,y,.299),(16.208,19.091,.202),2.365,.093,14)
    seam(m,x,y,15.46,18.336,2.104,lambda u,v:.396,.027)
    for i,l in enumerate((.33,.704,1.19,.603,1.398,.881,.406)):
        m.box(GOLD,(x+4.622+(i-3)*.361,y+7.437,.402),(.184,l,.046),.091,.021,5)
    m.collision((x,y,.2),(16.3,19.193,.4))


def build(name,fabric_folder=None,sections=None):
    if fabric_folder:
        generate(fabric_folder)
    m=Terminal()
    for part in (cushions,support,housing,faceplate):
        start=len(m.vertices)
        part(m)
        if sections is not None:
            sections[part.__name__]=range(start,len(m.vertices))
    m.collision((0,0,.92),(32,21,1.84))
    m.collision((0,4.75,12.57),(9,3.3,21.46))
    m.collision((0,-1.14,30),(63,4.12,39))
    m.collision((0,2.78,29),(43,3.58,26))
    return m.complete(name,390000)


if __name__=="__main__":
    export_model(__file__,build,with_textures=True)
