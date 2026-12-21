"""095 · Inventario numerato e totali prima della costruzione. Una voce per sessione.
Foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti.
Qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e a richiesta.
Segnaletica del cinema. Centimetri, D = -Y verso la sala.
"""
import sys
from pathlib import Path
from math import atan, cos, sin, tau, pi, asin

sys.path.insert(0,str(Path(__file__).resolve().parent))
from insegna import Model, export_static
from SM_Accordo import (BRASS, INK, AMBER, ENAMEL, Relief, turn, rounded,
                        circle, dash, screw)
from SM_Caffe import arrow
from rilievi_setto import surface, locator

IVORY='MI_Avorio'
WALL=-.19/.571
X=-33.
FRONT=4.46
AXES=[pi/2+i*tau/5 for i in range(5)]
SPOKES=[a+pi/5 for a in AXES]


def point(r,t):
    return X+r*cos(t),r*sin(t)


def plate(a,key,mat,outline,sections,*parents):
    a.pierced(mat,[(d,outline(q)) for d,q in sections])
    return a.mark(key,*parents)


def bead(a,key,mat,x,z,inner,outer,d,h,parent,n=96):
    w=outer-inner
    a.lathe(mat,x,z,[(d,outer-w*.06),(d+h*.35,outer),(d+h*.76,outer-w*.08),
        (d+h*.94,outer-w*.19),(d+h,outer-w*.29),(d+h,inner+w*.29),
        (d+h*.9,inner+w*.15),(d+h*.56,inner),(d,inner+w*.03)],n,True)
    return a.mark(key,parent)


def flanges(a):
    # La chiavetta prosegue in entrambe le flange e nella bronzina.
    def keyway(q):
        radius=6.7+q
        w=1.34+q
        t=asin(w/radius)
        path=[(X+radius*cos(u),radius*sin(u)) for u in
              (pi/2+t+(tau-2*t)*i/84 for i in range(85))]
        return (path+[(X+w,8.48+q),(X+w-.22,8.7+q),
                        (X-w+.22,8.7+q),(X-w,8.48+q)])[::-1]
    holes=[circle(*point(34,t),14.8,88) for t in AXES]
    def die(r,n,openings=(),bore_offset=lambda q:q):
        profile=surface(circle(X,0,r,n),openings)
        return lambda q:profile(q)+[keyway(bore_offset(q))]
    outline=die(59,240,holes,lambda q:.69*q)
    pads=[locator(a,f'reel.post.{i}',*point(43,t),1.68,WALL,1.48)
          for i,t in enumerate(SPOKES)]
    back=plate(a,'reel.back',BRASS,outline,[(1.48,.21),(1.54,.07),(1.68,0),
            (1.96,0),(2.12,.17)],*pads,'film')
    # Rinforzo del foro sul retro, con gli stessi assi dei bulloni frontali.
    a.lathe(INK,X,0,[(1.48,10.06),(1.21,10.06),(1.13,10.22),(1.07,10.44),
            (1.07,16.91),(1.14,17.13),(1.39,17.18),(1.48,17.05)],144,True)
    boss=a.mark('back.hub',back)
    for i,t in enumerate(SPOKES):
        screw(a,f'back.bolt.{i}',*point(13.96,t),1.07,t+.92+i*.653,boss,sign=-1,r=.88)
    for i,t in enumerate(AXES):
        a.lathe(BRASS,*point(34,t),[(1.48,15.41),(1.27,15.41),(1.15,15.58),
                (1.12,15.92),(1.24,16.16),(1.48,16.29)],96,True)
        a.mark(f'back.window.{i}',back)
    # La luce fra i due dischi resta aperta, con cinque colonnine e un mozzo.
    hub=die(14.18,112)
    bridges=[plate(a,'hub.core',INK,hub,[(2.12,.14),(2.25,0),(3.23,0),(3.36,.14)],back)]
    for i,t in enumerate(SPOKES):
        a.lathe(INK,*point(43,t),[(2.12,2.52),(2.24,2.52),(2.39,2.15),
            (3.09,2.15),(3.24,2.52),(3.36,2.52)],40)
        bridges.append(a.mark(f'bridge.{i}',back))
    front=plate(a,'flange',BRASS,outline,[(3.36,.15),(3.48,.021),(3.54,0),
          (3.93,0),(4.03,.04),(4.09,.17)],*bridges)
    face=plate(a,'ivory',IVORY,outline,[(4.09,.47),(4.26,.47),(4.38,.55),
          (4.44,.68),(FRONT,.83)],front)
    # I collarini al bordo dei cinque fori e i due giri di cordone.
    for i,t in enumerate(AXES):
        bead(a,f'window.{i}',BRASS,*point(34,t),15.93,16.75,FRONT,.34,face)
    bead(a,'outer',BRASS,X,0,56.5,57.85,FRONT,.41,face,240)
    bead(a,'hairline',BRASS,X,0,51.06,51.42,FRONT,.16,face,224)
    for i in range(100):
        t=pi/2+tau*i/100
        major=i%5==0
        dash(a,BRASS if major else INK,*point(53.5,t),FRONT,
             3.4 if major else 1.57,.6 if major else .29,.18 if major else .095,t)
        a.mark('scale.'+str(i),face)
    def step(tag,mat,d0,d1,ri,ro,parent):
        a.lathe(mat,X,0,[(d0,ro-.14),(d0+.075,ro),(d1-.071,ro-.061),
          (d1,ro-.211),(d1,ri+.202),(d1-.07,ri+.061),(d0+.06,ri),(d0,ri+.04)],144,True)
        a.mark(tag,parent)
    step('hub.step',BRASS,FRONT,5.04,10.48,16.98,face)
    step('hub.recess',INK,5.04,5.25,11.18,16.33,'hub.step')
    bead(a,'hub.fillet',BRASS,X,0,11.81,12.41,5.25,.25,'hub.recess',112)
    seat=die(10.21,128,bore_offset=lambda q:.737+q)
    plate(a,'hub.bushing',BRASS,seat,[(FRONT,.23),(4.87,.16),(5.16,.05),
          (5.46,0),(5.72,.06),(5.91,.21)],face)
    for i,t in enumerate(SPOKES):
        screw(a,f'hub.bolt.{i}',*point(13.96,t),5.25,t+.31+i*.73,'hub.recess',r=.84)
        # Losanghe a gradino, sotto il bordo delle finestre circolari.
        x,z=point(32.3,t)
        shape=surface(turn([(-12,0),(-.77,-3.07),(.77,-3.07),(13,0),
                            (.77,3.07),(-.77,3.07)],x,z,t))
        key=f'ray.{i}'
        plate(a,key,BRASS,shape,[(FRONT,.087),(4.63,0),(4.91,.14)],face)
        plate(a,key+'.inset',ENAMEL,shape,[(4.91,.44),(5.07,.53)],key)
        bead(a,key+'.boss',BRASS,x,z,.95,1.66,5.07,.23,key+'.inset',44)
        a.lathe(AMBER,x,z,[(5.07,.85),(5.35,.85),(5.55,.68),(5.68,.37),(5.71,.14)],36)
        a.mark(key+'.rivet',key+'.inset')


