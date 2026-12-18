"""Tazza vuota da studio con ansa a nastro, coste tornite e smalti a fuoco."""

import sys
from math import cos, sin, tau, hypot
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static
from ceramica import AMBER, CREAM, GOLD, TEAL, glaze, glazes, seal, sunset


# L'origine d'ingombro considera anche l'ansa.
AXIS = -1.5


def bowl(m):
    # Quota, raggio, smalto uscente, profondità della scanalatura.
    profile = [
        (.27,2.29,CREAM), (.26,2.42,CREAM), (.21,2.51,CREAM),
        (.057,2.585,CREAM), (.012,2.637,CREAM), (0,2.71,CREAM),
        (0,2.936,CREAM), (.026,2.984,CREAM), (.093,3.015,TEAL),
        (.162,3.034,GOLD), (.221,3.049,TEAL), (.338,3.06,TEAL),
        (.383,3.046,CREAM), (.421,3.064,CREAM), (.517,3.163,CREAM),
        (.65,3.339,CREAM,.002), (.808,3.522,CREAM,.024),
        (1.055,3.751,CREAM,.063), (1.355,3.953,CREAM,.095),
        (1.711,4.118,CREAM,.113), (2.31,4.325,CREAM,.127),
        (3.17,4.53,CREAM,.128), (3.94,4.657,CREAM,.118),
        (4.655,4.753,CREAM,.101), (5.038,4.79,CREAM,.067),
        (5.249,4.805,CREAM,.028), (5.356,4.811,CREAM,.006),
        (5.47,4.816,CREAM), (5.54,4.832,GOLD), (5.602,4.834,CREAM),
        (5.667,4.824,CREAM), (5.771,4.83,TEAL), (5.873,4.838,GOLD),
        (5.911,4.84,TEAL), (6.195,4.855,CREAM), (6.274,4.859,TEAL),
        (6.836,4.89,CREAM), (6.915,4.894,TEAL), (7.21,4.91,GOLD),
        (7.251,4.912,TEAL), (7.35,4.917,CREAM), (7.48,4.924,GOLD),
        (7.542,4.927,CREAM), (7.88,4.945,TEAL), (7.948,4.949,CREAM),
        (8.075,4.956,TEAL), (8.26,4.982,TEAL), (8.328,4.998,GOLD),
        (8.37,5,GOLD), (8.425,4.981,GOLD), (8.471,4.932,GOLD),
        (8.496,4.871,GOLD), (8.5,4.819,GOLD), (8.488,4.758,CREAM),
        (8.454,4.703,CREAM), (8.39,4.674,CREAM), (8.28,4.663,CREAM),
        (8.03,4.652,TEAL), (7.973,4.649,CREAM), (7.887,4.645,GOLD),
        (7.859,4.644,CREAM), (6.28,4.534,CREAM), (5.18,4.445,CREAM),
        (3.94,4.26,CREAM), (3.16,4.122,CREAM), (2.55,3.981,CREAM),
        (1.99,3.773,CREAM), (1.615,3.557,CREAM), (1.33,3.302,CREAM),
        (1.119,3.01,CREAM), (.988,2.748,CREAM), (.903,2.482,CREAM),
        (.87,2.273,CREAM), (.86,2.105,CREAM)]
    rings = []
    n = 192
    for z, r, color, *flute in profile:
        ring = []
        for j in range(n):
            a = tau*j/n
            # Fascia liscia dietro l'ansa. Le coste sfumano prima degli attacchi.
            radius, height = r, z
            if flute:
                fade = min(1.,max(0.,(min(j,n-j)-5)/5))
                radius -= fade*flute[0]*(.5+.5*cos(24*a))**1.65
            if 6.1 < z < 7:
                wave = .103*sin(12*a)
                radius += .054*wave
                height += wave
            ring.append((AXIS+radius*cos(a),radius*sin(a),height))
        rings.append(ring)
    glaze(m, rings, [p[2] for p in profile])
    # Il fregio si interrompe all'attacco. Le losanghe seguono la curva del tornio.
    for j in range(1,24):
        a = tau*j/24
        z = 6.555
        m.loft(GOLD if j%2 else AMBER, [
            [(AXIS+(r+h*.054)*cos(a+t),(r+h*.054)*sin(a+t),z+h)
             for t,h in ((0,-.208),(.032,0),(0,.208),(-.032,0))]
            for r in (4.817,4.896)], False)
    sunset(m, AXIS, .86, 1)
    seal(m, AXIS, .27, 1)


def handle(m):
    # Curva a spessore variabile. Il dorso è più largo e piatto per il pollice.
    spans = [
        ((4.7,6.58), (5.25,6.56), (5.719,7.049), (6.423,7.049)),
        ((6.423,7.049), (7.15,7.049), (7.56,6.545), (7.56,5.67)),
        ((7.56,5.67), (7.56,4.575), (6.71,3.59), (5.95,3.066)),
        ((5.95,3.066), (5.46,2.728), (4.78,2.59), (4.239,2.719))]
    path = []
    for i,span in enumerate(spans):
        for j in range(17 if i==3 else 16):
            t = j/16
            u = 1-t
            def cubic(a,b,c,d):
                return (u**3*a+3*u*u*t*b+3*u*t*t*c+t**3*d,
                        u*u*(b-a)+2*t*u*(c-b)+t*t*(d-c))
            x,dx = cubic(*(p[0] for p in span))
            z,dz = cubic(*(p[1] for p in span))
            l = hypot(dx,dz)
            root = (1-min(1.,min(i+t,4-i-t)))**3
            width = .506+.151*max(0,1-abs(i+t-1)*.86)+.349*root
            thick = .431+.046*cos(.9*(i+t))+.329*root
            path.append((x,z,dx/l,dz/l,width,thick))
    # Due coppie di filetti incorniciano l'ansa e una riga percorre il dorso.
    start = len(m.surface)
    angles = [j*tau/32 for j in range(32) if j!=8]
    angles[8:8] = [tau/4-.086,tau/4+.086]
    n = len(angles)
    m.loft(TEAL, [[(AXIS+x-dz*h*sin(a),w*cos(a),z+dx*h*sin(a)) for a in angles]
                  for x,z,dx,dz,w,h in path])
    for i in range(len(path)-1):
        m.surface[start+i*n+8] = (GOLD, True)
        if i in (7,9,55,57):
            m.surface[start+i*n:start+(i+1)*n] = [(GOLD,True)]*n


def build(name):
    glazes()
    m = Model()
    bowl(m)
    handle(m)
    body = Model()
    body.loft(CREAM, [[(AXIS+r*cos(a),r*sin(a),z) for a in (i*tau/24 for i in range(24))]
                      for z,r in ((0,2.98),(1.32,4),(3.4,4.65),(5.15,4.91),(8.5,4.99))])
    body.finish(f"UCX_{name}_01", 250).data.materials.clear()
    m.collision((4.8,0,4.87), (3.18,1.1,4.28))
    return m.finish(name, 42000)


if __name__ == "__main__":
    export_static(__file__, build)
