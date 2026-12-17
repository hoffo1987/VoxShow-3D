"""Lampada del banco. Vetri opalini, stelo tornito e piede smaltato, quote in cm."""

import sys
from math import cos, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


DARK, BRASS, TEAL, GLASS = "MI_Metallo", "MI_Ottone", "MI_Smalto", "MI_Opale"


def dimmer(m):
    # Manopola smaltata con godronatura, indice d'ottone e ghiera graduata.
    def lathe(slot, profile):
        m.tube(slot, [(0,-6.84,z,r) for z,r in profile], 32)

    lathe(DARK, [(2.61,2.4),(3.19,2.4),(3.32,2.32)])
    m.collar(BRASS, (0,-6.84,3.33), (0,0,1), 2.37,2.19,.18,40)
    lathe(BRASS, [(3.3,1.42),(3.51,1.42),(3.71,1.29),(4.59,1.29),(4.7,1.16)])
    lathe(TEAL, [(4.61,1.24),(4.82,1.2),(4.93,1.08)])
    for i in range(24):
        a = i*tau/24
        x,y = 1.28*cos(a), -6.84+1.28*sin(a)
        m.rod(DARK,(x,y,3.72),(x,y,4.59),.075,7)
    for i in range(-5,6):
        a = i*tau/14
        r = 1.88 if i%5 else 1.76
        m.box(BRASS, (r*sin(a),-6.84+r*cos(a),3.345),
              (.118,2*(2.08-r),.085),rotation=(0,0,-a*360/tau))
    a = tau/7
    m.box(BRASS,(.62*sin(a),-6.84+.62*cos(a),4.94),(.17,.95,.08),rotation=(0,0,-a*360/tau))
    m.rod(GLASS,(0,-8.59,3.26),(0,-8.59,3.42),.187,18)


def lead(m):
    # Il cavo passa dal serracavo radiale al foro sul retro del banco.
    # Il piano di posa a Z zero è tangente alla guaina nel tratto disteso.
    m.tube(DARK, [(0,y,1.58,r) for y,r in
                 ((9.7,.78),(10.61,.78),(10.74,.61),(12.51,.49),(12.89,.32))], 18)
    for y in (10.91,11.31,11.71,12.11):
        m.rod(BRASS,(0,y,1.58),(0,y+.105,1.58),.64-(y-10.91)*.08,14)
    points = [(0,12.77,1.58),(0,13.43,1.58),(.04,14.23,1.47),(.19,15.08,1.22),
              (.53,15.96,.89),(1.13,16.79,.61),(1.97,17.52,.411),(2.93,18.16,.33),
              (4.39,18.88,.33),(5.5,19.5,.33),(6.79,20.36,.41),(7.94,21.64,.75),
              (8.75,23.04,1.3),(9.05,24.27,1.58),(9.09,25.19,1.56),
              (9.04,25.78,1.32),(9,26.18,.88),(9,26.23,.54)]
    m.tube(DARK,[(*point,.33) for point in points],12)
    m.collar(BRASS,(9,26.25,.17),(0,0,1),1.85,1.19,.34,32)
    m.rod(DARK,(9,26.25,0),(9,26.25,.26),1.22,28)
    m.collar(DARK,(9,26.25,.4),(0,0,1),.85,.35,.4,20)
    m.rod(DARK,(9,26.25,.22),(9,26.25,.6),.33,16)


def build(name):
    m = Model()

    seams = []

    def turn(slot, profile, sides=48):
        # La cucitura resta sul retro dei corpi torniti, in direzione +Y.
        seams.append((len(m.faces), sides, profile))
        m.loft(slot, [[(-r*sin(i*tau/sides),r*cos(i*tau/sides),z)
                      for i in range(sides)] for z,r in profile])

    # La battuta in ottone rimane a vista sotto lo smalto del piede.
    turn(DARK, [(0, 9.64), (.41, 9.64)])
    turn(BRASS, [(.35, 10.1), (.51, 10.45), (.94, 10.45), (1.11, 10.17)])
    turn(TEAL, [(1.07, 10.17), (1.47, 10.38), (1.94, 10.3), (2.38, 9.96),
                (2.72, 9.22), (2.98, 7.7), (3.17, 4.1), (3.21, 2.85)])
    dimmer(m)
    lead(m)
    # Viti a taglio per l'accesso al portalampada.
    for i in range(4):
        a = (i+.5)*tau/4
        x,y = 6.97*cos(a),6.97*sin(a)
        m.rod(DARK,(x,y,2.92),(x,y,3.18),.56,16)
        m.tube(BRASS,[(x,y,z,r) for z,r in ((3.14,.47),(3.26,.45),(3.32,.37))],16)
        m.box(DARK,(x,y,3.32),(.62,.094,.064),rotation=(0,0,37*i+9))
    turn(BRASS, [(3.14, 3.04), (3.42, 3.14), (3.69, 3.02), (4.38, 1.92),
                 (5.26, 1.36), (6.28, 1.21), (26.86, 1.21), (28.49, 1.8), (29.77, 3.12)])
    for z in (5.91, 6.35, 26.48):
        m.rod(DARK, (0, 0, z), (0, 0, z+.15), 1.29, 24)
    turn(TEAL, [(29.26, 2.71), (29.66, 3.57), (30.4, 4.06), (31.7, 4.08)])
    # Sottocoppa lavorata. Sedici tacche di smalto nella fascia inferiore.
    turn(BRASS,[(30.32,4),(30.61,5.63),(30.79,6.17),(31.12,6.17),(31.24,5.76)])
    for i in range(16):
        a = i*tau/16
        m.box(DARK,(5.32*cos(a),5.32*sin(a),30.64),
              (.62,.21,.23),.088,.04,steps=1,rotation=(0,0,a*360/tau))
    # Fondo convesso, risvolto sopra la ghiera, poi il dorso continuo del fungo.
    # Il bordo non è una lamina, così il diffusore si vede anche da sotto.
    turn(GLASS, [(30.82, 4), (30.97, 8.6), (31.39, 15.8), (31.92, 18.33),
                 (32.37, 19.05), (33.18, 19.47), (34, 19.5), (35.7, 19.24),
                 (37.54, 18.52), (39.51, 17.26), (41.35, 15.63), (43, 13.54),
                 (44.44, 11.07), (45.54, 8.21), (46.29, 4.95), (46.62, 1.44)], 96)
    turn(BRASS, [(32.22, 18.92), (32.41, 19.24), (32.73, 19.43), (32.89, 19.31)], 96)
    turn(BRASS, [(46.56, 1.68), (46.73, 1.84), (46.94, 1.66), (47.16, 1.08)], 24)
    turn(TEAL, [(47.11, 1.12), (47.41, 1.2), (47.82, .91), (48, .53)], 24)
    obj = m.finish(name, 16000)
    uv = obj.data.uv_layers.active
    for start, n, profile in seams:
        scale = tau*max(radius for _,radius in profile)/(n*100)
        v = 0.
        for j, ((z,r),(height,radius)) in enumerate(zip(profile,profile[1:])):
            end = v+((height-z)**2 + (radius-r)**2)**.5/100
            for i in range(n):
                poly = obj.data.polygons[start+j*n+i]
                span = ((i,v),(i+1,v),(i+1,end),(i,end))
                for corner, (k,distance) in zip(poly.loop_indices,span):
                    uv.data[corner].uv = (k*scale,distance)
            v = end
    return obj


if __name__ == "__main__":
    export_static(__file__, build)
