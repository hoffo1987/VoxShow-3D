"""Sassofono tenore su culla. Le quote del corpo precedono l'inclinazione sul supporto."""

from math import cos, sin, pi, tau

from banco_film import (
    BLACK, CHINA, DARK, GOLD, NUT, OAK, SILVER, cord, disc, plate, ring, screw, tilt, turn,
)


D = 12.7


def bell_section(s, radius, sides=56):
    # Campana rivolta di tre quarti. Le sezioni restano normali all'asse curvo.
    a = max(0, s-11)/34
    c, h = cos(.59), sin(.59)
    u = 34*(1-cos(a))
    z = min(s,11)+34*sin(a)
    out = []
    for i in range(sides):
        t = i*tau/sides
        p, q = radius*cos(t), radius*sin(t)
        out.append((20+(u+p*cos(a))*c+q*h, -D-(u+p*cos(a))*h+q*c, z-p*sin(a)))
    return out


def horn(m):
    path = [(0,-D,z,4.55-.041*z) for z in (71,65,41,20,3,0)]
    for i in range(1,25):
        a = i*pi/24
        path.append((10-10*cos(a),-D,-10*sin(a),4.55+.67*i/24))
    m.tube(GOLD,path+[(20,-D,.3,5.23)],36)
    # Il bordo rullato ritorna nella gola. Fondo e tratto interno bruniti.
    wall = [(0,5.22),(6,5.55),(11,5.84),(16,6.1),(21,6.5),(26,6.8),
            (31,7.1),(35,7.59),(38,8.35),(40,9.3),(41.8,10.48),(42.7,11.44)]
    lip = [(42.64,11.78),(42.83,12.02),(43.18,12.04),(43.41,11.78),(43.32,11.45)]
    profile = wall+lip+[(s+.14,r-.26) for s,r in reversed(wall)]
    first = len(m.faces)
    m.loft(GOLD,[bell_section(*p) for p in profile],closed=True)
    for k in range(first+23*56,first+28*56):
        m.surface[k] = (DARK, True)
    m.loft(DARK,[bell_section(s,5.13) for s in (.31,.43)])
    # Due filetti torniti a mano seguono la curvatura della campana.
    for s,r,slot in ((34,7.47,GOLD),(35.2,7.65,SILVER)):
        m.loft(slot,[bell_section(s+ds,r+dr,40) for ds,dr in (
            (-.22,-.13),(-.21,.06),(-.05,.17),(.17,.18),(.25,-.08))],closed=True)
    # Frettature e nervatura di rinforzo sotto il gomito.
    for x,z,r,w in ((0,1.3,4.74,1.7),(20,1.36,5.54,1.9),(0,69,2.1,3.8)):
        m.tube(GOLD,[(x,-D,z+f*w,r+b) for f,b in (
            (-.52,-.19),(-.49,.08),(-.39,.08),(-.36,0),(.36,0),(.4,.08),(.5,.08))],28)
        m.rod(DARK,(x,-D,z-.13),(x,-D,z+.13),r+.028,28)
    for d in (-.81,.81):
        m.tube(GOLD,[(10-(14.53+.66*i/24)*cos(a),-D+d,-(14.53+.66*i/24)*sin(a),.24)
                     for i in range(2,23) for a in [i*pi/24]],8)
    # Staffa traforata tra fusto e campana.
    ring(m,GOLD,8.47,D,21,4.75,3.84,1.34)
    for sign in (-1,1):
        m.rod(GOLD,(1.9,-D,21+sign*3.4),(5.5,-D,21+sign*2.83),.65)
        m.rod(GOLD,(11.5,-D,21+sign*2.83),(17.6,-D,21+sign*3.4),.65)


