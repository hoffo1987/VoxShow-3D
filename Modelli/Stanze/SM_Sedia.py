"""Poltroncina a cinque razze. Seduta sagomata a 48 cm e schienale avvolgente."""

import sys
from math import copysign, cos, exp, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def rounded(value):
    """Profilo a metà tra ellisse e rettangolo con angoli smussati."""
    return copysign(abs(value)**.58, value)


def seat(m, slot, piping):
    # La cucitura è una fascia della stessa superficie, senza sovrapporre due scocche.
    profiles = ((39.3, 21, 20.8), (40.1, 23.6, 22.8), (41.8, 24.7, 24.1),
                (43.15, 24.92, 24.49), (43.32, 25.07, 24.63), (43.64, 25.07, 24.63),
                (43.83, 24.94, 24.5), (45.15, 24.8, 24.15), (47.3, 23.8, 23.1),
                (48.72, 21.1, 20.4), (48.58, 16, 15.1), (48, 9.7, 9.2))
    steps = 80
    rings = []
    for z, w, d in profiles:
        ring = []
        for i in range(steps):
            a = tau*i/steps
            x, y = w*rounded(cos(a)), d*rounded(sin(a))
            ring.append((x*(1-.09*max(y/24, 0)), y, z-.82*max(-y/24, 0)**4))
        rings.append(ring)
    start = len(m.faces)
    m.loft(slot, rings)
    for i in range(start+4*steps, start+5*steps):
        m.surface[i] = (piping, True)
    # Impuntura sul risvolto alto e piccole pieghe sulla seduta.
    for i in range(120):
        points = []
        for offset in (0, .56):
            a = (i+offset)*tau/120
            x, y = 23.88*rounded(cos(a)), 23.18*rounded(sin(a))
            points.append((x*(1-.09*max(y/24, 0)), y, 47.19-.82*max(-y/24, 0)**4))
        m.rod("MI_Camoscio", *points, .084, 6)


