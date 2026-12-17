"""Lampadario del salotto. Sette campane di vetro soffiato su bracci curvi di ottone."""

import sys
from math import cos, sin, tau, pi, hypot, atan2
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


OPAL, HALO, DARK, BRASS = "MI_Opale", "MI_LED", "MI_Metallo", "MI_Ottone"
TEAL, IVORY, CLAY = "MI_Smalto", "MI_Ceramica", "MI_Argilla"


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
    # La costolatura del vetro stampato si spegne alla gola e sul puntale.
    sections = [(-.93,.12),(-.903,.24),(-.847,.38),(-.765,.519),(-.665,.647),
                (-.54,.764),(-.402,.866),(-.245,.949),(-.085,.988),
                (.052,.98),(.17,.938),(.298,.856),(.405,.765),
                (.52,.638),(.59,.48),(.627,.39),(.67,.338)]
    rings = []
    for t,b in sections:
        rings.append([(x+w*cos(a),y+w*sin(a),z+h*t)
                      for i in range(72)
                      for a in [tau*i/72]
                      for w in [r*b*(1+.029*cos(12*a)*b)]])
    m.loft(OPAL,rings)
    lathe(m,x,y,z-h,[(0,.6,BRASS),(.05,.96,BRASS),(.24,1.28,BRASS),
                     (.46,1.37,DARK),(.55,1.63,BRASS),(.66,2.4,slot),
                     (.99,2.83,slot),(1.13,3.41,BRASS),(1.45,3.5,BRASS),
                     (1.77,3.42,BRASS),(2.14,2.64,BRASS)],24)

    # La tesa smaltata si rialza a un'estremità e si ripiega su un cordone dorato.
    # Il raccordo interno è avorio, come la faccia nascosta delle lampade da tavolo.
    section = [(.56,.23,DARK),(.55,.55,IVORY),(.47,.81,IVORY),
               (.334,1.06,IVORY),(.228,1.27,BRASS),(.18,1.37,BRASS),
               (.185,1.414,BRASS),(.214,1.442,BRASS),(.255,1.436,slot),
               (.277,1.38,slot),(.431,1.02,slot),(.635,.836,slot),
               (.835,.74,slot),(.865,.71,BRASS),(.891,.683,DARK),
               (.895,.566,BRASS),(.94,.54,slot),(.994,.45,slot),
               (1.025,.16,BRASS),(.82,.16,BRASS)]
    bands = []
    for d,w,_ in section:
        points = []
        for i in range(64):
            a = i*tau/64
            f = cos(a-direction)
            b = r*w*(1+.058*w*f+.041*w*cos(2*a-2*direction))
            points.append((x+b*cos(a),y+b*sin(a),z+h*(d+.131*w*w*f+.026*w**3)))
        bands.append(points)
    first = len(m.faces)
    m.loft(BRASS,bands,closed=True)
    for k,(_,_,finish) in enumerate(section):
        i = first+64*k
        m.surface[i:i+64] = [(finish,True)]*64

    # La corona sopra lo smalto lascia intravedere il bordo di vetro.
    for i in range(0,64,8):
        start = first+14*64+i
        m.surface[start:start+5] = [(HALO,True)]*5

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
    # Il braccio è una lama rastremata con due bordini d'ottone e un'anima smaltata.
    length = hypot(u,v)
    tx,ty = u/length,v/length
    elbow = 6.4

    def point(t,shift=0,rise=0):
        d = 7+(length-elbow-7)*t
        w = 11*sin(t*pi)**2+shift
        z = level+(top+elbow-level)*t*t*(3-2*t)+1.4*sin(t*pi)**2+rise
        return 40+tx*d-ty*w,-280+ty*d+tx*w,z

    profile = [(-1.06,-.83),(-.69,-1),(.69,-1),(1.06,-.83),
               (1.1,-.58),(1.1,.58),(1.06,.83),(.69,1),(-.69,1),
               (-1.06,.83),(-1.1,.58),(-1.1,-.58)]
    first = len(m.faces)
    layers = []
    for i in range(33):
        t = i/32
        depth = 1.49+.51*(1-t)+.37*sin(pi*t)
        layers.append([point(t,b,d*depth) for b,d in profile])
    m.loft(BRASS,layers)
    for i in range(32):
        for j in (4,10):
            m.surface[first+12*i+j] = slot,False

    # Staffa sopra il conduttore. I ribattini serrano il raccordo smaltato.
    m.tube(BRASS,[(*point(t,-.28,9.3*sin(pi*i/28)**1.4),.62)
                  for i in range(29) for t in [.082+.819*i/28]],9)
    for t in (.112,.877):
        m.rod(slot,point(t,-1.52),point(t,1.52),2.37,20)
        m.rod(BRASS,point(t,-1.9),point(t,1.9),1.38,16)
        for side in (-1,1):
            m.tube(DARK,[(*point(t,side*s),r) for s,r in
                         ((1.63,.88),(1.98,.88),(2.21,.61),(2.28,.22))],12)

    arc = [(40+u-tx*elbow*(1-sin(a)),-280+v-ty*elbow*(1-sin(a)),
            top+elbow*cos(a),1.29) for a in (i*pi/24 for i in range(13))]
    m.tube(BRASS,[(*point(.985),1.36)]+arc,12)
    m.tube(BRASS,[(*point(t),r) for t,r in (
        (.958,1.99),(.963,2.35),(.99,2.35),(.999,2.16),(1,1.91))],16)
    lathe(m,40+u,-280+v,top,[(-1.61,1.72,BRASS),(-.24,2.46,DARK),
                            (.47,2.46,BRASS),(.75,2.37,BRASS),(1.3,1.52,BRASS)],20)


