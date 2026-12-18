"""Prese, dissipazione e collegamento del terminale al passacavi del banco."""

from math import cos, sin, tau
from regia import (
    AMBER, BLUE, CORD_BLACK, CORD_TEAL, DARK, FRONT, GOLD, PAPER, RUBBER, STEEL, TEAL
)
from terminale import BOARD
from telaio_pc import bezel, screw


def socket(m,x,z,width,height,curve,back=True):
    """Labbro di lamiera ripiegato intorno alla cavità della presa."""
    y,s=(4.611,1) if back else (-10.328,-1)
    bezel(m,STEEL,x,y-.009 if back else y-.224,z,width,height,curve,.069,.235,5)
    m.box(RUBBER,(x,y+.056*s,z),(width-.105,height-.104,.143),
          max(.025,curve-.064),.021,5,FRONT)


def usb(m,x,z,small=True,back=True):
    w,h=(1.03,.451) if small else (1.545,.825)
    socket(m,x,z,w,h,.217 if small else .121,back)
    y,s=(4.611,1) if back else (-10.328,-1)
    t=z if small else z+.116
    m.box(DARK if small else TEAL,(x,y+.149*s,t),(.657 if small else 1.174,.112 if small else .229,.116),
          .043,.019,3,FRONT)
    for i in range(-4,5):
        m.box(GOLD,(x+i*(.064 if small else .119),y+.206*s,t-.024),
              (.031 if small else .054,.051,.038),rotation=FRONT)


def bay(m):
    # Le flange laterali della spina HDMI sono piegate a 45 gradi.
    z=19.521
    for side in (-1,1):
        cx=13.25*side
        m.box(RUBBER,(cx,4.412,19.4),(16.32,4.96,.29),.69,.122,8,FRONT)
        m.box(BOARD,(cx,4.535,19.4),(16.08,4.729,.166),.606,.076,8,FRONT)
        for i in (-1,1):
            screw(m,cx+7.243*i,4.612,19.42,.156)
    for u in (8.59,11.74,14.53,16.65):
        usb(m,u,z,u>13)
    for dx in (-12.8,-11.89):
        m.box(AMBER if dx<-12 else BLUE,(dx,4.636,18.522),(.396,.153,.093),
              .058,.033,4,FRONT)
    m.collar(GOLD,(19,4.695,z),(0,1,0),.412,.191,.262,36)
    m.rod(RUBBER,(19,4.61,z),(19,4.759,z),.212,32)
    m.collar(STEEL,(19,4.816,z),(0,1,0),.367,.25,.083,36)
    points=((-1,.488),(-.98,-.19),(-.674,-.49),(.674,-.49),(.98,-.19),(1,.488))
    m.loft(STEEL,[[(-8.79+x*k,y,z+a*k) for x,a in points] for k,y in
                  ((1,4.798),(1,4.62),(.862,4.62),(.862,4.798))],False,closed=True)
    m.box(RUBBER,(-8.79,4.656,z),(1.724,.72,.101),.27,.044,4,FRONT)
    m.box(DARK,(-8.79,4.727,z),(1.335,.172,.118),.071,.029,3,FRONT)
    for j in range(-9,10):
        m.box(GOLD,(-8.79+j*.062,4.789,z+.045*(-1)**j),(.041,.065,.028),rotation=FRONT)


