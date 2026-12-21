"""Occhiali piegati sulla rivista. Montatura pantos in acetato, ponte a chiave e aste curve."""

from math import cos, sin, tau, exp
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import export_model
from banco_regia import Desk, FRAME, generate
from regia import GOLD, DARK, STEEL


def rim(side,i,offset=0):
    a=tau*i/96
    u,v=cos(a),sin(a)
    # La corona è meno tonda del bordo inferiore. Il fianco si allarga alle cerniere.
    x=side*3.234+(2.274+offset)*u*(1+.068*v)
    y=-.034+(1.974+offset)*v+.132*max(0,v)**2*u*u
    return x,y


def arch(x,y):
    return 1.038-.0088*x*x+.016*y


def lenses(m,slot):
    """Due gusci ottici separati per la scena trasparente di Blender."""
    for side in (-1,1):
        rings=[]
        for scale,dz in ((.09,.043),(.32,.031),(.61,-.019),(.84,-.081),
                         (1.004,-.144),(1.008,.015),(.91,.058),(.78,.114),
                         (.62,.158),(.43,.201),(.23,.222),(.09,.228)):
            ring=[]
            for i in range(96):
                x,y=rim(side,i)
                x=side*3.234+(x-side*3.234)*scale
                y*=scale
                ring.append((x,y,arch(x,y)+dz))
            rings.append(ring)
        m.loft(slot,rings)


def arm(m,side):
    # Aste ripiegate in successione. Nel tratto incrociato corrono su due quote.
    h=-.071 if side>0 else .282
    profiles=[]
    for x,y,z,w,d in ((6.17,1.29,.524,.338,.131),(5.94,1.29,.508,.357,.144),
                      (5.49,1.29,.421,.336,.135),(4.57,1.267,h+.061,.28,.121),
                      (3.61,1.208,h,.218,.109),(1,1.156,h,.186,.106),
                      (-2.03,1.025,h,.181,.113),(-2.87,.925,h,.19,.117),
                      (-3.38,.704,h,.222,.132),(-3.81,.274,h,.267,.151),
                      (-4.213,-.394,h,.315,.16),(-4.547,-.97,h,.324,.169),
                      (-4.72,-1.288,h,.261,.15),(-4.79,-1.407,h,.143,.126),
                      (-4.827,-1.468,h,.06,.052)):
        k=max(0,min(1,(-x-2.8)/1.46))
        if side<0:
            z-=(h+.071)*k
        profiles.append([(side*(x-.85*k*w*cos(a)),y+(1-k*.5)*w*cos(a),z+d*sin(a))
                         for a in (i*tau/16 for i in range(16))])
    m.loft(FRAME,profiles[::-1] if side>0 else profiles)
    # Cerniera a tre nocche, codolo incassato e testa con taglio.
    x=6.056*side
    m.box(GOLD,(side*5.732,1.279,.555),(.772,.281,.119),.095,.033,5)
    for i in range(3):
        y=1.285+(i-1)*.178
        m.rod(STEEL if i==1 else GOLD,(x,y-.085,.551),(x,y+.085,.551),.157,20)
    m.rod(GOLD,(x,1.53,.551),(x,1.59,.551),.113,18)
    m.box(DARK,(x,1.592,.551),(.154,.019,.027),rotation=(0,32,0))
    for j in (0,1):
        u=side*(5.69+.246*j)
        m.rod(STEEL,(u,1.287,.686),(u,1.287,.948),.061,16)
        m.rod(GOLD,(u,1.287,.944),(u,1.287,.955),.043,16)


def build(name,fabric_folder=None):
    if fabric_folder:
        generate(fabric_folder,'eyewear')
    m=Desk()
    for side in (-1,1):
        rings=[]
        for scale,dz in ((.0,-.157),(.14,-.207),(.77,-.207),(.956,-.157),
                         (1.,-.092),(1.,.092),(.95,.163),(.809,.204),
                         (.187,.204),(.052,.166),(0.,.108)):
            ring=[]
            for i in range(96):
                a=tau*i/96
                weight=.267+.147*max(0,sin(a))+.41*exp(-((cos(a)*side-.79)**2+(sin(a)-.61)**2)*13)
                x,y=rim(side,i,weight*scale)
                ring.append((x,y,arch(x,y)+dz))
            rings.append(ring)
        m.loft(FRAME,rings,closed=True)
        m.box(FRAME,(side*5.654,1.285,.727),(1.104,.783,.368),.363,.11,10)
        m.tube(FRAME,[(side*x,y,z,r) for x,y,z,r in
                ((.845,-.111,.971,.159),(.918,-.246,.761,.198),(1.057,-.55,.628,.234),
                 (1.253,-.94,.584,.176),(1.422,-1.103,.719,.086))],20)
        arm(m,side)
    rings=[]
    for i in range(33):
        x=(i/16-1)*1.316
        y=.856-.535*(x/1.316)**2
        w=.178+.211*(x/1.316)**4
        rings.append([(x,y+w*cos(a),1.032+.188*sin(a)) for a in (j*tau/24 for j in range(24))])
    m.loft(FRAME,rings)
    m.collision((0,0,.7),(13,5,1.4))
    return m.complete(name,51000)


if __name__=='__main__':
    export_model(__file__,build,with_textures=True)
