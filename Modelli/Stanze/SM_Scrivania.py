"""Banco della regia. Piano da 150 cm, due spalle a doghe e cassetto dei copioni."""

import sys
from pathlib import Path
from math import cos, sin, tau

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from mathutils.geometry import tessellate_polygon
from comune import export_model
from regia import BLUE, DARK, GOLD, RUBBER, STEEL, TEAL, WOOD, FRONT, CORD_BLACK, CORD_TEAL
from banco_regia import Desk, TOP, generate, lead
from accessori_scrivania import amplifier, pencils, screw


def border(inset,z):
    for i,(a,b) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(13):
            t=(i+j/12)*tau/4
            yield a*71.36+(3.64-inset)*cos(t),b*33.36+(3.64-inset)*sin(t),z


def slab(m):
    # Costa a becco rovesciato. I due fori attraversano tutte le sezioni del piano.
    layers=((1.39,71),(1.2,71.041),(.16,72.114),(.028,72.354),(0,72.612),
            (0,74.31),(.051,74.578),(.196,74.813),(.432,74.952),(.686,75))
    caps=[[],[]]
    def shell(rings,slot):
        start=len(m.vertices)
        m.loft(slot,rings)
        for i,k in enumerate((start,len(m.vertices)-len(rings[0]))):
            caps[i].append(list(range(k,k+len(rings[0]))))
        del m.faces[-2:],m.surface[-2:]
    shell([list(border(d,z)) for d,z in layers],TOP)
    for x in (-43.52,43.52):
        shell([[(x+3.46*cos(a),28-3.46*sin(a),z) for a in (i*tau/56 for i in range(56))]
               for z in (71,75)],DARK)
    for top,loops in enumerate(caps):
        indices=[i for outline in loops for i in outline]
        tris=tessellate_polygon([[m.vertices[j] for j in outline] for outline in loops])
        assert len(tris)==len(indices)+2
        for tri in tris:
            a,b,c=[indices[j] for j in tri]
            u,v,w=[m.vertices[j] for j in (a,b,c)]
            if ((v-u).cross(w-u).z>0)!=bool(top):
                b,c=c,b
            m.face((a,b,c),TOP)
    for slot,profile in (
        (DARK,((.34,71.48),(-.033,72.172),(-.035,72.448),(.163,72.445))),
        (GOLD,((.076,72.484),(-.042,72.531),(-.045,72.711),(.059,72.733))),
        (GOLD,((1.372,74.973),(1.398,75.008),(1.503,75.008),(1.543,74.968)))):
        m.loft(slot,[list(border(d,z)) for d,z in profile],False,closed=True)
    m.box(DARK,(0,0,70.761),(133.66,47.26,.488),2.1,.207,6)
    # Targhetta e fregio in rilievo a filo del bordo.
    for slot,y,w,h,t in ((GOLD,-37.055,9.924,1.87,.202),(TEAL,-37.16,9.627,1.607,.121)):
        m.box(slot,(0,y,73.404),(w,h,t),.798,.046,9,FRONT)
    for j,k in enumerate((.267,.571,.939,.523,.792,.319,.432,.77,1.112,.543,.32)):
        m.box(GOLD,((j-5)*.51,-37.246,73.407),(.24,k,.106),.116,.038,5,FRONT)
    for x in (-3.909,3.909):
        screw(m,x,-37.218,73.404,.205,-1)
    for x in (-43.52,43.52):
        m.collar(DARK,(x,28,73.013),(0,0,1),3.49,3.12,4.251,56)
        m.collar(GOLD,(x,28,75.033),(0,0,1),3.93,3.243,.133,64)
        m.collar(DARK,(x,28,75.09),(0,0,1),3.763,1.643,.184,64)
        m.collar(TEAL,(x,28,75.171),(0,0,1),3.364,3.279,.055,64)
        # Membrana radiale in gomma.
        for j in range(20):
            a=tau*j/20
            def flap(z):
                return [(x+r*cos(a+da),28+r*sin(a+da),z) for r,da in
                        ((1.184,-.107),(1.734,-.148),(1.734,.148),(1.184,.107))]
            m.loft(RUBBER,[flap(75.011),flap(75.095)],False)
        for dx in (-2.681,2.681):
            m.rod(GOLD,(x+dx,28,75.158),(x+dx,28,75.225),.196,16)
            m.rod(DARK,(x+dx,28,75.221),(x+dx,28,75.232),.091,6)