def neck(m):
    profile = [(0,70,1.67),(0,73,1.62),(.78,77,1.56),(.92,79.7,1.5),
               (.4,82.1,1.48),(-1,84.2,1.45),(-3.1,85.9,1.42),(-5.4,87.05,1.38),
               (-8,87.45,1.35),(-10.4,87.16,1.31),(-12.8,86.29,1.27),
               (-16.45,84.18,1.19),(-19,83.17,1.12),(-21.3,82.84,1.06),(-25,83.2,1)]
    m.tube(GOLD,[(x,-D,z,r) for x,z,r in profile],30)
    # Rinvio del portavoce e vite del tenone.
    cord(m,GOLD,.19,[(2,-D,69.8),(2.65,-D,75),(3.1,-D,80.8),(1.6,-D,84.2),
                     (-2,-D,87.83),(-6.6,-D,89.58),(-10.55,-D,89.2)],10)
    for x,z,w in ((2,70,1.04),(2.5,79,.78)):
        disc(m,GOLD,x,D-.65,z,w,1.35,16)
        screw(m,x,D+.65,z,.54)
    # Astina della chiave di ottava e leva per il pollice sinistro.
    cord(m,GOLD,.21,[(2,-D,70),(3.39,-D,68.41),(3.5,-D,60),
                     (1.89,-D+2,57.4),(.85,-D+3.35,57.4)],8)
    plate(m,BLACK,.55,D-3.37,57.45,3.54,2.38,.69,1.05,.21,2,-14)
    for z,r,h in ((88.03,.54,1.01),(88.87,.93,.32),(89.18,.88,.29)):
        m.rod(GOLD,(-10.55,-D,z),(-10.55,-D,z+h),r,16)
    start = len(m.vertices)
    # Sughero, becco d'ebanite, ancia piana e fascetta a due viti.
    m.rod(OAK,(.4,-D,0),(-4,-D,0),1.16,24)
    rings = []
    for x,r,z in ((-2,1.46,0),(-2.31,1.67,0),(-4,1.65,0),(-7,1.51,-.14),
                  (-9,1.37,-.28),(-10.8,.94,-.71),(-13.7,.45,-1.2),(-14,.3,-1.31)):
        rings.append([(x,-D+max(r,1.06)*cos(a),z-r*sin(a)) for a in (i*tau/24 for i in range(24))])
    m.loft(BLACK,rings)
    m.box(OAK,(-9,-D,-1.69),(10.28,1.92,.17),.68)
    for x in (-4.65,-7.42):
        m.rod(GOLD,(x-.28,-D,-.11),(x+.28,-D,-.11),1.78,24)
        disc(m,GOLD,x,D-1.6,-1.74,.4,3.2,12)
        screw(m,x,D+1.6,-1.74,.42)
    m.box(GOLD,(-6,-D-1.56,-.11),(3.2,.25,1.08),.09)
    tilt(m,start,-21.7,0,82.86,-10)


def pad(m,x,z,d,r,pearl=False):
    # Camino, pelle scura visibile nel gioco e piattello con labbro ribattuto.
    n = 24 if r>2.3 else 18
    turn(m,GOLD,x,z,[(d-2.42,r*.84),(d-.17,r*.84),(d-.09,r*.91),(d,r*.91)],n)
    disc(m,DARK,x,d-.02,z,r*.95,.35,n)
    turn(m,GOLD,x,z,[(d+.24,r*.96),(d+.27,r),(d+.64,r),(d+.77,r*.95),
                     (d+.86,r*.72),(d+.95,r*.24)],n)
    if pearl:
        turn(m,GOLD,x,z,[(d+.8,.66),(d+1.35,.62),(d+1.57,1.31),
                         (d+1.81,1.34),(d+1.9,1.23)],20)
        # Concavità del bottone, senza invertire le normali della superficie.
        inset = [(1.88,1.14),(2.01,1.14),(2.11,1.01),(2.07,.75),(2.01,.32)]
        m.loft(CHINA,[[(x+r*cos(a),-d-v,z+r*sin(a)) for a in (i*tau/24 for i in range(24))]
                      for v,r in inset])
    else:
        disc(m,GOLD,x,d+.91,z,.37,.14,12)


def axle(m,x,d,z0,z1,axis=0):
    m.rod(SILVER,(x,-d,z0-.51),(x,-d,z1+.51),.21,10)
    m.rod(GOLD,(x,-d,z0+.38),(x,-d,z1-.38),.34,12)
    for z in (z0,z1):
        m.rod(GOLD,(x,-d,z),(axis+(x-axis)*.51,-D-.6,z),.38)
        disc(m,GOLD,x,d-.47,z,.57,.99,14)
        screw(m,x,d+.5,z,.33,43)


def touch(m,ax,depth,x,z,d,r,pearl=False):
    pad(m,x,z,d,r,pearl)
    sign = 1 if x>ax else -1
    m.rod(GOLD,(ax,-depth,z-.56),(ax,-depth,z+.56),.48)
    cord(m,GOLD,.27,[(ax,-depth,z),(ax+.85*sign,-depth-.47,z),
                     (x-sign*r*.8,-d-.61,z),(x,-d-.69,z)],8,3)
    # Molla di richiamo avvolta attorno al perno con coda sotto la leva.
    m.tube(DARK,[(ax+sign*.423*cos(a),-depth-.423*sin(a),z+.68+i*.016,.069)
                 for i in range(31) for a in [tau*i/10]],6)
    m.rod(DARK,(ax+sign*.423,-depth,z+1.16),(ax+sign*.93,-depth-.34,z),.083,6)


