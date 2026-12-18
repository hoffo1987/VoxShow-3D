"""Computer integrato. Sagoma, griglie forate, snodi e dettagli della cornice."""

from math import cos, sin, tau
from mathutils import Vector
from regia import (
    AMBER, BLUE, COPPER, DARK, FRONT, GOLD, PAPER, RUBBER, STEEL, TEAL
)
from terminale import BOARD, DISPLAY


def outline(w,h,r,steps=9):
    for i,(u,v) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(steps+1):
            a=(i+j/steps)*tau/4
            yield u*(w/2-r)+r*cos(a),v*(h/2-r)+r*sin(a)


def bezel(m,slot,x,y,z,w,h,r,l,d,steps=9):
    """Cornice cava. Il bordo anteriore e quello interno sono spezzati a 45 gradi."""
    e=min(.045,l*.28,d*.30)
    path=((0,d),(0,e),(e,0),(l-e,0),(l,e),(l,d))
    m.loft(slot,[[(x+u,y+b,z+v) for u,v in outline(w-2*a,h-2*a,r-a,steps)]
                 for a,b in path],False,closed=True)


def screw(m,x,y,z,r=.178,sign=1):
    m.rod(RUBBER,(x,y-.025*sign,z),(x,y+.014*sign,z),r*1.21,24)
    m.tube(STEEL,[(x,y+sign*t,z,r*k) for t,k in ((.002,1),(.029,1),(.05,.81))],20)
    m.rod(DARK,(x,y+.044*sign,z),(x,y+.057*sign,z),r*.52,6)
    m.rod(RUBBER,(x,y+.054*sign,z),(x,y+.059*sign,z),r*.328,6)


def grille(m,cx):
    """Lamiera continua da 0,85 mm, fori con invito svasato su fondo nero."""
    p=.255
    nx,nz=51,7
    z=12.267
    m.box(RUBBER,(cx,-3.104,z),(13.51,2.095,.197),.29,.055,6,FRONT)
    bezel(m,STEEL,cx,-3.29,z,13.55,2.125,.213,.072,.126)
    ix={}
    def point(x,y,h):
        key=round(x,6),y,round(h,6)
        if key not in ix:
            ix[key]=len(m.vertices)
            m.vertices.append(Vector((x,y,h)))
        return ix[key]

    for i in range(nx):
        for j in range(nz):
            x,h=cx+(i-25)*p,z+(j-3)*p
            square=[]
            for a,b in ((1,1),(-1,1),(-1,-1),(1,-1)):
                for t in (0,1/3,2/3):
                    square.append((a*(1-t)-b*t,b*(1-t)+a*t))
            def contour(y,r=0):
                return [point(x+u*k,y,h+v*k) for u,v in square
                        for k in (r/(u*u+v*v)**.5 if r else p*.5,)]
            path=[contour(-3.278),contour(-3.278,.094),contour(-3.257,.073),
                  contour(-3.193,.073),contour(-3.193)]
            for k,(a,b) in enumerate(zip(path,path[1:])):
                for s in range(12):
                    t=(s+1)%12
                    m.face((a[s],a[t],b[t],b[s]),RUBBER if k==2 else DARK,k in (1,2))
            for s,edge in enumerate((j==nz-1,i==0,j==0,i==nx-1)):
                if edge:
                    a,b=path[-1],path[0]
                    for t in range(s*3,s*3+3):
                        u=(t+1)%12
                        m.face((a[t],a[u],b[u],b[t]),DARK)


def encoder(m,x,angle,metal):
    z=12.33
    m.rod(RUBBER,(x,-3.08,z),(x,-3.25,z),.87,48)
    m.collar(STEEL,(x,-3.222,z),(0,1,0),.847,.761,.096,48)
    m.tube(DARK,[(x,y,z,r) for y,r in ((-3.21,.666),(-3.32,.721),(-3.744,.721),(-3.815,.661))],48)
    for i in range(32):
        a=tau*i/32
        u,v=x+.721*sin(a),z+.721*cos(a)
        m.rod(DARK,(u,-3.334,v),(u,-3.719,v),.036,7)
    m.tube(metal,[(x,y,z,r) for y,r in ((-3.765,.682),(-3.839,.682),(-3.899,.622))],64)
    m.collar(metal,(x,-3.899,z),(0,1,0),.542,.527,.012,48)
    m.rod(RUBBER,(x+.215*sin(angle),-3.905,z+.215*cos(angle)),
          (x+.63*sin(angle),-3.905,z+.63*cos(angle)),.046,9)


