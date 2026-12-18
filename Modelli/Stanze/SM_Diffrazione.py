"""Diffusore da 112 cm. Blocco finito da 68,6 mm, taglio di testa e quattro coste solidali."""

import sys
from math import sin, tau
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import export_model
from regia import Rack, FINISHES, WOOD, TEAL, STEEL, DARK, RUBBER, GOLD, FRONT
from finiture_diffrazione import generate, END, EDGE, PLATE, HALF, PITCH, species, level, SPECIES

HEAD, SIDE, LABEL = ('MI_'+prefix for prefix in (END,EDGE,PLATE))
SHADES = {**FINISHES,HEAD:((1.,1.,1.),.47,0.),SIDE:((1.,1.,1.),.395,0.),
          LABEL:((1.,1.,1.),.41,.32)}
BASE = 1.6


def blocks(m,mapping,mark):
    for j in range(15):
        for i in range(15):
            height = level(i,j)
            d = 2.45+height*.90
            x,z = (i-7)*PITCH,56+(j-7)*PITCH
            # Manteniamo il massimo di ciascuna quota anche sui pezzi a taglio obliquo.
            slope = .30*sin(tau*(i-j*.45)/9) if 3<=height<=14 else 0
            start,n = len(m.vertices),len(m.faces)
            m.box(SIDE,(x,-BASE-d/2,z),(2*HALF,2*HALF,d),.205,.149,3,FRONT)
            for p in m.vertices[start:]:
                if p.y < -BASE-d/2:
                    p.y += abs(slope)*HALF+slope*(p.z-z)
            for face in range(n,len(m.faces)):
                mapping[face] = (i,j,x,z,d,slope,face-n)
            if height>=15:
                # Chiusura della vite di fondo con un tassello tornito a filo.
                n = len(m.faces)
                m.tube(HEAD,[(x,-BASE-d+dy,z,r) for dy,r in (
                    (.12,.536),(.007,.536),(-.019,.507),(-.028,.469))],24)
                other = 1 if species(i,j)==0 else 0
                ix = next((i+j+k)%16 for k in range(16) if species((i+j+k)%16,15)==other)
                for face in range(n,len(m.faces)):
                    mapping[face] = (ix,15,x,z,0,0.,face-n)
            mark(f'{j+1:02d}.{i+1:02d}  {SPECIES[species(i,j)]}  ·  quota {height:02d}')