def pillars(m):
    for side in (-1,1):
        x=side*64
        m.box(DARK,(x,0,2.445),(6.1,63.89,2.366),2.467,.427,7)
        m.box(TEAL,(x,0,3.734),(5.916,63.7,.497),2.28,.197,6)
        m.box(GOLD,(x,0,4.077),(5.833,63.66,.25),2.452,.092,6)
        m.box(DARK,(x,0,37.275),(3.435,54.754,66.259),1.55,.29,5)
        for j in range(-9,10):
            m.box(WOOD,(x,j*2.714,37.17),(4.907,2.479,65.964),1.214,.284,5)
        m.box(DARK,(x,0,69.953),(6.223,63.974,2.154),2.33,.375,7)
        m.box(GOLD,(x,0,68.814),(5.99,63.717,.196),2.417,.075,6)
        for sign in (-1,1):
            y=sign*28.97
            for slot,z,r,h in ((RUBBER,.297,2.453,.594),(STEEL,.727,2.371,.277),
                               (DARK,.972,2.11,.279),(GOLD,1.21,1.756,.409)):
                m.rod(slot,(x,y,z-h/2),(x,y,z+h/2),r,36)
            m.box(WOOD,(x,y,36.443),(5.819,5.75,64.673),2.558,.391,8)
            m.box(DARK,(x,y,6.627),(5.889,5.936,4.844),2.505,.139,7)
            for z in (8.22,8.728,67.861):
                m.box(GOLD,(x,y,z),(5.972,5.981,.141),2.523,.047,7)
            for z in (6.309,69.86):
                m.rod(GOLD,(x+side*2.77,y,z),(x+side*3.189,y,z),.617,32)
                m.rod(DARK,(x+side*3.173,y,z),(x+side*3.203,y,z),.283,6)
            m.box(TEAL,(x,sign*31.84,38.39),(.721,55.324,.074),.351,.026,6,FRONT)
            m.box(GOLD,(x,sign*31.882,38.39),(.141,54.381,.037),.069,.016,4,FRONT)
        m.collision((x,0,35.5),(6,64,71))


def drawer(m):
    x=-41.5
    m.box(DARK,(x,-12,70.55),(39,43,.89),1.175,.174,4)
    m.box(WOOD,(x,-11.46,65.748),(38.84,41.872,8.967),1.095,.348,5)
    m.box(DARK,(x,-32.919,65.69),(38.88,9.435,1.297),1.22,.307,7,FRONT)
    for j in range(-12,13):
        m.box(WOOD,(x+j*1.526,-33.538,65.697),(1.412,1.611,8.897),.687,.235,5)
    for z in (61.192,70.191):
        m.box(GOLD,(x,-33.718,z),(37.744,.119,.149),.057,.042,4,FRONT)
    for slot,y,w,h,d in ((GOLD,-34.378,19.718,3.918,.295),(TEAL,-34.556,19.32,3.563,.229)):
        m.box(slot,(x,y,65.812),(w,h,d),h*.488,.081,9,FRONT)
    for sign in (-1,1):
        a=x+sign*6.37
        m.tube(GOLD,[(a,y,65.812,r) for y,r in ((-34.546,1.016),(-34.811,1.016),
               (-34.892,.928),(-34.992,.693),(-35.29,.551),(-36.181,.461))],32)
        m.collar(DARK,(a,-35.002,65.812),(0,1,0),.764,.51,.133,32)
        screw(m,x+sign*8.435,-34.674,65.812,.246,-1)
    m.tube(GOLD,[(x+u,-36.206,65.812,r) for u,r in
           ((-7.634,.49),(-7.594,.599),(-7.472,.653),(7.472,.653),(7.594,.599),(7.634,.49))],44)
    m.rod(DARK,(x-5.027,-36.206,65.812),(x+5.027,-36.206,65.812),.668,48)
    # Godronatura incrociata sulle due eliche del tirante.
    for d in (-1,1):
        for k in range(14):
            path=[]
            for j in range(49):
                a=tau*(k/14+d*j/28)
                path.append((x-4.91+j*9.82/48,-36.206+.664*cos(a),65.812+.664*sin(a),.024))
            m.tube(GOLD,path,5)
    for u in (-5.273,-5.015,5.015,5.273):
        m.collar(GOLD,(x+u,-36.206,65.812),(1,0,0),.709,.617,.13,38)
    a=-26.237
    for slot,y,r in ((DARK,-34.473,1.293),(GOLD,-34.587,1.124),(DARK,-34.626,.876),
                     (GOLD,-34.694,.781)):
        m.rod(slot,(a,y+.258,65.784),(a,y,65.784),r,40)
    m.rod(DARK,(a,-34.68,65.987),(a,-34.71,65.987),.206,20)
    m.box(DARK,(a,-34.702,65.61),(.207,.692,.035),.069,rotation=FRONT)
    for a in (-59.59,-23.41):
        m.box(DARK,(a,-11.9,61.029),(1.714,40.174,.724),.538,.21,4)
        m.box(STEEL,(a,-11.9,60.616),(1.14,39.58,.312),.486,.101,4)
        m.box(RUBBER,(a,-11.9,60.482),(.212,36.38,.122),.087)
        for y in (-30,-12,6):
            m.rod(GOLD,(a,y,60.34),(a,y,60.518),.29,18)
            m.rod(DARK,(a,y,60.328),(a,y,60.365),.142,6)