def faceplate(m):
    # La battuta è arretrata di 2,75 mm rispetto alle scritte dinamiche di VoxDemoRoom.
    m.box(DARK,(0,-.967,30),(63,39,3.8),2.42,.51,14,FRONT)
    m.box(GOLD,(0,-.38,30),(63.028,39.028,.138),2.44,.05,12,FRONT)
    m.box(TEAL,(0,.24,30),(62.995,38.995,1.34),2.45,.42,14,FRONT)
    m.box(RUBBER,(0,-2.885,30),(62.183,38.18,.27),2.078,.101,13,FRONT)
    bezel(m,GOLD,0,-3.065,30,62.365,38.35,2.156,.098,.291,15)
    m.box(DARK,(0,-3.013,31),(61.167,35.04,.189),1.019,.063,10,FRONT)
    bezel(m,RUBBER,0,-3.234,31,60.665,34.415,.829,.248,.197,13)
    m.box(DISPLAY,(0,-3.115,31),(60,33.75,.22),.526,steps=15,rotation=FRONT)
    m.box(BOARD,(0,-3.058,12.23),(61.031,2.859,.152),1.264,.066,14,FRONT)
    for sign in (-1,1):
        grille(m,sign*20.095)
        screw(m,sign*29.464,-3.13,12.275,.135,-1)
    for i,length in enumerate((.34,.795,1.375,.809,1.57,.96,.417)):
        m.box(GOLD,(-11.49+(i-3)*.361,-3.181,12.28),(.205,length,.137),
              .1,.048,5,FRONT)
    for x,angle,metal in ((2.2,-.68,STEEL),(6.31,.13,GOLD),(10.43,.95,COPPER)):
        encoder(m,x,angle,metal)
    x,z=28.02,12.253
    m.rod(RUBBER,(x,-3.03,z),(x,-3.255,z),.897,48)
    m.collar(GOLD,(x,-3.228,z),(0,1,0),.815,.698,.19,48)
    m.rod(DARK,(x,-3.238,z),(x,-3.386,z),.642,48)
    m.tube(BLUE,[(x+.389*sin(a),-3.39,z+.389*cos(a),.045)
                 for a in (.637+j*(tau-1.274)/30 for j in range(31))],8)
    m.rod(BLUE,(x,-3.39,z+.088),(x,-3.39,z+.483),.05,9)
    # Obiettivo, spia e due fori microfonici allineati sopra l'area video.
    z=48.77
    m.box(RUBBER,(0,-3.046,z),(3.48,.614,.107),.29,.042,8,FRONT)
    for slot,r,d in ((STEEL,.276,3.116),(DARK,.237,3.136),(TEAL,.168,3.149),(RUBBER,.124,3.167)):
        m.rod(slot,(0,-3.092,z),(0,-d,z),r,36)
    m.rod(PAPER,(-.072,-3.159,z+.06),(-.072,-3.175,z+.06),.033,16)
    for sign in (-1,1):
        for n in range(4):
            t=sign*(.86+.155*n)
            m.rod(DARK,(t,-3.071,z),(t,-3.105,z),.05,12)
    m.rod(AMBER,(.512,-3.083,z),(.512,-3.107,z),.063,16)


def support(m):
    for x in (-12,12):
        for y in (-7.68,7.68):
            m.box(RUBBER,(x,y,.121),(3.95,2.21,.242),.968,.093,8)
    m.box(DARK,(0,0,.717),(31.982,20.87,1.065),3.72,.442,14)
    m.box(GOLD,(0,0,1.14),(31.819,20.767,.225),3.689,.089,12)
    m.box(TEAL,(0,0,1.391),(31.934,20.84,.447),3.77,.213,14)
    m.box(DARK,(0,0,1.598),(31.342,20.227,.202),3.469,.094,13)
    # Placca d'appoggio e scala di rotazione.
    for slot,r,z in ((RUBBER,6.105,1.768),(STEEL,5.977,1.812),(DARK,5.831,2.02)):
        m.rod(slot,(0,3.68,1.612),(0,3.68,z),r,80)
    for j in range(-14,15):
        a=j*.086
        d=6.911 if j%7==0 else 6.56
        m.rod(PAPER if j else COPPER,(6.22*sin(a),3.68-6.22*cos(a),1.708),
              (d*sin(a),3.68-d*cos(a),1.708),.032 if j else .069,6)
    m.box(COPPER,(0,-1.546,2.018),(.123,.928,.066),.061,steps=3)
    # Profilo del braccio con vera luce passante e labbro smussato in tutte le sezioni.
    def column(w,h,r,k):
        return [(x,4.76+.030*z+k,z+13.128) for x,z in outline(w,h,r,15)]
    profiles=((8.64,23.04,1.218,-1.103),(8.918,23.32,1.357,-.964),
              (8.918,23.32,1.357,.964),(8.64,23.04,1.218,1.103),
              (4.288,10.333,2.128,1.103),(3.982,10.027,1.975,.95),
              (3.982,10.027,1.975,-.95),(4.288,10.333,2.128,-1.103))
    first=len(m.faces)
    m.loft(DARK,[column(*v) for v in reversed(profiles)],False,closed=True)
    for i in (0,1,2):
        for j in range(64):
            m.surface[first+64*i+j]=(GOLD if i in (0,2) else RUBBER,i==1)
    for side in (-1,1):
        # Forcelle laterali calettate sull'asse passante.
        x=side*5.45
        m.box(TEAL,(x,5.16,25.729),(2.01,6.681,2.46),.944,.254,8,FRONT)
        m.rod(DARK,(x,4.179,27.398),(x,2.96,27.398),.889,36)
        for slot,a,b,r in ((STEEL,4.33,4.62,1.248),(DARK,5.12,6.622,1.47),
                           (GOLD,6.585,6.715,1.29),(RUBBER,6.688,6.733,1.19),
                           (STEEL,6.706,6.79,1.042),(GOLD,6.74,6.871,.426)):
            m.rod(slot,(a*side,5.08,23.816),(b*side,5.08,23.816),r,52)
        m.rod(RUBBER,(6.853*side,5.08,23.816),(6.881*side,5.08,23.816),.237,6)
    m.rod(DARK,(-5.3,5.08,23.816),(5.3,5.08,23.816),1.466,58)
