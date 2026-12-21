"""Presa su binario, forcella piegata, snodi e treccia del faretto. Quote in cm."""

from math import cos, sin, tau, radians, pi
from mathutils import Vector

from regia import DARK, GOLD, RUBBER, STEEL, COPPER


BRASS, INK, ALLOY, FELT = "MI_Ottone","MI_Metallo","MI_Alluminio","MI_Tela"
PAINT, CORD = "MI_GuscioFaro","MI_TrecciaFaro"
MARK, DIAL = "MI_TargaFaro","MI_FaseFaro"
PIVOT = -15.19
TILT = radians(21)
UP = (0,0,1)


def inclined(v):
    x,y,z = v
    return Vector((x,y*cos(TILT)-(z-PIVOT)*sin(TILT),PIVOT+y*sin(TILT)+(z-PIVOT)*cos(TILT)))


def basis(axis):
    w = Vector(axis).normalized()
    u = Vector((0,1,0)) if abs(w.x)>.75 else Vector((1,0,0))
    v = w.cross(u).normalized()
    return v.cross(w),v,w


def lathe(m,slot,profile,n=48,*,center=(0,0,0),axis=UP,solid=False,smooth=True):
    """Profilo esterno in ordine di quota crescente, ritorno sul foro interno."""
    u,v,w = basis(axis)
    origin = Vector(center)
    spokes = [u*cos(i*tau/n)+v*sin(i*tau/n) for i in range(n)]
    m.loft(slot,[[origin+w*d+spoke*r for spoke in spokes] for d,r in profile],
           smooth,closed=not solid)


def screw(m,point,axis,angle,size=1.):
    u,v,w = basis(axis)
    base = Vector(point)
    def at(x,y,h):
        return base+size*(u*(x*cos(angle)-y*sin(angle))+v*(x*sin(angle)+y*cos(angle))+w*h)
    for slot,profile in (
        (RUBBER,((-.039,.306),(.024,.306),(.052,.274))),
        (DARK,((.028,.24),(.088,.24)))):
        lathe(m,slot,[(d*size,r*size) for d,r in profile],20,
              center=base,axis=w,solid=True)
    for sign in (-1,1):
        m.loft(STEEL,[[at(sign*r*cos(a),sign*r*sin(a),d)
                       for a in (cut+(pi-2*cut)*j/10 for j in range(11))]
                      for d,r,cut in ((.058,.253,.139),(.104,.254,.139),
                                      (.139,.23,.162),(.157,.193,.204))])


def track(m):
    """Tratto dimostrativo. La stanza ha già le sue due barre da 834 cm."""
    for side in (-1,1):
        m.box(INK,(0,side*2.206,1.904),(66,.588,4.85),.084,.071,4)
        m.box(INK,(0,side*1.713,-.254),(66,1.414,.493),.064,.051,3)
        m.box(INK,(0,side*1.823,2.095),(66,.199,1.983),.061,.029,3)
        m.box(DARK,(0,side*1.729,3.994),(66,1.19,.783),.06,.051,3)
        for k in range(3):
            m.box(RUBBER,(0,side*1.559,1.238+.79*k),(66,.483,.609),.061,.058,3)
            m.box(COPPER,(0,side*1.31,1.238+.79*k),(65.996,.149,.282),.051,.031,3)
    m.box(INK,(0,0,4.238),(66,4.971,.524),.094,.045,4)
    m.box(STEEL,(0,0,3.832),(66,1.174,.348),.058,.048,3)


