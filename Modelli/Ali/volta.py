"""Sospensioni dello studio. Quote in cm, profondità d positiva verso il pavimento."""

import sys
from math import cos, sin, tau, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


NUT, OAK, GOLD, DARK = "MI_Noce", "MI_Legno", "MI_Ottone", "MI_Metallo"
BLACK, OPAL, LIGHT = "MI_Schermo", "MI_Opale", "MI_LED"
FELT, CLAY, INK = "MI_Tela", "MI_Parete", "MI_Risvolto"
SILVER, GREEN = "MI_Alluminio", "MI_Petrolio"
SEAT = 14.2


def pad(m, slot, x, y, d, length, width, height, radius=0, roll=0, n=3):
    m.box(slot, (x,y,-d), (length,width,height), radius, roll, n)


def position(m, first, x, y, angle):
    a = angle*tau/360
    for p in m.vertices[first:]:
        u,v = p[0],p[1]
        p[0] = x+u*cos(a)-v*sin(a)
        p[1] = y+u*sin(a)+v*cos(a)


def part(m, slot, x, y, profile, n=16):
    m.tube(slot, [(x,y,-d,r) for d,r in profile], n)


def suspension(m, x, y, start, end):
    # Attacco al pannello, capocorda, filo d'acciaio e tenditore inferiore.
    part(m,DARK,x,y,[(start-.17,2.1),(start+.61,2.1),(start+1.12,1.51)])
    part(m,SILVER,x,y,[(start+.98,.74),(start+1.92,.74),(start+2.25,.45)],12)
    m.rod(SILVER,(x,y,-start-2.14),(x,y,-end+1.46),.137,8)
    part(m,GOLD,x,y,[(end-2.35,.49),(end-1.94,.76),(end+.21,.76)],12)


def lead(m, x, y, dx, dy, end):
    # Il cavo è più lungo del filo portante per lasciare agio al connettore.
    part(m,DARK,x+dx,y+dy,[(SEAT-.2,1.67),(SEAT+.72,1.67),(SEAT+1.41,.84)])
    dz = end-SEAT
    m.tube(BLACK,[(x+dx*t,y+dy*t,-end+v*dz,.356)
                  for t,v in ((0,.04),(0,.2),(-.08,.32),(-.06,.43),(.05,.52),
                              (.27,.6),(.6,.68),(.84,.75),(.96,.81),(1,.88),(1,.95))],10)
    part(m,DARK,x,y,[(end-2,.66),(end-1.3,1.06),(end+.19,1.06)])


def cloud(m, slot, a, b, d, corner=0):
    """Isola fonoassorbente nell'origine locale. Semidimensioni a e b."""
    for x in (-a*.58,a*.58):
        for y in (-b*.48,b*.48):
            part(m,DARK,x,y,[(2.19,1.88),(3.76,1.88),(4.1,.69),(d-4.1,.69)],10)
    if corner:
        pad(m,BLACK,0,0,d-4.66,2*a-4,2*b-4,2.28,corner-2,.53,5)
        pad(m,slot,0,0,d-2.12,2*a,2*b,4.24,corner,1.01,7)
    else:
        def disk(mat, profile):
            m.loft(mat, [[((a-u)*cos(i*tau/64),(b-u)*sin(i*tau/64),-z)
                          for i in range(64)] for u,z in profile])
        disk(BLACK,[(2,d-3.8),(2,d-5.22),(2.6,d-5.79)])
        disk(slot,[(1.32,d),(.43,d-.25),(0,d-1.13),(0,d-3.43),(.61,d-4.18)])


def diffuser(m, x, y, a, b, angle, round_pad):
    # Il diffusore a profondità variabile resta circoscritto alla singola
    # isola. Il profilo delle lamelle si assottiglia verso i due bordi.
    start = len(m.vertices)
    cloud(m, INK if round_pad else FELT, a,b,11.8,0 if round_pad else 12)
    cells = 13 if round_pad else 11
    pitch = 2*b/(cells+1)
    for k in range(cells):
        v = (k-(cells-1)/2)*pitch
        length = (2*a-12)*sqrt(1-((abs(v)+3)/b)**2) if round_pad else 2*a-16
        depth = 3.2 + ((k*k)%7)*1.46
        if round_pad:
            mat = OAK if k in (3,4,10) else NUT
        else:
            mat = OAK if k==2 else NUT if k in (1,8) else INK
        face = len(m.faces)
        pad(m,mat,0,v,11.62+depth/2,length,pitch*.45,depth,1.26,.52,2)
        m.ribs.append((face,len(m.faces),angle))
    position(m,start,x,y,angle)