def chase(m):
    # Traversa tra le spalle e canalina in alluminio a labbro aperto.
    m.box(WOOD,(0,25.6,58.2),(122.34,2.4,25.12),1.04,.413,6)
    for sign in (-1,1):
        m.box(DARK,(sign*30,24.298,56.648),(55.56,14.14,.523),2.21,.196,6,FRONT)
        m.box(TEAL,(sign*30,24.098,56.648),(54.87,13.497,.297),1.984,.131,6,FRONT)
        for j in range(-8,9):
            m.box(WOOD,(sign*30+3.073*j,23.911,56.648),(2.163,11.838,.746),1.047,.236,3,FRONT)
        for x in (4.72,55.26):
            for z in (48.108,65.093):
                screw(m,sign*x,24.387,z,.394,-1)
    m.box(DARK,(0,25.6,46.177),(122.286,2.588,.811),1.187,.183,5)
    m.box(GOLD,(0,25.62,46.842),(121.99,2.57,.159),1.211,.061,5)
    m.box(DARK,(0,30.212,62.4),(122.276,7.26,1.115),1.343,.206,4)
    m.box(DARK,(0,33.032,64.672),(122,.861,4.729),.426,.176,4)
    m.box(TEAL,(0,33.364,65.525),(117.398,2.594,.419),1.231,.112,6,FRONT)
    m.box(BLUE,(0,33.538,65.6),(114,1.237,.329),.609,.105,7,FRONT)
    for x in (-59.58,-36,36,59.58):
        m.box(GOLD,(x,29.921,62.011),(1.376,7.319,.689),.564,.145,5)
        screw(m,x,33.455,63.577,.25,1)
    # Quattro conduttori terminano nella centralina. La coppia sinistra
    # prosegue nel modello del monitor alle coordinate dei suoi due cavi.
    m.box(DARK,(0,29.91,65.529),(34.429,5.193,5.238),.628,.31,5)
    m.box(TEAL,(0,31.859,66.251),(32.971,1.211,3.376),.493,.164,4)
    for i in range(-12,13):
        m.box(RUBBER,(i*.987,29.924,68.138),(.394,3.076,.12),.192,steps=4)
    for x in (-14.83,14.83):
        m.rod(GOLD,(x,29.923,68.11),(x,29.923,68.211),.339,24)
        m.rod(DARK,(x,29.923,68.208),(x,29.923,68.229),.167,6)
    for sign in (-1,1):
        for k,r in enumerate((.313,.277) if sign<0 else (.277,.313)):
            x=-43.51 if sign<0 else 43.52
            y=27.18+1.65*k
            h=65.079+1.74*k
            socket=29.268+1.485*k
            cable=CORD_BLACK if k==0 else CORD_TEAL
            lead(m,cable,[(x,y,75.126),(x,y,70.836),(x-.96*sign,y+.41,68.105+.594*k),
                           (x-4.12*sign,socket,h+.414),(sign*31,socket,h-.29),
                           (sign*25.55,socket,h-.183),(sign*21,socket,h)],r)
            m.tube(DARK,[(sign*a,socket,h,b) for a,b in
                          ((17.08,.743),(18.12,.743),(19.142,.614),(21.414,.398))],24)
            for u in (17.516,18.384,18.82):
                m.collar(GOLD,(sign*u,socket,h),(1,0,0),.778,.527,.166,24)
        if sign>0:
            lead(m,CORD_BLACK,[(44.137,28,75.126),(44.137,28,70.836),(43.877,30.724,68.058),
                 (40.153,31.843,64.397),(34.66,31.739,63.657),(21,31.613,63.719)],.241)
            m.tube(DARK,[(x,31.613,63.719,r) for x,r in
                   ((17.08,.624),(18.121,.624),(19.042,.493),(21.201,.33))],20)
        for x in (26.444,34.443):
            m.box(DARK,(x*sign,29.874,65.28),(.997,4.69,4.734),.448,.097,3)
            m.box(GOLD,(x*sign,29.874,67.673),(1.132,4.33,.183),.429,.067,3)


def build(name,fabric_folder=None,sections=None):
    if fabric_folder:
        generate(fabric_folder)
    m=Desk()
    for part in (slab,pillars,drawer,chase,amplifier,pencils):
        start=len(m.vertices)
        part(m)
        if sections is not None:
            sections[part.__name__]=range(start,len(m.vertices))
    m.collision((0,0,73),(150,74,4))
    m.collision((50,-11.5,79.75),(28.29,19.5,9.5))
    m.collision((-41.5,-12,65.52),(39,43,10.36))
    m.collision((0,25.6,58.2),(121.8,2.4,25.12))
    return m.complete(name,340000)


if __name__=='__main__':
    export_model(__file__,build,with_textures=True)