def frame(m,board,mark):
    # Quattro tagli a 45°. Il bordo ha un tallone sporgente, un pianetto
    # per il filetto, la gola verniciata e la battuta del fondo.
    corners = ((1,1),(1,-1),(-1,-1),(-1,1))
    profile = ((2.4,.155),(2.32,.288),(2.19,.33),(.21,.33),(.08,.27),(.013,.14),
               (.013,-13.93),(.021,-14.018),(.047,-14.106),(.089,-14.187),
               (.146,-14.259),(.215,-14.319),(.293,-14.363),(.379,-14.391),
               (.465,-14.4),(.7,-14.4),(.77,-14.367),(.824,-14.29),
               (1.786,-14.29),(1.835,-14.262),(1.90,-14.12),(2,-14.06),
               (2.183,-14.06),(2.34,-13.975),(2.4,-13.816))
    for k,(a,b) in enumerate(zip(corners,corners[1:]+corners[:1])):
        def trim(slot,section,shrink=.012):
            first = len(m.faces)
            rings = []
            for u,v in (a,b):
                rings.append([(u*(56-d-(shrink if a[0]!=b[0] else 0)),y,
                               56+v*(56-d-(shrink if a[1]!=b[1] else 0))) for d,y in section])
            m.loft(slot,rings,False)
            if slot==WOOD:
                for f in range(first,len(m.faces)):
                    board[f]=k
        trim(WOOD,profile)
        trim(GOLD,((1.374,-14.273),(1.154,-14.273),(1.154,-14.295),
                   (1.185,-14.336),(1.338,-14.336),(1.374,-14.295)))
        trim(TEAL,((2.394,-1.612),(2.394,-13.56),(2.428,-13.588),(2.455,-13.551),
                   (2.455,-1.612)))
        # Chiavi di rinforzo a filo sui fianchi delle giunzioni.
        for sign in (-1,1):
            for y in (-10.9,-3.38):
                if a[0]==b[0]:
                    pos=(55.957*a[0],y,56+sign*54.39)
                    size=(.086,.354,2.77)
                else:
                    pos=(sign*54.39,y,56+55.957*a[1])
                    size=(2.77,.354,.086)
                m.box(GOLD,pos,size,.032,.011,2)
        mark(('Montante destro','Traversa inferiore','Montante sinistro','Traversa superiore')[k])
    # Firma smaltata nel tenone inferiore.
    for slot,y,width,h,thick,r in ((GOLD,-14.41,7.48,1.926,.19,.53),
                                   (TEAL,-14.517,7.241,1.716,.072,.44)):
        m.box(slot,(42,y,1.20),(width,h,thick),r,.022,6,FRONT)
    for k,h in enumerate((.29,.63,1.01,.54,1.19,.74,.31)):
        m.box(GOLD,(42+(k-3)*.355,-14.563,1.2),(.179,h,.042),.084,.011,4,FRONT)
    for sign in (-1,1):
        m.box(GOLD,(42+sign*2.016,-14.56,1.2),(1.04,.061,.036),.024,.01,2,FRONT)
        m.tube(GOLD,[(42+sign*3.1,y,1.2,r) for y,r in ((-14.54,.136),(-14.57,.136),(-14.6,.096))],16)
    mark('Firma in ottone e smalto')


def bolt(m,x,y,z,r,slot):
    m.tube(slot,[(x,y+dy*r,z,r*s) for dy,s in
                 ((-.33,.74),(-.155,1.),(-.046,1.),(.016,.86))],24)
    # Sede esagonale con parete a contrasto e smusso di imbocco.
    m.tube(DARK,[(x,y+dy*r,z,r*s) for dy,s in ((.009,.448),(.018,.445),(.033,.358))],6,smooth=False)


def hardware(m,mark):
    m.box(WOOD,(0,-.725,56),(107.19,107.19,1.75),.18,.082,3,FRONT)
    for sign in (-1,1):
        for k in range(5):
            x = sign*52.42
            z = 6.15+24.925*k
            m.collar(DARK,(x,.162,z),(0,1,0),.568,.29,.07,24)
            bolt(m,x,.244,z,.421,GOLD)
    mark('Fondello impiallacciato e viti')
    for z in (21.5,91.5):
        # Due metà di una guida a Z, una sulla cassa e l'altra sul muro.
        profile = ((.15,-3.15),(.373,-3.15),(.373,.25),(.665,.55),(.665,3.04),
                   (.605,3.15),(.481,3.15),(.437,3.04),(.437,.72),(.15,.43))
        for sign in (-1,1):
            m.loft(STEEL,[[(x,.62+sign*(y-.62),z+sign*h) for y,h in profile]
                          for x in (-44.,44.)],False)
            for h in (-2.77,-2.61,-.37):
                m.box(DARK,(0,.62-.241*sign,z+sign*h),(87.97,.016,.052))
            for x in (-40,-24,-8,8,24,40):
                # Viti arretrate, una coppia di file contrapposte.
                if sign==1:
                    bolt(m,x,.431,z-1.55,.445,STEEL)
                else:
                    m.tube(STEEL,[(x,y,z+1.55,r) for y,r in
                                  ((.839,.342),(.812,.446),(.79,.424))],16)
            side='Cassa' if sign==1 else 'Parete'
            mark(side+'  ·  guida '+('alta' if z>50 else 'bassa'))
    for a in (-1,1):
        for b in (-1,1):
            x,z = a*49.45,56+b*48.9
            m.tube(RUBBER,[(x,y,z,r) for y,r in
                           ((.146,1.61),(.27,1.753),(.942,1.664),(1.09,1.472))],36)
            m.collar(DARK,(x,1.073,z),(0,1,0),1.316,1.209,.033,32)
    mark('Tamponi di appoggio')
    m.box(GOLD,(0,.219,56),(20.73,10.48,.154),.67,.054,8,FRONT)
    m.box(LABEL,(0,.303,56),(20.48,10.24,.088),.556,.025,8,FRONT)
    for sign in (-1,1):
        bolt(m,sign*9,.392,56,.351,GOLD)
    mark('Targa di officina')

