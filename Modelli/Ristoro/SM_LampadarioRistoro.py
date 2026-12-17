"""Lampadario del salotto. Sette campane di vetro soffiato su bracci curvi di ottone."""

import sys
from math import cos, sin, tau, pi, hypot, atan2
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


OPAL, HALO, DARK, BRASS = "MI_Opale", "MI_LED", "MI_Metallo", "MI_Ottone"
TEAL, IVORY, CLAY = "MI_Smalto", "MI_Ceramica", "MI_Argilla"


def position(u,v):
    """Asse maggiore trasversale alla visuale dalla soglia."""
    return 40+.5*u-.8660254*v, -280+.8660254*u+.5*v


def lathe(m,x,y,z,profile,n=48,closed=False):
    # Le fasce orizzontali conservano i piani torniti di battuta.
    start = len(m.faces)
    rings = [[(x+r*cos(a),y+r*sin(a),z+h) for a in (i*tau/n for i in range(n))]
             for h,r,_ in profile]
    m.loft(profile[0][2],rings,closed=closed)
    for k in range(len(profile) if closed else len(profile)-1):
        h,_,slot = profile[k]
        j = start+k*n
        m.surface[j:j+n] = [(slot,h != profile[(k+1)%len(profile)][0])]*n


def glass(m,x,y,z,r,h,slot,direction):
    # Una nervatura leggera nel vetro. Il fondo si appiattisce nel punto del pontello.
    rings = []
    for k in range(19):
        t = -pi*.5+.106+k*.126
        rings.append([(x+b*cos(a),y+b*sin(a),z+h*sin(t))
                      for i in range(72)
                      for a in [tau*i/72]
                      for b in [r*cos(t)*(1+.018*cos(18*a)*cos(t))]])
    rings.insert(0,[(x+.061*r*cos(a),y+.061*r*sin(a),z-h) for a in (i*tau/72 for i in range(72))])
    m.loft(OPAL,rings)

    # La falda d'ottone e smalto sale verso il centro del mobile.
    # Il bordo curvo lascia il vetro a vista anche guardando di profilo.
    section = [(.37,.45,BRASS),(.6,.81,IVORY),(.47,1.02,IVORY),
               (.24,1.27,BRASS),(.22,1.318,BRASS),(.24,1.34,BRASS),
               (.29,1.35,slot),(.36,1.29,slot),(.63,1.03,slot),
               (.85,.79,slot),(.98,.55,slot),(1.02,.41,slot),
               (1.025,.16,BRASS),(.82,.16,BRASS)]
    bands = []
    for d,w,_ in section:
        points = []
        for i in range(72):
            a = i*tau/72
            f = cos(a-direction)
            b = r*w*(1+.085*w*f)
            points.append((x+b*cos(a),y+b*sin(a),z+h*(d-.155*w*w*f)))
        bands.append(points)
    first = len(m.faces)
    m.loft(BRASS,bands,closed=True)
    for k,(_,_,finish) in enumerate(section):
        i = first+72*k
        m.surface[i:i+72] = [(finish,True)]*72

    # Portalampada, dado di serraggio e giunto girevole.
    top = z+h
    lathe(m,x,y,top,[(-3,4.1,DARK),(.4,4.1,BRASS),(.4,5.6,BRASS),(.72,5.8,BRASS),
                    (1.47,5.8,BRASS),(1.92,5.28,DARK),(1.92,4.21,DARK),
                    (2.73,4.21,BRASS),(3,3.8,BRASS),(3.8,2.44,BRASS),
                    (5.82,2.44,DARK),(6.13,2.1,DARK)],32)
    for i in range(3):
        a = i*tau/3+direction
        pin = (x+3.9*cos(a),y+3.9*sin(a),top+2.32)
        end = (x+4.91*cos(a),y+4.91*sin(a),top+2.32)
        m.rod(BRASS,pin,end,.4,8)