def register(m, d, oval):
    # La presa d'aria resta incassata dietro le alette inclinate.
    if oval:
        part(m,DARK,0,0,[(d-.24,29),(d+.95,29),(d+1.24,28.41)],48)
        part(m,BLACK,0,0,[(d+1.1,26),(d+1.55,26)],48)
        m.collar(DARK,(0,0,-d-2),(0,0,1),26.55,25.64,1.81,48)
    else:
        pad(m,DARK,0,0,d+.49,45,77,1.61,4.27,.46,5)
        pad(m,BLACK,0,0,d+1.44,38,70,.61,1.73,.19,4)
    rows = 7 if oval else 10
    for k in range(-rows,rows+1):
        v = 3.13*k
        span = 2*sqrt(25.71**2-v*v) if oval else 38
        m.box(DARK,(0,v,-d-2.11),(span,.84,3.18),.38,.21,2,(22,0,0))
    for sx in (-1,1):
        for sy in (-1,1):
            x,y = (sx*19.39,sy*19.39) if oval else (sx*20.27,sy*35.68)
            part(m,SILVER,x,y,[(d+1.16,.65),(d+1.56,.65),(d+1.72,.47)],12)
            pad(m,BLACK,x,y,d+1.74,.65,.14,.08)


def spot(m, x, tilt):
    # Carrello con fermo e staffa piegata con due perni coassiali.
    pad(m,DARK,x,0,8.6,13,5.94,3.8,1.14,.42,2)
    part(m,BLACK,x,0,[(9.95,2.17),(11.95,2.17)])
    pad(m,DARK,x,0,12.28,16.75,3.1,1.36,.63,.24,2)
    for s in (-1,1):
        u = x+s*7.84
        pad(m,DARK,u,0,16.9,1.08,3.1,9.95,.38,.16,2)
        m.rod(SILVER,(x+s*6.13,0,-20.4),(x+s*8.6,0,-20.4),1.31,12)
        m.rod(BLACK,(x+s*8.5,0,-20.4),(x+s*8.95,0,-20.4),1,12)
    first = len(m.vertices)
    part(m,DARK,x,0,[(15.78,4.96),(16.4,6.14),(17.12,6.47),(27.17,6.47),
                     (28.14,6.17),(28.52,5.68)],24)
    for z in (17.59,18.48,19.37):
        part(m,BLACK,x,0,[(z,6.57),(z+.38,6.57)],24)
    m.collar(GOLD,(x,0,-28.3),(0,0,1),6.42,5.47,1.73,24)
    part(m,BLACK,x,0,[(28.3,5.53),(29.14,5.53)],24)
    part(m,LIGHT,x,0,[(29,4.56),(29.28,4.53),(29.51,3.55)],24)
    # Il corpo ruota intorno ai due perni senza inclinare il binario.
    a = tilt*tau/360
    for p in m.vertices[first:]:
        y,z = p[1],p[2]+20.4
        p[1] = y*cos(a)-z*sin(a)
        p[2] = y*sin(a)+z*cos(a)-20.4


def track(m, x, y, angle, length, aims):
    first = len(m.vertices)
    h = length/2
    pad(m,DARK,0,0,4.41,length,5.76,4.4,.64,.26,2)
    for s in (-1,1):
        pad(m,BLACK,0,s*2.15,6.82,length,1.42,1.2,.34,.17,2)
        pad(m,DARK,s*(h-.32),0,5.33,1.04,6.2,4.85,.41,.13,2)
    # Alimentazione su morsettiera laterale con curva libera del flessibile.
    pad(m,BLACK,-h+6,0,7.26,10.81,6.63,3.08,.67,.29,2)
    part(m,DARK,-h+6,17,[(2.1,3.24),(4.43,3.24),(4.93,2.81)])
    m.tube(BLACK,[(-h+6,v,-d,.53) for v,d in
                  ((17,4.7),(17,5.78),(16.24,7.09),(14.6,8.35),(12.48,8.96),
                   (10.4,9.03),(7.7,8.51),(5.14,7.84),(2.61,7.54))],10)
    for i,tilt in enumerate(aims):
        spot(m, -h+23+(length-40)*i/(len(aims)-1),tilt)
    position(m,first,x,y,angle)


def ceiling():
    m = Model()
    m.ribs = []
    pad(m,BLACK,0,0,1.5,900,360,1.94)
    # Le fughe da 6 mm sono sfalsate in entrambe le direzioni.
    for left,right,cut in ((-450,-235,13),(-235,2,-27),(2,213,38),(213,450,-9)):
        for low,high in ((-180,cut),(cut,180)):
            pad(m,INK,(left+right)/2,(low+high)/2,2.61,
                right-left-.6,high-low-.6,.64,.51,.19,2)
    track(m,-350,102,-10,125,(28,19,32))
    track(m,110,-94,23,123,(-25,-36))
    track(m,192,115,-9,109,(34,24))
    return m


def finish(m, name):
    obj = m.finish(name,65000)
    uv = obj.data.uv_layers.active
    for start,end,angle in m.ribs:
        a = angle*tau/360
        for face in obj.data.polygons[start:end]:
            for loop,index in zip(face.loop_indices,face.vertices):
                x,y,z = m.vertices[index]
                u,v = x*cos(a)+y*sin(a), y*cos(a)-x*sin(a)
                uv.data[loop].uv = ((u+z*.37)/100,(v-z*.54)/100)
    return obj