def adapter(m):
    # La battuta alta entra di mezzo centimetro nel profilo esistente.
    m.box(DARK,(0,0,-.478),(10.218,1.899,.956),.357,.096,5)
    for sign in (-1,1):
        m.box(RUBBER,(0,sign*1.844,-.632),(10.325,1.146,.316),.295,.095,5)
    m.box(INK,(0,0,-1.035),(11.81,5.742,.682),.756,.14,7)
    m.box(BRASS,(0,0,-1.396),(11.572,5.573,.178),.686,.048,7)
    m.box(PAINT,(0,0,-2.059),(11.543,5.558,1.239),.711,.259,8)
    m.box(DARK,(0,0,-2.699),(10.991,5.149,.272),.598,.103,6)
    m.box(INK,(0,0,-2.998),(10.831,5.079,.46),.561,.159,7)
    # Linguetta di blocco della presa e riferimenti della manovra.
    m.box(DARK,(-3.763,.681,-3.22),(2.248,2.928,.311),.805,.092,6)
    m.rod(BRASS,(-3.82,.146,-3.199),(-3.82,.146,-3.519),.721,32)
    m.box(PAINT,(-3.82,1.218,-3.542),(1.132,2.987,.46),.474,.136,7)
    for k in range(4):
        m.box(STEEL,(-3.82,1.469+k*.261,-3.783),(.842,.126,.112),.057,.042,4)
    screw(m,(-3.82,.146,-3.76),(0,0,-1),.573)
    for side in (-1,1):
        for x in (-4.741,4.741):
            screw(m,(x,side*2.761,-1.974),(0,side,0),x*.483+side,.856)
        screw(m,(side*4.385,-1.697,-3.204),(0,0,-1),side*.67)
        m.box(FELT,(0,side*2.726,-2.022),(3.86,.164,.702),.076,.048,4)
        for x in range(-4,5):
            m.box(INK,(x*.39,side*2.831,-2.022),(.196,.105,.689),.046,.028,3)
    # Sul lato inferiore si vedono la scala 0–3 e la rotella zigrinata.
    p = (3.623,.246,-3.202)
    def part(slot,profile):
        lathe(m,slot,profile,40,axis=(0,0,-1),center=p,solid=True)
    part(DARK,((-.02,1.434),(.087,1.448),(.163,1.393)))
    part(DIAL,((.132,1.357),(.184,1.357),(.201,1.32)))
    part(BRASS,((.181,.836),(.314,.857),(.344,.814)))
    part(RUBBER,((.325,.787),(.567,.787),(.661,.714),(.684,.607)))
    for i in range(20):
        a = i*tau/20
        m.rod(DARK,(p[0]+.775*cos(a),p[1]+.775*sin(a),-3.548),
              (p[0]+.775*cos(a),p[1]+.775*sin(a),-3.795),.066,7)
    m.box(COPPER,(p[0]-.394,p[1],-3.89),(.649,.158,.068),.059,.028,3)
    # Coda del convertitore, arretrata per tenere il cavo fuori dalla forcella.
    m.box(PAINT,(0,-3.712,-2.868),(3.915,4.417,1.793),.599,.287,6)
    m.box(DARK,(0,-3.753,-3.751),(3.673,4.091,.382),.544,.118,5)
    for sign in (-1,1):
        screw(m,(sign*1.194,-4.631,-3.925),(0,0,-1),sign*.31,.916)
    lathe(m,DARK,[(-4.063,1.777),(-3.991,1.96),(-3.841,2.028),(-3.092,2.033)],48,solid=True)
    lathe(m,BRASS,[(-4.917,1.438),(-4.849,1.544),(-4.347,1.544),
                   (-4.266,1.711),(-4.054,1.711),(-3.964,1.594)],48,solid=True)
    lathe(m,STEEL,[(-5.964,1.142),(-4.867,1.142)],40,solid=True)
    lathe(m,RUBBER,[(-5.821,1.298),(-5.646,1.298),(-5.635,1.216),
                    (-5.254,1.216),(-5.216,1.301),(-4.891,1.301)],40,solid=True)
    lathe(m,INK,[(-6.486,1.68),(-6.341,1.759),(-5.939,1.743),(-5.795,1.621)],48,solid=True)
    for i in range(24):
        a = i*tau/24
        x,y = 1.544*cos(a),1.544*sin(a)
        m.rod(DARK,(x,y,-4.444),(x,y,-4.738 if i%6==0 else -4.631),.035,6)


def yoke(m):
    # Sezione costante dell'alluminio piegato sulle due spalle.
    path = [(-7.687,z,pi) for z in (PIVOT,-9.821,-8.874)]
    for sign in (-1,1):
        for j in range(15):
            a = (pi if sign<0 else pi/2)-j*pi/28
            path.append((sign*5.915+1.772*cos(a),-8.547+1.772*sin(a),a))
    path.extend([(7.687,z,0.) for z in (-8.874,-9.821,PIVOT)])
    cross = []
    for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for k in range(6):
            a = (i+k/5)*tau/4
            cross.append((sx*.328+.146*cos(a),sy*1.317+.146*sin(a)))
    m.loft(INK,[[(x-cos(a)*u,v,z-sin(a)*u) for u,v in cross] for x,z,a in path])
    # Nervatura applicata continua lungo i bordi della staffa.
    for sign in (-1,1):
        m.tube(BRASS,[(x,sign*1.429,z,.064) for x,z,a in path],8)
    for sign in (-1,1):
        # Gole delle due razze anteriori e inserto metallico.
        for side in (-1,1):
            m.box(DARK,(sign*8.15,side*.824,-10.774),(.145,.184,3.063),.056,.044,3)
        m.box(PAINT,(sign*8.121,0,-10.711),(.175,1.133,3.67),.081,.061,4)
        for z in (-9.423,-11.982):
            screw(m,(sign*8.185,0,z),(sign,0,0),z*.361,.829)
        joint(m,sign)