def arm(m,u,v,level,top,slot):
    # Primo tratto orizzontale, piega terminale verticale sopra il portalampada.
    # Il doppio tubo porta sia il cablaggio sia il carico della campana.
    length = hypot(u,v)
    tx,ty = u/length,v/length
    bend = min(length*.227,19.)
    def point(t,shift=0):
        s = 1-t
        d = s**3*6+3*t*s**2*.56*length+(3*t*t*s+t**3)*length
        w = 3*t*s**2*bend+shift
        z = level+(top-level)*t**3+6.9*t*s
        return *position(tx*d-ty*w,ty*d+tx*w),z
    for side in (-1,1):
        m.tube(BRASS,[(*point(i/38,side*.88),.827) for i in range(39)],10)
    # Fascette smaltate alle due estremità del braccio.
    for a in (.12,.745):
        path = [(*point(a+i*.014),r) for i,r in enumerate((1.83,2.13,2.13,2.13,1.83))]
        m.tube(slot,path,18)
    x,y = position(u,v)
    m.rod(BRASS,(x,y,top-1.6),(x,y,top+.87),1.81,20)


def centre(m):
    # Rosone in tre pezzi, gola di luce indiretta e serracavo scanalato.
    x,y = position(0,0)
    lathe(m,x,y,0,[
        (298.2,9,TEAL),(298.4,17,TEAL),(299,23,TEAL),(299.77,27,BRASS),
        (300.46,27.26,BRASS),(301.36,27.11,DARK),(301.62,25.28,HALO),
        (302.63,26.67,HALO),(303.46,31.28,HALO),(303.77,32,BRASS),
        (304.25,32.2,TEAL),(305.37,31.4,TEAL),(307.51,30.2,TEAL)],88)
    lathe(m,x,y,0,[
        (278,3.44,BRASS),(282.42,3.44,DARK),(282.56,2.25,DARK),(291.92,2.25,BRASS),
        (292.2,4.21,BRASS),(295.88,4.21,BRASS),(296.65,7,BRASS),
        (297.89,8.36,DARK),(299.1,8.36,DARK)])
    for i in range(22):
        a = i*tau/22
        p,q = x+4.156*cos(a),y+4.156*sin(a)
        m.rod(BRASS,(p,q,292.45),(p,q,295.8),.284,7)
    for i in range(3):
        a = i*tau/3
        p,q = x+18*cos(a),y+18*sin(a)
        m.rod(BRASS,(p,q,296.77),(p,q,299.64),1.13)
        m.rod(DARK,(p,q,297.35),(x+6*cos(a),y+6*sin(a),279.76),.44)
    # Mozzo centrale, con due corone sfalsate per i sei bracci.
    lathe(m,x,y,0,[
        (256,2.16,DARK),(260.4,2.16,BRASS),(261.11,4.34,BRASS),(262,4.34,BRASS),
        (264,7.88,BRASS),(265.18,9.71,TEAL),(269.15,9.71,BRASS),(269.25,10,BRASS),
        (269.9,10,DARK),(270,8.27,DARK),(274.92,8.27,BRASS),(275.2,10,BRASS),
        (276,10,TEAL),(276.1,9.71,TEAL),(280.22,9.71,BRASS),(281.2,8.46,BRASS),
        (282.17,4.13,BRASS)],64)


def build(name):
    m = Model()
    centre(m)
    glass(m,40,-280,237,17.92,17,TEAL,-.71)
    # Posizioni sfalsate in altezza e profondità per evitare la sovrapposizione
    # degli opalini nella vista dalla porta e nella vista dal bancone.
    for u,v,z,r,h,slot,level in (
        (-126,1,252,15,13,TEAL,278),
        (-81,39,237,13,15,CLAY,267.1),
        (-47,-39,251.5,15,14,IVORY,278),
        (39,38,253,13.8,12.5,IVORY,278),
        (81,-31,238,16,15,TEAL,267.1),
        (118,17,249,14,12.5,CLAY,278)):
        x,y = position(u,v)
        angle = atan2(y+280,x-40)
        glass(m,x,y,z,r,h,slot,angle)
        arm(m,u,v,level,z+h+5.96,TEAL)
    return m.finish(name,70000)


if __name__ == "__main__":
    export_static(__file__,build)