def unwrap(obj,mapping,boards):
    data = obj.data
    uv = data.uv_layers.active.data
    for face in data.polygons:
        material = data.materials[face.material_index].name
        axis = max(range(3),key=lambda a:abs(face.normal[a]))
        block = mapping.get(face.index)
        if block:
            i,j,cx,cz,depth,slope,order = block
            end = (order<16 or order>=64) if depth else (order>=24 or axis==1)
            face.material_index = data.materials.find(HEAD if end or not depth else SIDE)
            seam = face.center.z*100>cz and face.center.x*100>cx
        for loop in face.loop_indices:
            x,y,z = data.vertices[data.loops[loop].vertex_index].co*100
            if block:
                a,b=(x-cx)/HALF,(z-cz)/HALF
                if end:
                    u,v = (a+1)*.5,(b+1)*.5
                elif depth:
                    # Sviluppare le quattro coste partendo dallo spigolo in alto a destra.
                    length = max(abs(a),abs(b))
                    a,b = a/length,b/length
                    if abs(a)>abs(b):
                        t = 3.5+.5*b if a>0 else 1.5-.5*b
                    else:
                        t = .5-.5*a if b>0 else 2.5+.5*a
                    if seam and t<1 and (order%16)==0:
                        t += 4
                    if seam and t>3 and (order%16) in (1,2,3):
                        t -= 4
                    u,v = t*.25,(depth+y+BASE-abs(slope)*HALF-slope*(z-cz))/(4.98*HALF)
                else:
                    u,v = (.5+y/80,.5+b*.5) if axis==0 else (.5+a*.5,.5+y/80)
                u,v = (i+.04+.92*u)/16,(j+.04+.92*v)/16
            elif material==LABEL:
                u,v = .5-x/20.48,.5+(z-56)/10.24
                if axis==0:
                    u += y/110
                elif axis==2:
                    v += y/110
            elif material==WOOD:
                k=boards.get(face.index)
                if k is None:
                    u,v = ((y,z),(x,z),(x,y))[axis]
                    u,v = (.5+u/115,.5+(v-56)/115)
                else:
                    upright = k%2==0
                    a,b = (z-56,x) if upright else (x,z-56)
                    u = .5+a/115
                    v = .13+.232*k+(y+7)*.011 if axis!=1 else .13+.232*k+(abs(b)-55)*.018
            else:
                u,v = ((y,z),(x,z),(x,y))[axis]
                u,v = u/18,v/18
            uv[loop].uv = (u,v)


def build(name,fabric_folder=None,sections=None):
    if fabric_folder:
        generate(fabric_folder)
    m = Rack()
    mapping,boards = {},{}
    begin=0

    def mark(label):
        nonlocal begin
        if sections is not None:
            sections[label] = range(begin,len(m.vertices))
        begin=len(m.vertices)

    blocks(m,mapping,mark)
    frame(m,boards,mark)
    hardware(m,mark)
    m.collision((0,-8.5,56),(112,20,112))
    obj = m.coat(name,SHADES,66000)
    unwrap(obj,mapping,boards)
    return obj


if __name__=='__main__':
    export_model(__file__,build,with_textures=True)