def film(a):
    # Le perforazioni attraversano la pellicola anche nel tratto sotto la ruota.
    # Le coordinate dei due bordi seguono una stessa curva continua.
    def height(x):
        return -54.96+2.42*cos((x-3.1)*pi/65)**2
    def warp(pts):
        return [(x,z+height(x)) for x,z in pts]
    def rect(cx,cz,w,h,r,n=4):
        return warp(turn(rounded(w,h,r,n),cx,cz,0))
    sides=[]
    for i,edge in enumerate(turn(rounded(64.4,7.56,.54,6),3.2,0,0)):
        sides.append(edge)
        if i in (6,20):
            sign=1 if i==6 else -1
            sides.extend((3.2+sign*31.66*(1-j/26),sign*3.78) for j in range(1,52))
    holes=[rect(1.47+1.1875*(i+.5),side*2.99,.558,.752,.104,2)
           for i in range(-25,28) for side in (-1,1)]
    posts=[locator(a,f'film.post.{i}',x,height(x),1.27,WALL,.91)
           for i,x in enumerate((10.,30.6))]
    film=plate(a,'film',BRASS,surface(warp(sides),holes),[(.91,.077),
               (1.01,0),(1.38,0),(1.48,.078)],*posts)
    for i in range(7):
        x=1.47+4.75*(i+.5)
        key=f'frame.{i}'
        plate(a,key,INK,surface(rect(x,0,4.52,4.64,.25)),[(1.48,.07),
               (1.61,0),(1.68,.04)],film)
        screen=plate(a,key+'.sky',ENAMEL,surface(rect(x,0,4.0,3.98,.156)),
                [(1.68,.015),(1.741,.044)],key)
        # Miniatura animata del tramonto del salotto, in sette fotogrammi.
        a.lathe(AMBER,x+.56,height(x+.56)+1.126-.208*i,[(1.741,.473),
                (1.81,.477),(1.861,.436),(1.889,.321)],32)
        a.mark(key+'.sun',screen)
        coast=warp([(x+u,v) for u,v in [(-1.78,-1.62),(1.77,-1.62),
                 (1.77,-.834),(.86,-1.03),(.13,-.761),(-.94,.39),(-1.78,-.31)]])
        plate(a,key+'.coast',IVORY,surface(coast),[(1.741,0),(1.822,.04)],screen)


def build(name,record=None):
    a=Relief(record)
    a.m=Model()
    # Lo stesso identico dardo del ristoro, compresi distanziali e fori sul dorso.
    arrow(a)
    for v in a.m.vertices:
        v.x=-v.x
    a.m.faces[:]=[tuple(reversed(f)) for f in a.m.faces]
    film(a)
    flanges(a)
    return a.finish(name)


if __name__=='__main__':
    export_static(__file__,build)