def line(m,x,net):
    z=19.521
    if net:
        socket(m,x,z,1.79,1.472,.123)
        m.box(STEEL,(x,5.336,z),(1.415,1.115,1.54),.108,.066,4,FRONT)
        m.box(TEAL,(x,6.491,z),(1.679,1.289,1.165),.211,.154,5,FRONT)
        m.box(RUBBER,(x,5.611,z+.682),(.627,.291,1.51),.112,.083,4,FRONT)
        m.box(TEAL,(x,6.51,z+.724),(.971,.422,1.319),.15,.128,3,FRONT)
        for i in range(5):
            m.box(DARK,(x,6.12+i*.192,z+.933),(.779,.051,.086),.021,.012,3)
    else:
        m.collar(STEEL,(x,4.693,z),(0,1,0),.724,.469,.246,36)
        m.rod(GOLD,(x,4.611,z),(x,5.21,z),.436,32)
        m.tube(DARK,[(x,y,z,r) for y,r in ((4.968,.664),(5.09,.768),(6.801,.768),(7.13,.572))],40)
        for i in range(24):
            a=tau*i/24
            u,v=x+.759*cos(a),z+.759*sin(a)
            m.rod(RUBBER,(u,5.29,v),(u,6.15,v),.039,6)
        m.collar(GOLD,(x,6.717,z),(0,1,0),.779,.705,.115,40)
    jacket=TEAL if net else DARK
    for i in range(6):
        y=7.059+i*.192
        m.rod(jacket,(x,y,z),(x,y+.143,z),.513-.032*i,24)
    # I cordoni seguono due traiettorie sfalsate. La gola sul piano si trova
    # a x=-43,52 e y=19 rispetto al piede del monitor.
    def arc(a,b,c,d):
        for i in range(18):
            v=i/18
            u=1-v
            yield tuple(u**3*p+3*u*u*v*q+3*u*v*v*r+v**3*s for p,q,r,s in zip(a,b,c,d))

    y=19.83 if net else 18.18
    dx=1.1 if net else 0
    r=.277 if net else .313
    start=(x,8.231,z)
    a=(x-.293,11.592+dx,14.99)
    b=(-24.92+2*dx,y-4.022,r+.018)
    c=(-35.644,y-.641,r+.02)
    d=(-41.791,y,1.481)
    end=(-43.51,y,.126)
    path=[(x,6.721,z),start,*arc((x,8.246,z),(x,10.36+dx,z),(x,11.22+dx,18.36),a),
          *arc(a,(x-.795,12.37+dx,10.04),(x-1.19,y-5.809,r+.018),b),
          *arc(b,(-28,y-2.85,r+.018),(-31.93,y-1.176,r+.02),c),
          *arc(c,(-38.3,y-.25,r+.02),(-39.52,y,1.481),d),
          *arc(d,(-42.967,y,1.481),(-43.51,y,1.005),end),end]
    m.tube(CORD_TEAL if net else CORD_BLACK,[(*p,r) for p in path],18)


def housing(m):
    # La bombatura in alluminio nasconde l'elettronica dell'all-in-one.
    m.box(TEAL,(0,.889,30),(61.97,37.937,.34),2.088,.15,12,FRONT)
    m.box(RUBBER,(0,1.089,28.09),(48.25,31.95,.461),3.127,.211,11,FRONT)
    m.box(DARK,(0,2.597,28.09),(47.958,31.642,3.456),3.068,1.66,14,FRONT)
    for sign in (-1,1):
        for i in range(24):
            x=sign*(6.695+i*.551)
            m.box(RUBBER,(x,4.317,38.98),(.291,4.095,.136),.142,.044,5,FRONT)
            m.box(TEAL,(x+.098,4.385,38.978),(.054,3.758,.041),.026,steps=4,rotation=FRONT)
        for h in (14.33,26.06,36.03,41.02):
            screw(m,sign*21.362,4.32,h,.211)
        # Bocche di aerazione sui due fianchi.
        for j in range(43):
            m.box(RUBBER,(sign*31.489,-1.543,20+j*.515),(1.545,.238,.077),.111,
                  .036,4,(90,0,90))
    m.box(BOARD,(13.5,4.314,13.7),(14.99,2.883,.118),.311,.049,6,FRONT)
    m.box(RUBBER,(0,4.361,29.845),(13.931,11.896,.228),1.187,.09,9,FRONT)
    m.box(TEAL,(0,4.52,29.845),(13.655,11.669,.445),1.086,.171,9,FRONT)
    for sign in (-1,1):
        for s in (-1,1):
            screw(m,sign*5,4.742,29.845+s*5,.314)
    for i,length in enumerate((.59,1.446,2.456,1.383,3.113,1.928,.81)):
        m.box(GOLD,((i-3)*.614,4.773,30.187),(.347,length,.129),.166,.057,5,FRONT)
    for u in (-11.562,-9.491):
        usb(m,u,.766,True,False)
    bay(m)
    line(m,-12.35,True)
    line(m,-17.42,False)
