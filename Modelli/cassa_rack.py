"""Cassa da regia in noce, con vaschette, lamiera asolata e ruote gemellate.

Quote in cm. Riferimenti, fotografie e destinazione in docs/arte/rack.md.
"""

from math import cos, sin, pi, tau, radians
from regia import STEEL, DARK, RUBBER, WOOD, GOLD, TEAL, COPPER

FRONT = (90, 0, 0)
SIDE = (90, 0, 90)


def surround(m, slot, at, profiles, n=6, closed=False):
    """Battute, guarnizioni e vaschette con raggi indipendenti in sezione."""
    def loop(w, h, r, depth):
        return [at(sx*(w/2-r)+r*cos(a), sy*(h/2-r)+r*sin(a), depth)
                for k, (sx, sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
                for a in ((k+j/n)*pi/2 for j in range(n+1))]
    start = len(m.faces)
    m.loft(slot,[loop(*p) for p in profiles],closed=closed)
    # Le facce della cornice restano piane anche se le pareti sono curve.
    for j in range(len(profiles) if closed else len(profiles)-1):
        if profiles[j][-1] == profiles[(j+1) % len(profiles)][-1]:
            for i in range(4*(n+1)):
                m.surface[start+j*4*(n+1)+i] = (slot,False)


def screw(m, center, axis, radius=.35, slot=STEEL):
    """Testa bombata e cava esagonale nera con bocca svasata."""
    def point(a, r):
        return (*(q+a*radius*t for q,t in zip(center,axis)),radius*r)
    m.tube(slot, [point(h,r) for h,r in ((-.23,1),(.09,1),(.28,.92),(.42,.68))], 14)
    m.tube(RUBBER,[point(.39,.46),point(.44,.43)],6,smooth=False)


def lid(m):
    # Fasce in noce, coperchio con scasso decentrato e battuta del coperchio.
    def top(x,y,h):
        return x,2+y,h
    def vent(x,y,h):
        return x,10+y,h

    m.box(WOOD,(0,2,8),(62,54,4),2.18,.54,8)
    rings = [(60.98,52.98,1.67,116),(61.68,53.68,2.02,116.16),
             (62,54,2.18,116.51),(62,54,2.18,119.56),
             (61.86,53.86,2.11,119.82),(61.51,53.51,1.935,120.024),
             (60.92,52.92,1.64,120.1)]
    # Le due battute non sono concentriche. Lo scasso è arretrato di 8 cm.
    surround(m, WOOD, top, rings+[(47.93,20.98,1.47,120.1),
             (47.74,20.79,1.375,120.03),(47.74,20.79,1.375,119.25)], 10)
    # Tre contorni da quattro angoli e undici vertici per angolo.
    for i in range(len(m.vertices)-3*4*11,len(m.vertices)):
        m.vertices[i].y += 8

    for z in (6.86,116.673):
        surround(m,DARK,top,[(62,54,2.18,z-.156),(62.04,54.04,2.2,z-.124),
                  (62.04,54.04,2.2,z+.124),(62,54,2.18,z+.156)],8,True)
        surround(m,GOLD,top,[(62.02,54.02,2.19,z-.077),(62.087,54.087,2.2235,z-.054),
                  (62.087,54.087,2.2235,z+.054),(62.02,54.02,2.19,z+.077)],8,True)
    # Il filetto e il telaio non superano il piano d'appoggio delle cuffie.
    surround(m,GOLD,vent,[(47.68,20.73,1.35,119.47),(47.68,20.73,1.35,120.04),
              (47.54,20.59,1.28,120.1),(47.24,20.29,1.13,120.1),
              (47.14,20.19,1.08,120.048),(47.14,20.19,1.08,119.47)],7,True)
    surround(m,DARK,vent,[(47.09,20.14,1.06,119.56),(47.09,20.14,1.06,120.015),
              (46.92,19.97,.975,120.1),(40.94,17.92,.1,120.1),
              (40.94,17.92,.1,119.64)],7,True)
    m.box(RUBBER,(0,10,119.42),(46,19,.49),1.,.092,4)
    for side in (-1,1):
        for i in range(-15,16):
            # L'invito arrotondato scende fino al fondo fonoassorbente.
            surround(m,DARK,lambda u,v,h:(1.32*i+u,10+side*4.48+v,h),
                     [(1.32,8.96,.053,120.1),(.805,8.222,.397,120.1),
                      (.705,8.122,.347,120.061),(.658,8.075,.323,119.995),
                      (.658,8.075,.323,119.56)],4)
            # L'asola attraversa la lamiera. La tela rimane visibile sul fondo.
            del m.faces[-2:], m.surface[-2:]
        for v in (-8.43,0.,8.43):
            screw(m,(side*22,10+v,120.069),(0,0,1),.333)


def cheek(m, side):
    # Le maniglie si richiudono nella fresata. Il rivestimento è ripiegato
    # sul bordo della vaschetta e fissato sulla spalla piana.
    def wall(u,v,w):
        return side*w,2+side*u,63+v
    surround(m,WOOD,wall,[(53.18,105.18,.76,26.83),(53.72,105.72,1.03,26.95),
             (53.92,105.92,1.13,27.28),(53.92,105.92,1.13,30.23),
             (53.737,105.737,1.0385,30.59),(53.23,105.23,.785,30.85),
             (52.54,104.54,.44,30.92),(18.66,10.48,1.65,30.92),
             (18.66,10.48,1.65,29.53)],8)
    for sign in (-1,1):
        y = 2+sign*24.3
        m.box(DARK,(side*30.926,y,63),(.382,101.38,.058),.17,.026,3,SIDE)
        m.box(GOLD,(side*30.962,y,63),(.209,101.17,.062),.097,.023,3,SIDE)
        m.box(DARK,(side*28.88,2+sign*26.97,63),(.51,104.41,.086),.2,.03,3,FRONT)
        m.box(GOLD,(side*28.88,2+sign*27.017,63),(.242,104.2,.082),.107,.03,3,FRONT)
    surround(m,RUBBER,wall,[(22.08,13.69,1.91,30.842),(22.08,13.69,1.91,30.976),
             (21.909,13.519,1.8245,31.036),(18.43,10.4,1.58,31.036),
             (18.43,10.4,1.58,30.831)],7,True)
    surround(m,DARK,wall,[(21.64,13.25,1.69,30.955),(21.64,13.25,1.69,31.141),
             (21.49,13.1,1.615,31.21),(18.93,10.825,1.92,31.21),
             (18.631,10.526,1.77,31.153),(18.424,10.319,1.665,31.04),
             (17.91,9.805,1.408,30.3),(17.65,9.545,1.278,30.176),
             (17.23,9.125,1.068,30.123)],7)
    # Il tappo iniziale della loft chiuderebbe il vano della maniglia.
    del m.faces[-2], m.surface[-2]
    for sign in (-1,1):
        for u,v in ((0,5.905),(9.818,5.408),(-9.818,5.408),(10.114,0.38)):
            screw(m,wall(u*sign,v*sign,31.179),(side,0,0),.385)
    m.box(TEAL,wall(0,2.19,30.67),(12.48,3.717,1.19),.59,.189,5,SIDE)
    m.box(DARK,wall(0,2.522,31.274),(9.461,1.795,.213),.349,.075,4,SIDE)
    for i, size in enumerate((.29,.63,1.01,.54,1.19,.74,.31)):
        m.box(GOLD,wall((i-3)*.361,2.522,31.396),(.182,size,.071),.083,steps=3,rotation=SIDE)
    for sign in (-1,1):
        for v in (1.24,3.25):
            screw(m,wall(sign*5.499,v,31.252),(side,0,0),.336)
        m.box(DARK,wall(sign*5.95,1.914,31.118),(1.06,2.108,1.24),.321,.174,4,SIDE)
        m.rod(STEEL,wall(sign*5.12,2.145,31.284),
              wall(sign*7.539,2.145,31.284),.487,20)
        m.collar(GOLD,wall(sign*6.568,2.145,31.284),(0,1,0),.637,.462,.266,22)
        m.collar(RUBBER,wall(sign*6.78,2.145,31.284),(0,1,0),.607,.437,.145,20)
    # Anima cromata, con giunzione del rivestimento sotto le due ghiere.
    path = [(-7.43,2.145)]
    path.extend((-7.43-.501*sin(j*pi/8),1.644+.501*cos(j*pi/8)) for j in range(1,5))
    path.extend((-7.03-.901*cos(j*pi/12),-1.536-.901*sin(j*pi/12)) for j in range(7))
    path.extend([(-u,v) for u,v in reversed(path)])
    m.tube(STEEL,[(*wall(u,v,31.284),.483) for u,v in path],18)
    profile = ((0,.936),(3.675,.913),(4.26,.959),(4.433,1.017),
               (4.72,1.017),(4.88,.937),(4.91,.775))
    m.tube(RUBBER,[(*wall(u,-2.437,31.284),r) for u,r in
           [(-u,r) for u,r in reversed(profile[1:])]+list(profile)],24)
    for sign in (-1,1):
        for u,r in ((5.12,.744),(5.466,.692)):
            m.collar(DARK if r>.7 else GOLD,wall(sign*u,-2.437,31.284),(0,1,0),r,.471,.343,24)
        for j in range(6):
            m.collar(DARK,wall(sign*(3.46-.49*j),-2.437,31.284),
                     (0,1,0),.944,.905,.128,22)


def louvres(m, side, z):
    def at(u,v,w):
        return side*w,2+side*u,z+v
    m.box(RUBBER,at(0,0,30.933),(26.601,14.971,.199),1.417,.073,5,SIDE)
    m.box(RUBBER,at(0,0,31.039),(24.132,12.531,.096),1.12,steps=4,rotation=SIDE)
    surround(m,DARK,at,[(26.255,14.625,1.244,30.961),(26.255,14.625,1.244,31.107),
             (26.04,14.41,1.137,31.196),(23.43,12.145,.98,31.196),
             (23.254,11.969,.892,31.125),(23.254,11.969,.892,31.013)],5,True)
    for sign in (-1,1):
        for v in (-6.416,0,6.416):
            screw(m,at(sign*12.361,v,31.181),(side,0,0),.31)
    # Tettoie imbutite con le due orecchie richiamate sul foglio.
    for i in range(-4,5):
        sections = []
        for u,k in ((-11.607,.04),(-11.463,.292),(-10.969,.856),(-10.37,1),
                    (10.37,1),(10.969,.856),(11.463,.292),(11.607,.04)):
            sections.append([at(u,i*1.253+a,31.075+b*k) for a,b in
                           ((.511,-.043),(.594,.039),(.566,.194),(.466,.39),
                            (.245,.6),(-.012,.714),(-.235,.76),(-.275,.645),
                            (-.122,.594),(.16,.44),(.329,.213),(.401,-.016))])
        m.loft(DARK,sections)

def handle(m, side, z):
    x = side*28.88
    # Ogni presa appoggia sulla costa con due rosette e due distanziali.
    for sign in (-1,1):
        h = z+sign*3.1
        for y,r,t,slot in ((-25.127,.893,.233,RUBBER),(-25.287,.883,.165,GOLD),
                           (-25.473,.797,.248,TEAL),(-25.682,.687,.22,DARK)):
            m.rod(slot,(x,y+.5*t,h),(x,y-.5*t,h),r,20)
    path = [(x,-25.74,z-3.1,.494)]
    for sign in (-1,1):
        for j in range(7):
            a = (j if sign < 0 else 6-j)*pi/12
            path.append((x,-27.62-.74*sin(a),z+sign*(2.36+.74*cos(a)),.493))
    m.tube(DARK,path+[(x,-25.74,z+3.1,.494)],20)
    m.rod(RUBBER,(x,-28.36,z-1.833),(x,-28.36,z+1.833),.748,22)
    for sign in (-1,1):
        for u,r,slot in ((2.024,.619,DARK),(1.802,.787,GOLD),(1.596,.781,DARK)):
            m.collar(slot,(x,-28.36,z+sign*u),(0,0,1),r,.486,.217,24)
        for i in range(5):
            m.collar(DARK,(x,-28.36,z+sign*(.155+.281*i)),(0,0,1),.769,.74,.121,20)


def corner(m, sx, sy, up):
    # La lamiera segue il raggio del mobile e risvolta sulla faccia del coperchio.
    def point(u,v,h):
        return sx*(31-u), 2+sy*(27-v), (120.1 if up else 6)+h*(1 if up else -1)
    place = [(u,0,0,1) for u in (6.974,6.829,6.496,2.18)]
    place.extend((2.18*(1-sin(a)),2.18*(1-cos(a)),sin(a),cos(a))
                 for a in (i*pi/20 for i in range(1,11)))
    place.extend((0,v,1,0) for v in (6.496,6.829,6.974))
    profile = ((-.11,-3.11),(.071,-3.11),(.169,-3.032),(.189,-2.881),
               (.189,-.54),(.13,-.25),(-.018,-.024),(-.251,.128),
               (-.512,.19),(-1.55,.19),(-1.665,.13),(-1.673,-.085),
               (-.65,-.121),(-.173,-.605))
    def jacket(slot, shape):
        rings=[]
        for i,(u,v,nx,ny) in enumerate(place):
            j=min(i,len(place)-i-1)
            k=(.38,.865,.976,1.)[min(j,3)]
            ring=[point(u-nx*d,v-ny*d,h*k-.9*(1-k)) for d,h in shape]
            rings.append(ring if sx*sy*(1 if up else -1)>0 else list(reversed(ring)))
        m.loft(slot,rings)
    jacket(DARK,profile)
    jacket(GOLD,((.164,-1.917),(.215,-1.907),(.215,-1.772),(.163,-1.762)))
    m.box(DARK,point(2.86,2.86,.078),(5.864,5.864,.316),2.231,.131,6)
    for u,v in ((4.342,1.151),(1.151,4.342)):
        screw(m,point(u,v,.212),(0,0,1 if up else -1),.409)
    for u,v,axis in ((4.936,-.178,(0,sy,0)),(-.178,4.936,(sx,0,0))):
        screw(m,point(u,v,-1.401),axis,.427)


def caster(m, x, y, angle, brake):
    # Le piastre restano parallele alla base. Sotto il cuscinetto ruotano
    # insieme forcella, pedale e ruote. Il perno è disassato di 12 mm.
    m.box(DARK,(x,y,5.913),(5.93,6.17,.304),.765,.11,4)
    for a in (-2.32,2.32):
        for b in (-2.48,2.48):
            screw(m,(x+a,y+b,5.76),(0,0,-1),.325)
    m.tube(STEEL,[(x,y,h,r) for h,r in ((4.98,1.28),(5.08,1.61),(5.213,1.61),
           (5.278,1.347),(5.477,1.347),(5.512,1.784),(5.766,1.784))],28)
    m.collar(RUBBER,(x,y,5.328),(0,0,1),1.585,1.324,.138,28)
    first = len(m.vertices)
    m.box(DARK,(0,-.55,4.674),(3.96,4.513,.647),1.128,.237,4)
    m.rod(STEEL,(-2.282,-1.2,2.1),(2.282,-1.2,2.1),.471,20)
    for s in (-1,1):
        m.box(DARK,(s*1.973,-.983,3.376),(3.101,3.947,.289),1.383,.115,4,SIDE)
        # Profilo del battistrada con due sottili gole di scarico.
        profile = ((.179,1.749),(.237,1.937),(.38,2.06),(.529,2.1),
                   (.656,2.1),(.689,2.056),(.738,2.056),(.777,2.1),
                   (1.185,2.1),(1.228,2.056),(1.272,2.056),(1.315,2.1),
                   (1.512,2.1),(1.599,2.028),(1.709,1.847),(1.714,1.484))
        m.tube(RUBBER,[(s*u,-1.2,2.1,r) for u,r in profile],32)
        m.tube(TEAL,[(s*u,-1.2,2.1,r) for u,r in
               ((1.672,1.522),(1.736,1.542),(1.813,1.399),(1.809,1.352),
                (1.767,1.292),(1.767,.875),(1.848,.779))],28)
        m.collar(GOLD,(s*2.174,-1.2,2.1),(1,0,0),.737,.47,.13,24)
        m.tube(STEEL,[(s*u,-1.2,2.1,.568) for u in (2.213,2.417)],6,smooth=False)
        m.rod(DARK,(s*2.402,-1.2,2.1),(s*2.464,-1.2,2.1),.351,14)
    if brake:
        # Il risalto color rame indica il lato da premere con la punta del piede.
        m.rod(STEEL,(-2.224,-2.285,4.39),(2.224,-2.285,4.39),.317,14)
        m.box(DARK,(0,-3.446,4.256),(2.914,3.165,.46),.351,.128,3,(-5,0,0))
        m.box(COPPER,(0,-4.41,4.466),(2.47,1.006,.329),.206,.109,3,(8,0,0))
        for i in (-1,0,1):
            m.rod(DARK,(-.955,-4.41+i*.243,4.624+i*.035),
                  (.955,-4.41+i*.243,4.624+i*.035),.056,8)
    c, s = cos(radians(angle)), sin(radians(angle))
    for i in range(first,len(m.vertices)):
        v = m.vertices[i]
        v.x,v.y = x+v.x*c-v.y*s,y+v.x*s+v.y*c


def cabinet(m):
    lid(m)
    for side in (-1,1):
        cheek(m,side)
        for z in (29,96):
            louvres(m,side,z)
        for z in (14,111):
            handle(m,side,z)
        for end in (-1,1):
            for up in (False,True):
                corner(m,side,end,up)
        caster(m,24*side,-18,23 if side>0 else -35,True)
        caster(m,24*side,19,161 if side>0 else -127,False)