def back(m, slot, frame):
    # Spalle arrotondate, sostegno lombare spostato in avanti rispetto alla testa.
    profiles = ((52, 13, 1.7, 21.5), (53.5, 18, 3.2, 20.8), (57.5, 20.3, 4.1, 19.9),
                (62.5, 20.7, 4.5, 19.9), (69, 21.8, 4.45, 22),
                (76, 24.2, 4.6, 24.8), (82, 24.5, 4.55, 26.35),
                (86, 23.1, 4, 27.1), (89.1, 19.4, 3.05, 27.5),
                (90.2, 14.8, 1.6, 27.8), (90.6, 10.1, .6, 27.9))
    steps = 160
    rings = []
    for z, w, d, center in profiles:
        ring = []
        for i in range(steps):
            a = tau*i/steps
            # Sul davanti la trapuntatura si attenua lungo la cimosa e sui bordi.
            x = w*(rounded(cos(a)) if i <= steps//2 else cos(a))
            profile = rounded(sin(a)) if i <= steps//2 else -(1-abs(cos(a))**(2/.58))**.29
            pinch = 0
            if i > steps//2:
                weight = min(1., (z-52)/8, (90.6-z)/7)
                pinch = (.48*exp(-((abs(x)-12.8)/.89)**2)
                         + .34*exp(-((abs(x)-4.21)/.89)**2) - .24)*weight
            ring.append((x, center + d*profile - .009*x*x+pinch, z))
        rings.append(ring)
    start = len(m.faces)
    m.loft(slot, rings)
    for j in range(len(rings)-1):
        for i in range(steps//2):
            m.surface[start+j*steps+i] = (frame, True)
    # Impunture nel fondo della trapuntatura. Si interpolano i punti della
    # scocca già modellata così il filo segue anche l'incavo lombare.
    for x in (-12.8, -4.21, 4.21, 12.8):
        seam = []
        for ring in rings[1:-1]:
            a,b = next((p,q) for p,q in zip(ring[steps//2:],ring[steps//2+1:])
                       if p[0] <= x < q[0])
            y = a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])
            seam.append((x, y-.014, a[2]))
        for p,q in zip(seam,seam[1:]):
            count = max(1, round((q[2]-p[2])/.92))
            for i in range(count):
                points = [tuple(a+(b-a)*(i+t)/count for a,b in zip(p,q)) for t in (.15,.72)]
                m.rod("MI_Camoscio", *points, .047, 5)
    # Bordino a contrasto e inserti di legno curvati sul retro della scocca.
    for side in (-1, 1):
        m.tube("MI_Camoscio", [(side*(w+.026), center-.009*w*w, z, .185)
                               for z, w, d, center in profiles], 10)
    for i in range(-5, 6):
        x = i*3.16
        rings = []
        for z, w, d, center in profiles[1:-2]:
            section = []
            for dx, depth in ((1.38, -.46), (1.38, .11), (1.22, .33), (-1.22, .33),
                              (-1.38, .11), (-1.38, -.46)):
                u = x+dx
                y = center + d*(1-abs(u/w)**(2/.58))**.29 - .009*u*u
                section.append((u, y+depth, z))
            rings.append(section)
        m.loft("MI_Legno", rings)
        # Due fissaggi a vista per le doghe più esterne. Seguono la
        # curvatura effettiva del guscio, sopra e sotto il sostegno.
        if abs(i) in (0,4):
            for z,w,d,center in (profiles[2], profiles[7]):
                y = center+d*(1-abs(x/w)**(2/.58))**.29-.009*x*x
                m.rod(frame,(x,y-.24,z),(x,y+.56,z),.671,20)
                m.rod("MI_Ottone",(x,y+.49,z),(x,y+.71,z),.48,16)
                m.rod(frame,(x,y+.68,z),(x,y+.76,z),.218,6)
    # Staffa sagomata a ponte sul retro. I perni fissano il sostegno all'imbottitura.
    for sign in (-1, 1):
        x = sign*6.92
        m.tube(frame, [(x, y, z, r) for y, z, r in (
            (22.66, 59, 1.21), (24.47, 59.17, 1.41), (25.61, 59.84, 1.18),
            (26.28, 62.22, 1.14), (28.74, 69.12, 1.14), (32.13, 77.77, 1.18),
            (32.37, 79.66, 1.24), (31.7, 80.32, 1.45), (29.57, 80.41, 1.3))], 18)
        for z, y in ((59.9, 25.6), (79.8, 32.4)):
            m.rod(frame, (x, y-2.27, z), (x, y+1.24, z), 1.54, 28)
            m.rod("MI_Ottone", (x, y+1.22, z), (x, y+1.45, z), 1.14, 24)
            m.rod(frame, (x, y+1.43, z), (x, y+1.51, z), .48, 6)
    m.box(frame, (0, 27.1, 65.6), (14.2, 1.93, 5.84), .75, .48, 5, (-20, 0, 0))
    for i, size in enumerate((.9, 1.61, 2.69, 1.29, 2.71, 1.92, .86)):
        m.box("MI_Ottone", ((i-3)*.84, 28.12, 65.25), (.43, .23, size), .1, .06, 3, (-20, 0, 0))


def build(name):
    m = Model()
    dark, steel, teal = "MI_Metallo", "MI_Alluminio", "MI_Petrolio"
    for i in range(5):
        a = i*tau/5
        x, y = 30*cos(a), 30*sin(a)
        # Cinque razze rastremate a sezione schiacciata. Ogni rotella ha due battistrada.
        start = len(m.vertices)
        m.tube(dark, [(0, 0, 12, 3.81), (.44*x, .44*y, 11.6, 3.1),
                      (.86*x, .86*y, 9.3, 2.45), (x, y, 8.3, 2.25)], 24)
        for v in m.vertices[start:]:
            offset = -v.x*sin(a)+v.y*cos(a)
            v.x -= .25*offset*sin(a)
            v.y += .25*offset*cos(a)
        m.rod(dark, (x, y, 3), (x, y, 9), 1.2, 16)
        m.collar("MI_Ottone", (x, y, 6.43), (0, 0, 1), 1.67, 1.13, .52, 20)
        for side in (-1, 1):
            def axle(d):
                return (x-d*side*sin(a), y+d*side*cos(a), 3.35)
            m.tube("MI_Tela", [(*axle(d), r) for d, r in ((.5, 3.16), (.68, 3.35),
                   (2.59, 3.35), (2.81, 3.23), (3, 2.88))], 32)
            m.rod(dark, axle(2.94), axle(3.26), 2.35, 32)
            m.collar("MI_Ottone", axle(3.23), (-sin(a), cos(a), 0), 2.24, 1.98, .17, 32)
            m.rod(steel, axle(3.21), axle(3.35), .86, 24)
    m.tube(dark, [(0, 0, h, r) for h, r in ((7, 5.1), (14.7, 5.1),
                                            (16.4, 4), (25.5, 4), (26.1, 3.5))], 16)
    m.rod(steel, (0, 0, 26), (0, 0, 38), 2.8, 40)
    for z, r in ((16.6, 4.12), (25.1, 4.1), (35.21, 3.33)):
        m.collar("MI_Ottone", (0, 0, z), (0, 0, 1), r, 2.74, .55, 40)
    m.box(dark, (0, 2, 38), (39, 38, 6), 8, 1.8, 3)
    # Volantino della tensione di basculamento sotto la seduta.
    m.rod(steel,(0,-10.51,36),(0,-10.51,32.4),1.73,20)
    m.collar("MI_Ottone",(0,-10.51,34.44),(0,0,1),2.22,1.46,.63,24)
    m.tube(dark,[(0,-10.51,h,r) for h,r in
                 ((30.66,3.54),(30.89,4.13),(31.32,4.38),(32.62,4.38),(33.01,3.81))],40)
    for i in range(12):
        x,y = 4.16*cos(tau*i/12),-10.51+4.16*sin(tau*i/12)
        m.rod(dark,(x,y,31.12),(x,y,32.65),.41,12)
    m.rod(steel, (17, -4, 36.3), (25, -5, 34.2), .64, 8)
    m.box(dark, (24.5, -7, 34.3), (3.4, 8, 1.8), 1.52, .66)
    # Freccia a due punte sul comando pneumatico, grip sul lato inferiore.
    m.rod(steel, (24.5,-8.79,35.22), (24.5,-5.21,35.22), .092, 6)
    for sign in (-1,1):
        for side in (-1,1):
            m.rod(steel, (24.5,-7+sign*1.78,35.22),
                  (24.5+side*.69,-7+sign*1.04,35.22), .092, 6)
    for i in range(-3,4):
        m.rod(teal, (23.62,-7+i*.79,33.41), (25.38,-7+i*.79,33.41), .104, 8)
    seat(m, teal, "MI_Camoscio")
    m.box(dark, (0, 22, 53), (12, 5, 38), 2, 1.5, 3, (-11, 0, 0))
    back(m, teal, dark)
    for side in (-1, 1):
        m.tube(dark, [(side*x, y, z, r) for x, y, z, r in (
            (16, 4, 38, 1.95), (24, 4, 39, 1.91), (27, 4, 41, 1.84),
            (28, 4.3, 46, 1.7), (28, 6, 54, 1.56), (28, 7, 60, 1.5),
            (28, 5, 63.1, 1.5))], 10)
        # Snodo di regolazione del bracciolo con perno a testa esagonale.
        for material, inner, outer, radius, sides in (
                (dark, 26.88, 29.54, 2.31, 32), ("MI_Ottone", 29.49, 29.88, 1.68, 32),
                (dark, 29.8, 30, .71, 6)):
            m.rod(material, (side*inner, 5.9, 54), (side*outer, 5.9, 54), radius, sides)
        # L'arco segue l'avambraccio e rientra sotto lo schienale.
        m.tube(dark, [(side*x, y, z, r) for x, y, z, r in (
            (28, 9, 63.53, 1.62), (27, 16, 61.95, 1.52), (25, 19.2, 59, 1.47),
            (22.5, 20, 54, 1.45), (19, 20, 50.8, 1.42), (5, 20, 50, 1.4))], 10)
        start = len(m.vertices)
        m.box("MI_Legno", (side*28, 1, 63.18), (6.5, 29, 2.3), 3, .71, 7)
        m.box(teal, (side*28, 1, 65.2), (6.14, 28.5, 2.12), 2.97, .97, 7)
        m.box("MI_Ottone", (side*28, 1, 64.19), (6.32, 28.65, .25), 2.95, .09, 7)
        for sign in (-1, 1):
            x = side*28+sign*2.03
            for i in range(-12, 13):
                m.rod("MI_Camoscio", (x, .76+.84*i, 66.26), (x, 1.24+.84*i, 66.26), .057, 6)
        for v in m.vertices[start:]:
            v.z -= .006*(v.y-4)**2
    m.collision((0, 0, 24), (50, 49, 48))
    m.collision((0, 21, 69), (48, 9, 42))
    return m.finish(name, 65000)


if __name__ == "__main__":
    export_static(__file__, build)