def joint(m,sign):
    center = (0,0,PIVOT)
    axis = (sign,0,0)
    def turned(slot,profile,n=48,solid=True):
        lathe(m,slot,profile,n,center=center,axis=axis,solid=solid)
    turned(DARK,((5.946,1.574),(6.489,1.654),(6.57,1.562)))
    turned(BRASS,((6.481,1.506),(6.656,1.539),(6.687,1.442),(7.289,1.442)))
    turned(RUBBER,((6.986,1.633),(7.104,1.648),(7.451,1.526)))
    turned(INK,((7.216,2.087),(7.361,2.168),(8.061,2.168),(8.191,2.04)))
    turned(GOLD,((8.121,2.069),(8.222,2.004),(8.255,1.919),(8.233,1.888),(8.106,1.888)),solid=False)
    turned(PAINT,((8.171,1.926),(8.244,1.901),(8.28,1.807)))
    for j in range(-9,10):
        a = radians(j*10)
        outer = 1.809
        inner = 1.514 if j%3==0 else 1.638
        m.rod(GOLD if j else COPPER,(sign*8.277,inner*sin(a),PIVOT-inner*cos(a)),
              (sign*8.277,outer*sin(a),PIVOT-outer*cos(a)),.044 if j%3==0 else .03,7)
    turned(DARK,((8.207,1.302),(8.38,1.475),(8.496,1.333)))
    turned(BRASS,((8.369,1.309),(8.502,1.366),(8.631,1.366),(8.683,1.282)))
    turned(RUBBER,((8.615,1.192),(9.114,1.191),(9.227,1.098)))
    for j in range(24):
        a = j*tau/24
        m.rod(DARK,(sign*8.703,1.184*sin(a),PIVOT+1.184*cos(a)),
              (sign*9.111,1.184*sin(a),PIVOT+1.184*cos(a)),.092,8)
    # La brugola scende sotto la faccia piana della testa.
    lathe(m,BRASS,((9.159,.815),(9.236,.911),(9.328,.911),(9.39,.793),
                   (9.39,.454),(9.344,.389),(9.159,.389)),6,
          center=center,axis=axis,smooth=False)
    turned(DARK,((9.193,.402),(9.24,.402)),6)
    # Indice mobile allineato alla direzione dell'asse ottico.
    a = TILT
    m.rod(COPPER,(sign*8.681,1.113*sin(a),PIVOT-1.113*cos(a)),
              (sign*8.395,1.614*sin(a),PIVOT-1.614*cos(a)),.082,10)


def cable(m):
    def gland(p,axis):
        for slot,profile,n in (
            (RUBBER,((-.072,.836),(.073,.836),(.134,.727)),28),
            (BRASS,((.086,.735),(.167,.803),(.614,.803),(.705,.72)),6),
            (DARK,((.659,.64),(.761,.628),(.861,.525),(1.625,.394)),28)):
            lathe(m,slot,profile,n,center=p,axis=axis,solid=True)
        for i in range(4):
            t,r = .892+i*.178,.548-i*.029
            lathe(m,RUBBER,[(t,r-.047),(t+.041,r),(t+.103,r),(t+.136,r-.056)],
                  22,center=p,axis=axis,solid=True)
    p = Vector((0,-4.63,-3.917))
    q = inclined((0,-2.498,-9.48))
    direction = Vector((0,-sin(TILT),cos(TILT)))
    gland(p,(0,0,-1))
    gland(q,direction)
    # Due tratti rettilinei prima dell'ansa di servizio.
    start,end = p+Vector((0,0,-1.566)),q+direction*1.557
    outer = Vector((-.394,-8.011,-7.411))
    def curve(a,b,c,d):
        return [a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3
                for t in (j/18 for j in range(18))]
    points = curve(start,start-Vector((0,0,1.953)),outer+Vector((0,0,2.047)),outer)
    points += curve(outer,outer-Vector((0,0,1.872)),end+direction*1.433,end)+[end]
    m.tube(CORD,[(*v,.244) for v in points],14)
