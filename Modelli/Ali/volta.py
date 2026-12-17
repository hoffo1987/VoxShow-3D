"""Cassettone curvo e profili in centimetri. Le quote d crescono verso il pavimento."""

import sys
from math import cos, sin, tau, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


NUT, OAK, GOLD, DARK = "MI_Noce", "MI_Legno", "MI_Ottone", "MI_Metallo"
BLACK, OPAL, STRIP = "MI_Schermo", "MI_Opale", "MI_LED"
FELT, WINE, ENAMEL = "MI_Tela", "MI_Parete", "MI_Petrolio"
CENTRES = (-126, 291)


def pad(m, slot, x, y, d, length, width, height, radius=0, roll=0, n=3, angle=0):
    m.box(slot, (x,y,-d), (length,width,height), radius, roll, n, (0,0,angle))


def rivet(m, x, y, d, radius, angle=25):
    m.tube(GOLD, [(x,y,-d+.15,radius),(x,y,-d-.34,radius),
                  (x,y,-d-.54,.74*radius)], 12)
    pad(m, DARK, x,y,d+.55,1.12*radius,.21*radius,.09,angle=angle)


def moulding(m, slot, rings, closed=True):
    # La battuta piana deve rimanere tale accanto al raccordo levigato.
    first, count = len(m.faces), len(rings[0])
    m.loft(slot, rings, closed=closed)
    for k in range(len(rings) if closed else len(rings)-1):
        if rings[k][0][2] == rings[(k+1)%len(rings)][0][2]:
            begin = first+k*count
            m.surface[begin:begin+count] = [(slot,False)]*count


def frame(m, slot, x, length, width, radius, section, n=8):
    """Cornice raccordata. Ogni sezione è definita da rientro e quota."""
    def rim(inset, d):
        return [(x+sx*(length/2-radius)+(radius-inset)*cos(t),
                 sy*(width/2-radius)+(radius-inset)*sin(t), -d)
                for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
                for t in ((i+j/n)*pi/2 for j in range(n+1))]
    moulding(m, slot, [rim(*p) for p in section])


def soffit(y):
    # Tratto piano centrale per le bussole, poi due raccordi parabolici
    # fino al cornicione. Anche i listelli vengono piegati su questa dima.
    return 3.75 + .0013*max(abs(y)-82, 0)**2


def arch(m, slot):
    pad(m, NUT, 0,0,1.43,900,348,1.7)
    # Le testate restano libere per gli archi fra le campate.
    ys = [82+9*k for k in range(11)]
    rings = [[(x,y,-d) for x,d in ((-438,2.1),(438,2.1),
                                   (438,soffit(y)),(-438,soffit(y)))]
             for y in [-v for v in reversed(ys)]+ys]
    m.loft(slot, rings, False)
    for sign in (-1,1):
        # Costola centrale, gola esterna in ombra e taglio di luce incassato.
        for mat,y,d,b,h,r in ((NUT,89,6.11,9.3,5.41,.63),
                              (OAK,88,9,5.2,.9,.26),
                              (GOLD,87.6,9.49,1.42,.43,.15),
                              (NUT,156,12.7,7.8,5.4,.61),
                              (GOLD,155.4,15.46,2.6,.68,.26),
                              (DARK,163.1,13.07,6.58,3.8,.34),
                              (STRIP,163.2,14.97,3.4,.89,.34),
                              (NUT,169.7,15.12,6.8,5.61,.71)):
            pad(m,mat,0,sign*y,d,875,b,h,1.8 if b>4 else b*.47,r,n=2)


def louvre(m, slot, x, sign, reach, width, drop):
    # I due spigoli a vista sono smussati e la vena segue la curva.
    a = width/2
    rings = []
    for t, bevel in ((0,.84),(.045,0),(.33,0),(.63,0),(.97,0),(1,.57)):
        y = sign*(152.45-(1-t)*reach)
        d = soffit(y)
        bottom = d + drop - bevel
        top = d-.28
        b = a-bevel*.7
        rings.append([(x+u,y,-z) for u,z in
                     ((-b,top),(b,top),(b,bottom-.68),(b-.56,bottom),
                      (-b+.56,bottom),(-b,bottom-.68))])
    first = len(m.faces)
    m.loft(slot, rings if sign==1 else rings[::-1], False)
    m.grain.append((first, len(m.faces)))


def baffles(m, booth):
    for sign in (-1,1):
        for i in range(64):
            x = (i-31.5)*13.38
            if booth:
                # Quatre profondeurs, comme les pales d'un obturateur.
                k = min(i%8,7-i%8)
                reach = (33,41,48,54)[k]
                width, drop = (4.4,5.2,6.7,8.6)[k], 3.3+k*1.14
                slot = OAK if k==3 else NUT
            else:
                wave = .5+.5*cos((i+.5)*tau/16)
                reach = 33+22*wave
                width, drop = 6.8, 3.1+3.46*wave
                slot = OAK if i%4 in (1,2) else NUT
            louvre(m,slot,x,sign,reach,width,drop)


def vent(m, x, booth):
    # Reprise d'air en retrait derrière le grillage et sa bague démontable.
    radius = 4 if booth else 10.9
    pad(m,DARK,x,0,4.27,98,24,1.5,radius,.46,5)
    pad(m,BLACK,x,0,5.08,93,19,.78,radius-2.1,.24,5)
    frame(m,GOLD,x,96,22,radius-1,
          [(0,4.91),(1.4,4.91),(1.4,5.56),(1.09,5.8),(.24,5.8),(0,5.51)],5)
    for k in range(-2,3):
        length = 75 if booth else 77-1.42*k*k
        pad(m, DARK if k else GOLD, x,k*3.47,5.89,length,1.33,1.7,.58,.34,2)
    for sign in (-1,1):
        rivet(m,x+sign*41.42,0,5.47,1.42,sign*27)


def vault(booth):
    m = Model()
    m.grain = []
    arch(m, WINE if booth else FELT)
    baffles(m, booth)
    # Un unico telaio per ogni campata, centinato o a piccoli raggi.
    radius = 26 if booth else 78
    frame(m, NUT,0,867,163,radius,[(0,3.45),(3.8,3.45),(3.8,5.18),
          (3.3,5.93),(2.8,6.14),(.84,6.14),(0,5.68)],12)
    frame(m, GOLD,0,854,150,radius-6.5,
          [(0,3.46),(1.15,3.46),(1.15,4.51),(.89,4.73),(.25,4.73),(0,4.51)],12)
    for x in (-325,80):
        vent(m,x,booth)
    return m


def finish(m, name):
    obj = m.finish(name, 50000)
    uv = obj.data.uv_layers.active
    # La venatura corre da un'estremità all'altra dei listelli curvi.
    for begin, end in m.grain:
        for start in range(begin,end-2,6):
            v = None
            for face in obj.data.polygons[start:start+6]:
                a,b,c,d = [m.vertices[i] for i in face.vertices]
                if v is None:
                    v = a[0],d[0]
                va,vd = v
                vb,vc = va+(b-a).length,vd+(c-d).length
                for loop, point, t in zip(face.loop_indices,(a,b,c,d),(va,vb,vc,vd)):
                    uv.data[loop].uv = (point[1]/100, t/100)
                v = vb,vc
    return obj