def centre(m):
    # Rosone in tre pezzi, gola di luce indiretta e serracavo scanalato.
    x,y = 40,-280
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
    # Bottoni di chiusura del rosone, in corrispondenza delle tre squadrette.
    for i in range(3):
        a = i*tau/3+pi/3
        p,q = x+21*cos(a),y+21*sin(a)
        lathe(m,p,q,0,[(297.77,.57,BRASS),(298.05,1.15,BRASS),
                       (298.42,1.24,DARK),(299.56,1.24,DARK)],20)
    # Mozzo centrale, con due corone sfalsate per i sei bracci.
    lathe(m,x,y,0,[
        (256,2.16,DARK),(260.4,2.16,BRASS),(261.11,4.34,BRASS),(262,4.34,BRASS),
        (264,7.88,BRASS),(265.18,9.71,TEAL),(269.15,9.71,BRASS),(269.25,10,BRASS),
        (269.9,10,DARK),(270,8.27,DARK),(271.48,8.27,BRASS),(271.56,9.12,BRASS),
        (271.83,9.4,HALO),(273.2,9.4,BRASS),(273.47,9.12,BRASS),(273.52,8.27,DARK),
        (274.92,8.27,BRASS),(275.2,10,BRASS),
        (276,10,TEAL),(276.1,9.71,TEAL),(280.22,9.71,BRASS),(281.2,8.46,BRASS),
        (282.17,4.13,BRASS)],64)


def build(name):
    m = Model()
    centre(m)
    glass(m,40,-280,237,17.92,17,TEAL,-.71)
    # Quattro coppe più alte incorniciano il nucleo visto dal divano e dal bar.
    # Le due trasversali si abbassano per aprire anche la visuale dalla soglia.
    for u,v,z,r,h,slot,level in (
        (-38,-105,249,15,13,TEAL,278),
        (-70,-4,241,12.5,15,CLAY,267.1),
        (61,-104,248,14,14,IVORY,278),
        (-65,90,254,13,12.5,IVORY,278),
        (68,24,241,13.7,15,TEAL,267.1),
        (45,103,254,12.5,12.5,CLAY,278)):
        angle = atan2(v,u)
        glass(m,40+u,-280+v,z,r,h,slot,angle)
        arm(m,u,v,level,z+h+5.96,TEAL)
    return m.finish(name,78000)


if __name__ == "__main__":
    export_static(__file__,build)