def keys(m):
    # Mani destra e sinistra, con il castelletto delle chiavi laterali.
    for sign,offset,z0,z1,stack in (
        (-1,4.07,46.8,61.35,(49.1,53.35,57.85)),
        (1,4.66,28.5,43.35,(30.61,35.42,40.31))):
        x = sign*offset
        axle(m,x,D+2.11,z0,z1)
        for k,z in enumerate(stack):
            touch(m,x,D+2.11,sign*(k-1)*.43,z,D+5.25-.041*z,2.01-.18*(sign<0),True)
        axle(m,-x,D+1.37,z0-.28,z1+.59)
        for k in range(3):
            z = z0+3.26+3.79*k
            end = -x-sign*(2.08+.42*k)
            cord(m,GOLD,.24,[(-x,-D-1.37,z-1.23),(-x,-D-2,z),
                             (end,-D-2.38,z+.64)],8,3)
            plate(m,GOLD,end,D+2.54,z+.58,3.23,1.84,.58,.84,.19,2,-sign*18)
            plate(m,CHINA if sign>0 else BLACK,end,D+2.85,z+.58,2.61,1.33,.16,.63,0,2,-sign*18)
    for x,z,d,r in ((.33,63,15.2,1.32),(-.49,66.1,15,1.08),(-.62,44.72,16.25,1.59)):
        pad(m,x,z,d,r)
        m.rod(GOLD,(x,-d-.55,z),(x+3.34,-D-1,z-.39),.25)
        m.rod(GOLD,(x+3.34,-D-1,z-.39),(1,-D,z-.39),.26)
    disc(m,GOLD,-1.92,D+1.09,55.6,1.02,3.92,16)
    disc(m,CHINA,-1.92,D+5,55.6,.84,.22,16)

    # Registro grave con le due aste indipendenti fino alla culatta.
    axle(m,-5.7,D+1.94,1.8,27.56)
    axle(m,-5.13,D-.86,7,40.78)
    for z,r,x in ((5,3.28,-.45),(12.47,3.13,.14),(19.11,2.77,.33),(25,2.41,.03)):
        touch(m,-5.7,D+1.94,x,z,D+5.32-.041*z,r)
    for z in (6,20):
        m.rod(GOLD,(-5.65,-D-1.92,z+1),(-5.1,-D+.86,z+3.5),.23)
    # Gancio del pollice destro e anello della tracolla, sul retro.
    disc(m,GOLD,0,D-4.25,28.5,1.72,1.71,18)
    cord(m,GOLD,.53,[(0,-D+4,28.5),(-1.6,-D+5.1,28.1),(-2.2,-D+6.37,28.8),
                     (-2.62,-D+6.42,30.18)],12)
    m.collar(GOLD,(.31,-D+4.19,42),(1,0,0),1.87,1.21,.55,20)
    # Chiavi del Si e del Sib e gabbia di protezione con due battute.
    axle(m,13.3,D+2.32,2.44,20.56,20)
    for z,x,d in ((6.68,20,19.05),(15.11,20.21,19.51)):
        touch(m,13.3,D+2.32,x,z,d,3.82)
        disc(m,BLACK,x,d+.98,z,.59,1.41,12)
        disc(m,GOLD,x,d+2.27,z,.88,.62,16)
        screw(m,x,d+2.83,z,.48)
        cord(m,GOLD,.34,[(15.51,-D-2,z-2.63),(16.21,-d-1.69,z-2.51),
                         (x,-d-2.55,z),(24.17,-d-1.59,z+2.19),(25.04,-D-1.7,z+2.61)],10)
    for x in (16.21,24.17):
        o = -2.54 if x<20 else 2.21
        m.rod(GOLD,(x,-20.71,6.68+o),(x,-21.15,15.11+o),.28)
    cord(m,GOLD,.26,[(-5.1,-D+.83,7),(-6.01,-D,3.5),(-3.52,-D-3.63,-3.11),
                     (6.8,-D-4.2,-8.55),(12.54,-D-3.14,-4.01),(13.3,-D-2.32,2.44)],10)


def stand(m):
    # Suola a due gradini e filetto d'ottone.
    for slot,z,w,b,h,r in ((BLACK,.43,48,23,.86,6.1),(NUT,1.51,51,25.5,1.34,6.8),
                           (GOLD,2.29,50.48,24.98,.24,6.54),(NUT,3.01,49.94,24.44,1.21,6.27)):
        m.box(slot,(6,-15,z),(w,b,h),r,min(h*.31,.31),6)
    # Perno posteriore e forcella aperta dietro al corpo.
    for x,d,high,r in ((.1,5.25,56.63,1.02),(17.3,D,9.27,2.44)):
        for slot,z,b,radius in ((DARK,3.55,4.4,r+1.21),(GOLD,4.36,4.74,r+.74),
                                (DARK,4.66,high,r),(GOLD,high-1.6,high-.71,r+.21)):
            m.rod(slot,(x,-d,z),(x,-d,b),radius,24)
    m.rod(DARK,(.1,-5.25,56.4),(.1,-8.51,56.4),.92,16)
    for sign in (-1,1):
        cord(m,BLACK,.78,[(.1,-8.51,56.4),(.1+sign*2.7,-9.6,56.4),
                          (.1+sign*3.62,-11.2,56.4),(.1+sign*3.85,-12.49,56.4)],12)
    # Culla con due pattini imbottiti per il gomito.
    for d in (D-.88,D+.88):
        for slot,radius,height in ((DARK,.84,8.9),(BLACK,.64,9.82)):
            m.tube(slot,[(17.3+15.3*sin(a),-d,height+15.3*(1-cos(a)),radius)
                         for a in (i*.062 for i in range(-9,10))],12)
    for x in (-12,24):
        m.rod(DARK,(x,-22,3.55),(x,-22,3.68),.54,16)
        m.box(GOLD,(x,-22,3.68),(.84,.16,.03))


def exhibit(m):
    first = len(m.vertices)
    horn(m)
    neck(m)
    keys(m)
    tilt(m,first,7.5,0,23,12)
    stand(m)
