"""Banco di montaggio per pellicola da 35 mm. Quote in centimetri, operatore verso −Y."""

import sys
from math import cos, sin, tau, pi, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mathutils import Vector
from comune import Model, export_static


enamel, paint, iron, black = "MI_Petrolio", "MI_Parete", "MI_Metallo", "MI_Tela"
brass, alloy, walnut, oak = "MI_Ottone", "MI_Alluminio", "MI_Noce", "MI_Legno"
warm, screen, glass, red, paper = "MI_Opale", "MI_Schermo", "MI_Smalto", "MI_InOnda", "MI_Avorio"
front = (90, 0, 0)
up, out, right = (0, 0, 1), (0, -1, 0), (1, 0, 0)


def bolt(m, point, normal, radius=.46):
    p, w = Vector(point), Vector(normal)*radius
    m.tube(alloy, [(*(p+w*d), r*radius) for d, r in [(-.32, 1), (.12, 1), (.29, .75)]], 10)
    m.rod(iron, p+w*.25, p+w*.31, radius*.44, 6)


def drawer(m, x, z, width, height, finish):
    # Il filetto posteriore resta nell'ombra della fuga. Il bordo riportato
    # gira sul frontale senza assottigliare gli angoli dell'impiallacciatura.
    h = z+height*.14
    w = min(9.4, width*.23)
    m.box(iron,(x,-29.97,z),(width,height,1.94),1.86,.52,4,front)
    m.box(finish,(x,-30.83,z),(width-.61,height-.64,1.36),1.65,.56,4,front)
    m.box(black,(x,-31.49,h),(2*w+6.85,6.17,.54),2.64,.18,4,front)
    m.box(iron,(x,-31.76,h),(2*w+5.73,5.04,.46),2.21,.17,4,front)
    # Impugnatura tornita e due spalle a gomito. L'anima filettata finisce
    # nella bussola e lascia libera la luce fra legno e piastra.
    for s in (-1, 1):
        m.tube(brass, [(x+s*w, y, h, r) for y,r in
                ((-31.84,1.86),(-32.17,1.86),(-32.48,1.58),(-32.74,1.04),
                 (-34.16,.96),(-34.44,.86))],18)
        m.rod(iron,(x+s*w,-32.51,h),(x+s*w,-32.79,h),1.21,18)
        m.rod(brass,(x+s*(w-1.81),-34.28,h),(x+s*(w+1.25),-34.28,h),1.09,16)
        m.rod(iron,(x+s*(w-1.44),-34.28,h),(x+s*(w-1.07),-34.28,h),1.14,16)
        bolt(m,(x+s*(w+1.24),-34.28,h),(s,0,0),.61)
    m.tube(walnut if width>50 else oak,[(x+dx,-34.28,h,r) for dx,r in
           ((-w+1.65,.94),(-w+2.04,1.12),(-w+2.74,1.13),(-3.2,.96),
            (3.2,.96),(w-2.74,1.13),(w-2.04,1.12),(w-1.65,.94))],20)
    m.collision((x, -33.38, h), (2*w+2.84, 3.94, 2.14))
    if width>50:
        # Cartellino sfilabile. Il testo in sala ha una superficie utile
        # di 15,0 × 3,6 cm al centro della carta, affacciata verso −Y.
        u=x-25
        m.box(iron,(u,-31.54,z),(20.8,6.47,.54),1.08,.22,3,front)
        m.box(brass,(u,-31.92,z),(20.06,5.97,.64),.91,.24,3,front)
        m.box(paper,(u,-32.26,z),(17.12,4.35,.27),.42,.09,3,front)
        for s in (-1,1):
            bolt(m,(u+s*9.16,-32.23,z),out,.5)
        v=x+31.67
        m.rod(iron,(v,-31.42,z),(v,-31.92,z),2.15,24)
        m.tube(alloy,[(v,y,z,r) for y,r in
               ((-31.87,1.84),(-32.21,1.81),(-32.45,1.52))],24)
        m.rod(brass,(v,-32.37,z),(v,-32.58,z),1.11,18)
        m.box(black,(v,-32.59,z),(.46,1.54,.18),.21,0,2,front)
        m.rod(black,(v,-32.52,z+.36),(v,-32.73,z+.36),.41,12)
        # Nervatura della lamiera piegata all'estremità della corsa.
        for dz in (-1.12,1.12):
            m.box(iron,(x+22,-31.53,z+dz),(10.67,1.01,.36),.46,.13,2,front)
    else:
        # Ante del vano ventilato. Ogni aletta copre la propria asola
        # e fa ombra sul fondo nero in posizione di riposo.
        m.box(iron,(x,-31.56,z-5.67),(27.8,9.82,.64),1.26,.24,3,front)
        m.box(black,(x,-31.95,z-5.67),(26.42,8.48,.46),.92,.17,3,front)
        for i in range(4):
            m.box(enamel,(x,-32.73,z-8.38+1.96*i),(25.91,1.58,.74),
                  .65,.25,2,(124,0,0))
        for dz in (-11.6,11.6):
            dx = x+16.68*(1 if x>119 else -1)
            m.box(iron,(dx,-31.62,z+dz),(3.45,6.44,.86),.85,.29,2,front)
            m.rod(brass,(dx,-32.18,z+dz-2.47),(dx,-32.18,z+dz+2.47),.81,14)
            m.rod(black,(dx,-32.18,z+dz-.31),(dx,-32.18,z+dz+.31),.89,14)


def bench(m):
    # Sottopiano strutturale e bordatura continua con filetto di ottone a filo.
    m.box(walnut, (0, 0, 86.9), (330, 72, 6.2), 4.9, 1.5, 6)
    m.box(brass, (0, -35.9, 86.41), (320, .2, .53))
    m.box(iron, (0, 1.5, 82.4), (320, 61, 3.2), 2.4, .76, 4)
    for s in (-1, 1):
        x = s*119
        m.box(black, (x, 1.5, 4.44), (79, 56.9, 8.88), 3.5, .61, 3)
        m.box(oak, (x, 1.5, 7.79), (84, 61, 2.6), 1.74, .6, 3)
        m.box(walnut, (x, 1.5, 44.65), (84, 61, 72.62), 1.58, .69, 3)
        m.box(black, (x, -29, 44.68), (79.9, 70.53, .92), .34, 0, 3, front)
        for side in (-1, 1):
            m.box(oak, (x+side*40.48, -29.72, 44.58), (2.54, 2.44, 73), .91, .26)
        if s < 0:
            for z, h in [(20.9, 21.8), (41.87, 18.59), (59.18, 14.56), (73.29, 12.21)]:
                drawer(m, x, z, 77.95, h, enamel)
        else:
            for dx in (-19.68, 19.68):
                drawer(m, x+dx, 27.1, 38.52, 34, walnut)
            drawer(m, x, 53.67, 77.95, 17.76, enamel)
            drawer(m, x, 71.35, 77.95, 16.03, enamel)
        m.collision((x, 1.5, 3.25), (79, 56.9, 6.5))
        m.collision((x, .35, 43.65), (84, 63.7, 74.3))

    # Vano libero sotto il banco, traversa arretrata e appoggiapiedi antiscivolo.
    m.box(walnut, (0, 28, 62), (157, 5.2, 39.4), 1.25, .48, 3)
    m.rod(alloy, (-78, 16.5, 18), (78, 16.5, 18), 2.15, 20)
    m.rod(iron, (-63, 16.5, 18), (63, 16.5, 18), 2.44, 24)
    for x in (-75, 75):
        m.rod(brass, (x-2.33, 16.5, 18), (x+2.33, 16.5, 18), 4.14, 20)
    m.collision((0, 16.5, 18), (154, 4.9, 4.9))
    m.collision((0, 28, 61.5), (154, 5.2, 38.6))
    m.collision((0, 1.5, 82.4), (320, 61, 3.2))
    m.collision((0, 0, 86.9), (330, 72, 6.2))

    # Canalina a parete. Il diffusore a scomparsa illumina il piano senza abbagliare.
    m.box(walnut, (0, 31.7, 99.22), (324, 8.5, 18.45), 2.13, .52, 4)
    m.box(enamel, (0, 27.5, 98.92), (321, 14.34, 2.1), .9, .31, 3, front)
    m.box(walnut, (0, 29.16, 108.27), (325, 13.5, 2.55), 2.3, .56, 4)
    m.box(brass, (0, 22.56, 108.07), (318, .44, .57))
    for x in (-107, 0, 107):
        m.box(black, (x, 25.13, 106.77), (104, 4.17, .77), .72, .18, 2)
        m.box(warm, (x, 25, 106.31), (101, 2.61, .45), .87, .17, 3)
    for x in (94, 112, 130):
        m.box(iron, (x, 26.38, 98.68), (15.5, 10.77, .98), 1.4, .27, 3, front)
        for u in (-3.65, 3.65):
            m.collar(alloy, (x+u, 25.8, 98.68), out, 2.89, 2.36, .44, 18)
            m.rod(black, (x+u, 26, 98.68), (x+u, 25.86, 98.68), 2.43, 18)
            for d in (-.88, .88):
                m.rod(brass, (x+u+d, 25.9, 98.68), (x+u+d, 25.75, 98.68), .26, 8)
    m.collision((0, 29.2, 99.75), (324, 13.6, 19.5))


def flange(m, x, y, z, angle):
    """Guancia stampata a sei finestre vere. Gli spicchi condividono le coste radiali."""
    points = {}

    def vertex(u, v, d):
        key = round(u, 6), round(v, 6), d
        if key not in points:
            points[key] = len(m.vertices)
            m.vertices.append(Vector((x+u, y+d, z+v)))
        return points[key]

    for i in range(6):
        a = angle+i*tau/6
        cx, cz = 12.79*cos(a), 12.79*sin(a)
        # Bordo circolare esterno, lato del raggio, mozzo e secondo lato.
        border = []
        for j in range(8):
            border.append((21.57, a+pi*(j-4)/24))
        for j in range(8):
            border.append((21.57-2*j, a+pi/6))
        for j in range(8):
            border.append((5.57, a-pi*(j-4)/24))
        for j in range(8):
            border.append((5.57+2*j, a-pi/6))
        rings = [[] for _ in range(6)]
        for r, k in border:
            u, v = r*cos(k), r*sin(k)
            distance = ((u-cx)**2+(v-cz)**2)**.5
            rings[0].append(vertex(u, v, -.31))
            rings[-1].append(vertex(u, v, .31))
            for n, (hole, d) in enumerate(((5.36, -.31), (5.16, -.12), (5.16, .12), (5.36, .31)), 1):
                rings[n].append(vertex(cx+(u-cx)*hole/distance, cz+(v-cz)*hole/distance, d))
        for n, (p, q) in enumerate(zip(rings, rings[1:])):
            for j in range(32):
                k = (j+1) % 32
                m.face((p[j], p[k], q[k], q[j]), alloy, n in (1, 2, 3))
        for j in (*range(8), *range(16, 24)):
            p, q = rings[0], rings[-1]
            m.face((p[j+1], p[j], q[j], q[j+1]), alloy, True)
    m.collar(iron, (x, y, z), out, 21.97, 21.26, .89, 64)
    m.collar(brass, (x, y, z), out, 6.09, 4.28, .96, 36)


def rewinder(m):
    # Due supporti indipendenti su basamento comune. Gli assi sono alla stessa quota.
    m.box(iron, (-97, 7.5, 90.56), (124, 31, 1.12), 3.2, .42, 4)
    m.box(enamel, (-97, 7.5, 92.41), (123.4, 30.57, 2.96), 3.11, .83, 4)
    m.box(alloy, (-97, -7.49, 92.49), (114, .74, .39))
    for u in (-154, -40):
        for v in (-4.2, 19.2):
            bolt(m, (u, v, 93.94), up, .68)
    m.collision((-97, 7.5, 92), (124, 31, 4))
    z = 118.64
    for side in (-1, 1):
        x = -97+side*33
        m.loft(enamel, [[(x+u, y, h) for u, y in
                         [(-r+1, 11), (r-1, 11), (r, 12), (r, 19),
                          (r-1, 20), (1-r, 20), (-r, 19), (-r, 12)]]
                        for r, h in [(13.3, 93.64), (12, 96.71), (7.2, 107),
                                     (6.6, z), (5, z+3.1), (2, z+5.25)]])
        m.rod(iron, (x, 20.86, z), (x, 8.53, z), 6.55, 30)
        m.rod(brass, (x, 10.83, z), (x, 8.78, z), 6.73, 36)
        for y in (2.86, 7.84):
            flange(m, x, y, z, side*.24)
        # Nucleo del rotolo e bordi delle spire, più carico sul lato di alimentazione.
        r = 17.48 if side < 0 else 8.48
        m.rod(black, (x, 3.6, z), (x, 7.1, z), r, 64)
        for dr in (.59, 1.77, 3.12):
            m.collar(iron, (x, 3.54, z), out, r-dr, r-dr-.17, .18, 48)
        m.rod(enamel, (x, 9.5, z), (x, 1.63, z), 4.96, 32)
        m.rod(iron, (x, 1.65, z), (x, .95, z), 3.82, 20)
        m.rod(brass, (x, 1.13, z), (x, -.76, z), 2.49, 8)
        bolt(m, (x, -.74, z), out, 1.09)
        for j in range(3):
            a = tau*j/3
            bolt(m, (x+3.09*cos(a), .92, z+3.09*sin(a)), out, .41)
        m.collision((x, 15, 109), (15, 10, 30))
        m.collision((x, 5.36, z), (42, 6, 32))
        for dz in (-18.8, 18.8):
            m.collision((x, 5.36, z+dz), (24, 6, 6))

    # Manovella a sbalzo con impugnatura folle in legno, sul mozzo ricevente.
    grip = (-54.56, 109.23)
    m.rod(alloy, (-64, -.91, z), (-64, -2.35, z), 2.37, 20)
    m.box(alloy, (-59.28, -1.72, 113.94), (16.88, 3.38, 1.47), 1.58, .48, 4, (90, 45, 0))
    m.rod(brass, (grip[0], -.83, grip[1]), (grip[0], -15.79, grip[1]), 1.21, 18)
    m.tube(walnut, [(grip[0], y, grip[1], r) for y, r in
                    [(-3.35, 1.55), (-3.82, 1.86), (-5.91, 1.69), (-11.55, 1.92),
                     (-14.41, 2.28), (-15.3, 2.09), (-15.55, 1.62)]], 20)
    bolt(m, (grip[0], -15.78, grip[1]), out, .69)
    m.collision((-55, -8.34, 109.23), (5.3, 15.62, 4.46))

    # Nastro tangente ai due rotoli sul filo inferiore. Due rulli reggono la tratta libera.
    slope = 9/66
    c = (1-slope*slope)**.5
    def line(x):
        return z+(slope*(x+130)-17.48)/c
    for x in (-102, -90):
        h = line(x)-1.81
        m.box(iron, (x, 10.84, (93.67+h)/2), (3.85, 3.35, h-90), .71, .35)
        m.rod(alloy, (x, 11, h), (x, 2.91, h), 1.83, 20)
        m.rod(iron, (x, 3.3, h), (x, 2.44, h), 2.18, 20)
        bolt(m, (x, 2.41, h), out, .58)


def film(m, point, frames):
    """Passo da quattro perforazioni per fotogramma. I bordi lasciano passare la luce."""
    # Griglia unica, compresi i fianchi dei fori, con l'emulsione sul lato superiore.
    vertices = {}
    def node(i, j, side):
        key = (i, j, side)
        if key not in vertices:
            u = .475*(i//2)+(.252 if i % 2 else 0)
            v = (-1.75, -1.63, -1.41, -1.25, -1.18, -.95, .95, 1.17, 1.41, 1.63, 1.75)[j]
            vertices[key] = len(m.vertices)
            m.vertices.append(Vector(point(u, v, side)))
        return vertices[key]

    def solid(i, j):
        if not (0 <= i < frames*8 and 0 <= j < 10):
            return False
        return j not in (1, 8) or i % 2

    for i in range(frames*8):
        for j in range(10):
            if not solid(i, j):
                continue
            frame = i//8
            corner = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]
            top = [node(a, b, .053) for a, b in corner]
            base = [node(a, b, 0) for a, b in corner]
            mat = brass if j == 3 else black
            if j in (4, 5, 6) and i % 8 != 7:
                mat = glass if j == 5 else iron
                if j == 4 and i % 8 == frame % 6:
                    mat = paper
            m.face(top, mat, True)
            m.face(reversed(base), black, True)
            for k, (dx, dy) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
                if not solid(i+dx, j+dy):
                    p = (k+1) % 4
                    # Taglio netto della perforazione. L'emulsione e il bordo
                    # alto mezzo millimetro hanno normali distinte.
                    m.face((base[k], base[p], top[p], top[k]), black, False)


def inspector(m):
    # Visore a luce diffusa, guide e riga di controllo.
    m.box(iron, (2, -7, 90.92), (61, 31, 1.84), 3.13, .57, 5)
    m.box(alloy, (2, -7, 91.78), (60.79, 30.75, .6), 3.08, .27, 5)
    m.box(black, (2, -7, 92.06), (55.9, 24.9, .4), 2.36, .12, 4)
    m.box(warm, (2, -7, 92.26), (54.68, 23.68, .28), 1.94, .12, 5)
    for x in (-26.43, 30.43):
        for y in (-20.08, 6.08):
            bolt(m, (x, y, 92.08), up, .43)
    for j in range(101):
        h = 1.45 if j % 10 == 0 else .92 if j % 2 == 0 else .53
        m.box(iron, (-23+j*.5, -21.8+h*.5, 92.1), (.085, h, .09))
    film(m, lambda u, v, d: (u-24.6, -7+v+.31*sin(u*.125), 92.399+d+.36*exp(-((u-48)/3)**2)), 28)
    m.collision((2, -7, 91.21), (61, 31, 2.42))

    # Contametri a quattro cifre e due manopole zigrinate.
    m.box(enamel, (-7.1, 16.35, 95.57), (46.4, 14.8, 11.14), 2.4, .94, 4)
    m.box(alloy, (-7.1, 8.86, 95.65), (44.82, 9.34, .62), .87, .21, 3, front)
    m.box(black, (-8.7, 8.46, 95.63), (18.94, 7.19, .69), 1.08, .26, 3, front)
    for number, bars in enumerate(("abcdef", "bc", "abdeg", "abcdefg")):
        for i, (du, dz) in enumerate(((0, 2.34), (1.42, 1.17), (1.42, -1.17), (0, -2.34),
                                      (-1.42, -1.17), (-1.42, 1.17), (0, 0))):
            if "abcdefg"[i] in bars:
                size = (2.68, .43, .14) if du == 0 else (.43, 2.03, .14)
                m.box(screen, (-14.97+number*4.18+du, 8.08, 95.64+dz), size, .2, 0, 2, front)
    for x in (-23.36, 9.88):
        m.rod(iron, (x, 8.71, 95.6), (x, 6.73, 95.6), 3.42, 32)
        m.rod(brass, (x, 6.8, 95.6), (x, 5.94, 95.6), 2.84, 32)
        m.rod(black, (x, 5.99, 95.6), (x, 5.72, 95.6), 2.49, 32)
        m.box(paper, (x, 5.68, 97.31), (.21, .15, 1.09))
        for j in range(24):
            a = j*tau/24
            p = x+3.41*cos(a)
            h = 95.6+3.41*sin(a)
            m.rod(alloy, (p, 8.18, h), (p, 6.95, h), .12, 6)
    for z, slot in ((93.51, warm), (97.55, red)):
        m.collar(iron, (3.74, 8.44, z), out, 1.23, .79, .84, 16)
        m.rod(slot, (3.74, 8.46, z), (3.74, 7.93, z), .82, 16)
    for j in range(14):
        m.box(iron, (-17+j*1.52, 16.79, 101.15), (.64, 7.33, .13), .29, 0, 3)
    m.collision((-7.1, 14.78, 95.57), (46.4, 18.21, 11.14))


def task_light(m):
    # Lampada compensata a parallelogramma. I tiranti abbracciano i tre perni.
    foot, elbow, head = (34, 15, 101), (50, 15, 140), (8, -5, 151)
    m.tube(iron, [(34, 15, z, r) for z, r in [(90, 8.15), (90.81, 8.15), (91.6, 7.72),
                                             (92.52, 4.12), (93.64, 3.28)]], 32)
    m.rod(brass, (34, 15, 93), (34, 15, 95), 3.18, 30)
    m.rod(enamel, (34, 15, 94.98), foot, 2.67, 24)
    for start, end in ((foot, elbow), (elbow, head)):
        for dy in (-1.84, 1.84):
            a = Vector(start)+Vector((0, dy, 0))
            b = Vector(end)+Vector((0, dy, 0))
            m.rod(enamel, a, b, 1.12, 14)
            m.rod(alloy, a*.77+b*.23, a*.33+b*.67, 1.16, 16)
        m.rod(iron, start, end, .42, 10)
    for x, y, z in (foot, elbow, head):
        m.rod(iron, (x, y+3.19, z), (x, y-3.19, z), 3.34, 28)
        m.rod(brass, (x, y-3.18, z), (x, y-3.88, z), 2.43, 24)
        bolt(m, (x, y-3.86, z), out, 1.22)
    # Molla di richiamo fra il collo e il leveraggio inferiore.
    m.rod(iron, (31, 15, 101), (37, 15, 120), .35, 10)
    m.tube(brass, [(31+6*t+.92*cos(a), 15+.92*sin(a), 101+19*t-.29*cos(a), .172)
                   for j in range(193) for t, a in [(j/192, j*tau/8)]], 6)
    m.rod(brass, (37, 15, 120), (42, 15, 120), .47, 12)
    # Calotta tornita con risvolto, riflettore e diffusore separati.
    def ring(r, z):
        return [(8+r*cos(j*tau/48), -5+r*sin(j*tau/48), z) for j in range(48)]
    m.loft(enamel, [ring(r, z) for r, z in
                    [(13.4, 134.9), (13.55, 135.63), (13.38, 136.78), (12.52, 138.49),
                     (10.72, 140.31), (7.4, 142.56), (5.45, 143.83), (4.39, 144.79),
                     (4, 146), (2.99, 148.92), (2.51, 148.92), (2.51, 143.24),
                     (9, 140.38), (12, 137.33), (12.67, 134.9)]], closed=True)
    m.collar(brass, (8, -5, 135.2), up, 13.66, 12.63, .78, 48)
    m.collar(alloy, (8, -5, 137.66), up, 12.8, 11.84, 2, 48)
    m.rod(warm, (8, -5, 136.97), (8, -5, 137.91), 11.96, 48)
    m.collar(brass, (8, -5, 145.73), up, 4.39, 3.82, .93, 30)
    m.collision((34, 15, 94.84), (16.3, 16.3, 9.68))
    for a, b in ((Vector(foot), Vector(elbow)), (Vector(elbow), Vector(head))):
        for i in range(4):
            center = a+(b-a)*((i+.5)/4)
            m.collision(center, [abs(d)/4+5.4 for d in b-a])
    m.collision((8, -5, 140.27), (26.4, 26.4, 10.74))
    m.collision((8, -5, 149.05), (8.76, 8.76, 9.75))


def splicer(m):
    # Banco di giunzione. Il nastro entra da sinistra e passa sotto il pressore.
    m.box(black, (82, -5.3, 90.75), (46, 34, 1.5), 3.5, .61, 4)
    m.box(enamel, (82, -5.3, 92.74), (45.55, 33.67, 3.11), 3.37, 1.16, 5)
    m.box(alloy, (82, -7, 94.52), (43, 16, 1.11), 1.52, .45, 4)
    for u in (-1, 1):
        m.box(iron, (82, -7+u*2.39, 95.26), (42.12, 1.09, .61), .49, .19, 3)
        for k in range(12):
            m.rod(brass, (64+k*3.23, -7+u*2.42, 95.52),
                  (64+k*3.23, -7+u*2.42, 95.79), .264, 10)
        m.box(paint, (82+u*12.7, -7, 95.22), (14.2, 3.62, .4), .39, .13)
        for d in (-1, 1):
            bolt(m, (82+19*u, -7+d*6.28, 95.09), up, .46)
        # Spalle di sostegno del rullo di nastro adesivo.
        x = 82+u*5.61
        m.box(iron, (x, 4.4, 99.03), (1.54, 6.61, 11.48), .59, .29, 3)
        m.rod(alloy, (x-.94, 4.4, 104.46), (x+.94, 4.4, 104.46), 3.13, 24)
        bolt(m, (x+u*.9, 4.4, 104.46), (u, 0, 0), 1.04)
    m.rod(iron, (74.08, 4.4, 104.46), (89.92, 4.4, 104.46), 1.14, 24)
    m.collar(paper, (82, 4.4, 104.46), right, 7.12, 2.99, 4.47, 44)
    m.collar(oak, (82, 4.4, 104.46), right, 3.13, 2.43, 4.54, 36)
    m.rod(paint, (78.09, 4.4, 104.46), (85.91, 4.4, 104.46), 2.51, 28)
    # Leva inclinata del pressore, battuta e controstampo.
    m.rod(brass, (74.81, -.8, 97.31), (89.19, -.8, 97.31), 1.27, 24)
    for x in (76.39, 87.61):
        m.rod(iron, (x, 1.6, 95.5), (x, -.8, 97.31), 1.09, 14)
        m.rod(alloy, (x, -.8, 97.31), (x, -18.3, 105.28), .95, 14)
    m.box(paint, (82, -7.3, 100.15), (13.9, 7.6, 2.26), 1, .52, 3, (-24.5, 0, 0))
    m.box(black, (82, -7.7, 98.93), (10.3, 5.2, .92), .39, .25, 3, (-24.5, 0, 0))
    m.rod(iron, (73.24, -18.3, 105.28), (90.76, -18.3, 105.28), 1.37, 24)
    m.rod(enamel, (75.11, -18.3, 105.28), (88.89, -18.3, 105.28), 1.81, 28)
    for x in (74.61, 89.39):
        m.collar(brass, (x, -18.3, 105.28), right, 1.88, 1.21, 1.14, 20)
    m.box(iron, (98, -6.31, 95.85), (1.22, 16.28, .83), .41, .32)
    m.rod(alloy, (98, .42, 95.84), (98, -14.77, 102.51), .57, 14)
    m.rod(black, (98, -13.1, 101.8), (98, -19.21, 104.45), 1.13, 16)
    for x, slot in ((64.9, red), (68.5, glass)):
        m.collar(iron, (x, -18.11, 94.36), up, 1.54, 1.06, .53, 20)
        m.rod(slot, (x, -18.11, 94.21), (x, -18.11, 94.91), 1.08, 20)
    m.collision((82, -5.3, 92.81), (46, 34, 5.62))
    m.collision((82, 4.4, 103.46), (14.83, 14.13, 16.6))
    m.collision((82, -11.54, 101.11), (17.24, 19.6, 11.8))
    m.collision((98, -13.1, 101.8), (2.18, 12.22, 6.84))


def tools(m):
    # Tappetino autorigenerante, reticolo da due centimetri e riga con arresto.
    m.box(iron, (102, -7, 90.13), (114, 51, .26), 2.44, .1, 4)
    # Il tappetino ha una propria superficie. In sala riceve il linoleum
    # da taglio, mentre le carenature delle macchine conservano la lacca.
    m.box("MI_Camoscio", (102, -7, 90.29), (113.48, 50.48, .17), 2.31, .06, 3)
    for i in range(24):
        m.box(iron, (108+2*i, -11, 90.391), (.069, 36, .033))
    for i in range(19):
        m.box(iron, (131, -29+2*i, 90.393), (46, .073, .034))
    m.box(alloy, (130, -26.65, 90.64), (47, 3.73, .42), .53, .16)
    m.collar(black, (151, -26.65, 90.88), up, .71, .48, .11, 16)
    for i in range(86):
        length = 1.65 if i % 10 == 0 else .96 if i % 2 == 0 else .57
        m.box(black, (108+i*.47, -25.03-length*.5, 90.88), (.075, length, .071))

    # Lo sfrido lascia la giuntatrice e conserva la curvatura del rocchetto.
    def scrap(u, v, d):
        z = 90.44+5.33*exp(-(u/7.64)**2)+2.73*exp(-((u-30.5)/4.21)**2)
        return 101.56+u, -6.79+v-7.5*sin(u*.057)**2, z+d
    film(m, scrap, 24)
    m.collar(paper, (123, -1.65, 91.59), up, 5.18, 3.86, 2.34, 36)
    m.collar(oak, (123, -1.65, 91.59), up, 3.89, 3.46, 2.46, 36)
    m.box(paper, (129.14, 3.08, 90.49), (12, 2.18, .092), rotation=(0, 0, -7))
    # Portamatite in lamiera aggraffata. Mine di grafite e due matite dermatografiche.
    m.collar(iron, (146.5, 11.46, 96.26), up, 5.98, 5.59, 11.7, 40)
    m.rod(enamel, (146.5, 11.46, 90.37), (146.5, 11.46, 90.95), 5.99, 40)
    for z in (91.13, 102.13):
        m.collar(brass, (146.5, 11.46, z), up, 6.1, 5.52, .69, 40)
    for j, slot in enumerate((oak, brass, paper, enamel, walnut, paint, iron, red)):
        a = j*tau/8
        length = 16.8+2.35*sin(5*j)+1.62*cos(2*j)
        start = Vector((146.5+1.96*cos(a), 11.46+1.96*sin(a), 90.91))
        axis = Vector((.23*cos(a), .23*sin(a), 1))
        end = start+axis*length
        m.rod(slot, start, end, .59, 6)
        m.tube(oak, [(*end, .598), (*(end+axis*1.52), .21)], 6)
        m.tube(red if j == 2 else black, [(*(end+axis*1.48), .218),
                                          (*(end+axis*1.97), .064)], 6)
    m.collision((146.5, 11.46, 101.32), (12, 12, 21.86))
    # Lente di controllo con ghiera zigrinata e treppiede corto.
    x, y = 44, -15
    m.collar(black, (x, y, 91.09), up, 4.77, 3.68, 2.08, 28)
    for i in range(3):
        a = i*tau/3
        m.rod(alloy, (x+4.23*cos(a), y+4.23*sin(a), 92),
              (x+3.3*cos(a), y+3.3*sin(a), 96.5), .46, 10)
    m.collar(iron, (x, y, 97.31), up, 4.07, 3.02, 2.66, 32)
    m.collar(brass, (x, y, 98.53), up, 4.1, 3.04, .47, 32)
    m.tube(glass, [(x, y, z, r) for z, r in
                   [(97.53, 3.23), (98.52, 3.17), (98.96, 2.63), (99.19, 1.44), (99.26, .63)]], 32)
    for j in range(36):
        a = j*tau/36
        u, v = x+4.05*cos(a), y+4.05*sin(a)
        m.rod(alloy, (u, v, 96.44), (u, v, 98.19), .112, 6)
    m.collision((x, y, 94.58), (9.5, 9.5, 9.16))


def records(m):
    # Scatola metallica delle code, chiusura a pressione e cartellino di repertorio.
    x, y = -132, -21.4
    m.rod(iron, (x, y, 90), (x, y, 94.79), 12.35, 56)
    m.rod(alloy, (x, y, 94.77), (x, y, 95.21), 12.77, 56)
    for z in (90.42, 91.14, 94.21):
        m.collar(alloy, (x, y, z), up, 12.56, 12.14, .43, 48)
    for r in (12.36, 10.96, 9.81):
        m.collar(iron, (x, y, 95.21), up, r, r-.24, .24, 48)
    m.box(paper, (x, y, 95.28), (14, 8, .14), .41, .05)
    m.box(red, (x-5.67, y, 95.38), (1.51, 7.77, .077))
    for h in (1.07,-1.17):
        m.box(iron, (x+.86,y+h,95.38), (10.91,.087,.075))
    # Serratura della latta e cerniera posteriore.
    for s in (-1,1):
        v=y+s*12.23
        m.box(iron,(x,v,92.63),(5.38,.98,3.98),.47,.17,3)
        m.rod(alloy,(x-2.84,v+s*.54,94.08),(x+2.84,v+s*.54,94.08),.44,16)
        for dx in (-1.84,1.84):
            bolt(m,(x+dx,v+s*.47,91.46),(0,s,0),.37)
    m.box(brass,(x,y-13.11,92.77),(2.42,.78,2.44),.37,.19,3)
    m.collision((x, y, 92.74), (24.65, 24.65, 5.48))
    # Scheda di lavorazione a righe, fermaglio a molla e matita appoggiata al lato.
    m.box(oak, (-88, -21.35, 90.44), (32, 21.8, .88), 1.46, .31, 4)
    m.box(paper, (-88, -21.35, 91.07), (30.4, 20.25, .48), .33, .13)
    m.box(enamel,(-88,-16.71,91.33),(27,3.33,.092),.27,.04,2)
    for i in range(6):
        m.box(iron,(-88,-29.97+i*2.29,91.32),(27,.067,.042))
    for x in (-100.64,-93.39,-85.91,-75.52):
        m.box(iron,(x,-24.25,91.32),(.069,11.38,.042))
    for x in (-101.96,-74.18):
        for j in (-1,0,1):
            m.rod(walnut,(x,-22.6+j*6.28,91.28),(x,-22.6+j*6.28,91.33),.32,14)
    for j in range(3):
        m.box((iron,enamel,brass)[j],(-72.3,-17-j*4.85,91.02),(2.52,4.39,.2),.34,.07,3)
    m.collision((-88, -21.35, 90.66), (32, 21.8, 1.32))
    m.box(alloy, (-88, -12.98, 91.56), (13, 3.6, .53), .57, .16)
    m.rod(iron, (-93.2, -12.39, 91.9), (-82.8, -12.39, 91.9), .44, 14)
    m.rod(enamel, (-69, -29, 90.55), (-67, -13.1, 90.55), .51, 6)
    m.tube(oak, [(-67, -13.1, 90.55, .51), (-66.78, -11.2, 90.55, .14)], 6)
    m.rod(black,(-66.78,-11.2,90.55),(-66.69,-10.51,90.55),.138,8)
    for r in (0,.23,.47):
        m.rod(alloy,(-69+.126*r,-29+r,90.55),(-68.98+.126*r,-28.83+r,90.55),.529,12)
    m.rod(brass,(-69.13,-30,90.55),(-69,-29,90.55),.5,12)


def stool(m):
    # Sgabello girevole arretrato dal banco. Il poggiapiedi è una corona
    # separata dalla colonna cromata e sorretta da tre razze.
    y = -42
    m.tube(iron,[(0,y,z,r) for z,r in ((.1,25),(.69,26.8),(1.54,26.82),
                                             (2.12,26.1),(3.4,22),(5.4,5.6),(8.2,4.7),(32,4.7))],48)
    m.rod(alloy,(0,y,31),(0,y,58),3.19,32)
    m.collar(brass,(0,y,31),up,4.98,3.54,1.63,32)
    m.collar(alloy,(0,y,21.6),up,21.12,19.37,1.92,48)
    for i in range(3):
        x,d=cos(i*tau/3),sin(i*tau/3)
        m.rod(iron,(x*4,y+d*4,20.2),(x*20.17,y+d*20.17,21.6),1.08)
    m.tube(walnut,[(0,y,z,r) for z,r in ((53.9,6.1),(55.4,16),(55.8,20.9),
                                        (57,21.9),(58.72,22),(59.3,21.6))],48)
    # La bombatura e l'incavo centrale condividono la stessa normale
    # di sezione, anche dove cambia il segno della pendenza.
    def profile(mat,levels,closed=False):
        m.loft(mat,[[(r*cos(i*tau/64),y+r*sin(i*tau/64),z) for i in range(64)]
                    for z,r in levels],closed=closed)
    profile("MI_Ocra",[(59,20.8),(59.7,21.4),(61.7,22.42),(62.3,22.53),
                       (62.66,22.46),(63.1,22.41),(64,22.19),(65.6,20.67),
                       (66.2,16.3),(65.71,12.4),(65.06,9.1),(64.8,5),(64.79,1)])
    profile(walnut,[(62.36,22.39),(62.41,22.64),(62.67,22.79),(62.86,22.61),
                    (62.89,22.33)],True)
    for i in range(68):
        t=tau*i/68
        m.rod(paper,(21.07*cos(t),y+21.07*sin(t),65.2),
              (21.07*cos(t+.053),y+21.07*sin(t+.053),65.2),.052,5)
    m.collar(brass,(0,y,59),up,21.83,20.23,.53,48)
    m.collision((0,y,4.1),(43,43,8))
    m.collision((0,y,33),(10,10,57))
    m.collision((0,y,60),(39,39,12))


def finishing(m):
    # Lo stesso passo della striscia sotto il visore. La tangente fra le due
    # spire misura poco più di 34 fotogrammi. La piccola differenza rientra
    # nel primo e nell'ultimo tratto, nascosti dalle flange delle bobine.
    slope=9/66
    c=(1-slope*slope)**.5
    start=-130+slope*17.48
    end=-64+slope*8.48
    def track(u,v,d):
        x=start+(end-start)*u/(34*1.9)
        return x,5.35+v,118.64+(slope*(x+130)-17.48)/c-.064+d
    film(m,track,34)
    # Linguette elastiche del visore. La punta si appoggia sull'orlo
    # esterno dell'acetato, senza entrare nel fotogramma.
    for u in (2.31,38.44):
        x=u-24.6
        mid=-7+.31*sin(u*.125)
        for s in (-1,1):
            y=mid+s*4.12
            m.rod(iron,(x,y,92.35),(x,y,92.73),1.02,16)
            profile=[(1.59,92.45),(1.59,92.68),(2.24,93.03),(4.91,93.03),
                     (4.91,92.69),(2.39,92.69),(1.85,92.45)]
            m.loft(alloy,[[(x+dx,mid+s*dy,z) for dy,z in
                           (reversed(profile) if s>0 else profile)] for dx in (-.64,.64)],False)
            bolt(m,(x,y,93),up,.56)
    # Battuta del rocchetto e dadi del freno, con collari separati per la
    # manovella destra. Nei supporti centrali si vedono le guide laterali.
    for x in (-130,-64):
        m.collar(alloy,(x,2.38,118.64),out,20.86,20.57,.47,64)
        for j in range(6):
            a=(.24 if x>-100 else -.24)+tau*(j+.5)/6
            u,v=cos(a),sin(a)
            m.rod(iron,(x+7.61*u,2.49,118.64+7.61*v),
                  (x+18.76*u,2.49,118.64+18.76*v),.159,7)
            bolt(m,(x+19.36*u,2.53,118.64+19.36*v),out,.53)
        m.collar(brass,(x,21.21,118.64),out,4.92,2.81,.92,24)
        m.rod(iron,(x,20.63,118.64),(x,23.13,118.64),2.95,8)
        bolt(m,(x,23.08,118.64),(0,1,0),1.2)
    for x in (-102,-90):
        h=track((x-start)*64.6/(end-start),0,0)[2]-1.746
        m.rod(brass,(x,7.23,h),(x,7.77,h),2.14,18)
        m.rod(iron,(x,7.64,h),(x,9.45,h),1.21,16)
        m.rod(iron,(x,3.54,h),(x,3.18,h),2.13,16)
    # Manicotto di taratura del freno, con scatto e marcatura radiale.
    x,y=-97,-1.02
    m.box(iron,(x,y,94.08),(11.8,9.13,.77),2.3,.28)
    m.rod(alloy,(x,y,94.39),(x,y,94.93),3.88,28)
    m.rod(enamel,(x,y,94.89),(x,y,97.82),2.76,28)
    m.rod(black,(x,y,97.65),(x,y,97.89),2.16,24)
    m.rod(paper,(x-.51,y+.83,97.89),(x-.97,y+1.76,97.89),.16,7)
    for j in range(16):
        a=tau*j/16
        m.rod(iron,(x+3.06*cos(a),y+3.06*sin(a),94.94),
              (x+3.65*cos(a),y+3.65*sin(a),94.94),.077,6)

    # La banda adesiva esce dal rotolo, gira sul rullino e scompare nella
    # fessura della piastra. I due fianchi non toccano la superficie adesiva.
    for s in (-1,1):
        m.collar(alloy,(82+2.35*s,4.4,104.46),right,5.24,4.87,.29,32)
        m.rod(brass,(82+3.84*s,4.4,104.46),(82+4.92*s,4.4,104.46),1.92,20)
        m.box(iron,(82+s*4.44,-7.67,102.66),(1.2,3.61,4.82),.54,.28,3,(-24.5,0,0))
        bolt(m,(82+s*5.02,-8.07,104.21),(s,0,0),.73)
        bolt(m,(82+s*8.61,-18.3,105.28),(s,0,0),.89)
    m.rod(alloy,(76.94,-8.07,104.21),(87.06,-8.07,104.21),1.12,24)
    m.box(black,(82,-9.22,102.14),(5.5,.57,.53),.23,.12,2,(-24.5,0,0))
    path=[]
    for y,z,r,angles in ((4.4,104.46,7.125,(1.93,2.013,2.095)),
                         (-8.07,104.21,1.12,(2.095,2.325,2.56,2.86,pi)),
                         (-8.07,102.19,1.12,(pi,))):
        for a in angles:
            path.append([(82+2.21*dx,y+(r+v)*cos(a),z+(r+v)*sin(a))
                         for dx,v in ((-1,-.027),(1,-.027),(1,.027),(-1,.027))])
    m.loft(paper,path)
    # Leva di taglio con fulcro, rotella di contrasto e presa antiscivolo.
    m.rod(iron,(96.49,.42,95.84),(99.51,.42,95.84),1.22,20)
    for side in (-1,1):
        bolt(m,(98+1.45*side,.42,95.84),(side,0,0),.71)
    for i in range(5):
        h=i*.174+.087
        m.rod(iron,(98,-13.1-6.11*h,101.8+2.65*h),
              (98,-13.1-6.11*(h+.046),101.8+2.65*(h+.046)),1.18,14)
    for j in range(12):
        a=j*tau/12
        y,z=-18.3+1.78*cos(a),105.28+1.78*sin(a)
        m.rod(iron,(75.36,y,z),(88.64,y,z),.106,7)
    for j in range(33):
        width=1.58 if j%8==0 else .92 if j%4==0 else .56
        m.box(black,(66+j*.95,-14+width*.5,95.09),(.084,width,.087))
    # Cavo di alimentazione con ricchezza ai due snodi. Le clip seguono
    # il lato posteriore del parallelogramma, sopra le boccole del perno.
    for x,y,z in ((34,15,101),(50,15,140),(8,-5,151)):
        m.rod(brass,(x,y+3.11,z),(x,y+4.06,z),1.18,16)
    m.tube(black,[(x,y,z,.35) for x,y,z in
                  [(34,20,91.37),(34,21,92.56),(34,20.8,96.3),(34,18.86,101),
                   (36,18.51,107),(46.1,18.51,132),(48.9,19.1,137),(50.5,19,139.26),
                   (50.63,18.77,141.41),(49.74,18.21,142.54),(48.4,17.41,142.69),
                   (44,15.77,142.11),(18,3.2,148.72),(12,.69,150.88),
                   (9.13,-.09,151.32),(8,-1.03,151)]],10)
    m.rod(iron,(34,20,90.88),(34,20,92.18),.91,16)
    # Comando dell'alzata sotto lo sgabello.
    m.rod(iron,(0,-42,52.61),(0,-42,54.64),5.24,24)
    m.rod(alloy,(2,-42,53),(17,-47,49.12),.76,14)
    m.tube(iron,[(15,-46.36,49.57,1.24),(16,-46.7,49.39,1.54),
                  (21,-48.42,48.08,1.75),(21.72,-48.66,47.91,1.37)],18)


def woodwork(m):
    # Paraspigoli della cassa, piedino regolabile e appoggio in gomma.
    for sign in (-1,1):
        cx=119*sign
        for dx in (-39.21,39.21):
            x=cx+dx
            m.box(iron,(x,-30.85,44.66),(1.34,.73,71.12),.34,.26,3)
            for z in (12.68,76.32):
                bolt(m,(x,-31.18,z),out,.53)
        m.box(iron,(cx,-26.91,3.98),(76.3,1.05,4.87),.43,.22)
        m.box(alloy,(cx,-27.46,4.16),(71.65,.43,1.86),.17,.12)
        # Angolari del ripiano su entrambe le testate. La battuta segue
        # la venatura lunga, i ribattini sono su piani diversi dal filetto.
        m.box(iron,(sign*161.21,1.86,43.32),(1.01,53.42,65.2),.48,.29)
        m.box(oak,(sign*161.81,1.86,43.32),(.72,50.67,62.2),.31,.21)
        for y in (-20.7,24.3):
            for z in (15.8,70.7):
                bolt(m,(sign*162.17,y,z),(sign,0,0),.81)
        for y in (-21.86,21.86):
            # Staffe a squadra avvitate nel traverso, visibili sotto il piano.
            m.box(iron,(sign*75.57,y,73),(3.4,6.6,15.46),1.2,.53)
            m.box(iron,(sign*69.21,y,79.67),(14.66,6.72,2.52),1.8,.74)
            m.rod(alloy,(sign*74.73,y,66.63),(sign*63.18,y,79.16),1.16,14)
            bolt(m,(sign*73.9,y,75.2),(-sign,0,0),.79)
    for x in (-67.4,67.4):
        m.rod(iron,(x-2.29,16.5,18),(x+2.29,16.5,18),2.71,20)
    # La pedana è calzata sulla traversa esistente e non scende a terra.
    for x in (-36,36):
        m.rod(black,(x-21,16.5,18),(x+21,16.5,18),2.63,26)
        for i in range(10):
            a=tau*i/10
            y,z=16.5+2.67*cos(a),18+2.67*sin(a)
            m.rod(iron,(x-20.6,y,z),(x+20.6,y,z),.17,7)
        for d in (-21,21):
            m.rod(brass,(x+d-.61,16.5,18),(x+d+.61,16.5,18),2.94,24)
    # Profilo ripiegato della mensola portacarte sotto l'alzata.
    m.box(walnut,(0,1.73,78.2),(91.91,54,5.63),2.88,.84,3)
    m.box(black,(0,-25.23,78.2),(90.84,4.82,.81),1.39,.33,3,front)
    m.box(oak,(0,-26.07,78.24),(89.46,3.88,1.36),1.28,.39,3,front)
    m.box(iron,(0,-26.78,78.14),(28.26,2.63,.69),1.19,.25,3,front)
    m.box(brass,(0,-27.73,77.82),(25,1.98,.83),.73,.26,3)
    for x in (-34,34):
        bolt(m,(x,-26.72,78.2),out,.58)


def backrest(m):
    # Schienalino curvo. Le sezioni seguono un arco ribassato e perdono
    # altezza alle estremità. I montanti restano fuori dal bordo del sedile.
    def datum(x):
        return -65.32+6.85*(x/19)**2,77.33-2.43*(x/19)**2
    def shell(slot, offset, depth, half, radius, length):
        rings=[]
        for i in range(35):
            t=sin((i-17)*pi/34)
            x=t*length
            cy,cz=datum(x)
            h=half-.91*t*t
            corner=max(abs(x)-length+3.46,0)
            h-=3.46-(3.46**2-corner**2)**.5
            taper=max(0,(abs(t)-.928)/.072)
            d=depth*(1-.35*taper)
            r=radius*(1-.48*taper)
            ring=[]
            for j,(sy,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
                for a in range(4):
                    angle=(j+a/3)*pi/2
                    ring.append((x,cy+offset+sy*(d-r)+r*cos(angle),
                                 cz+sz*(h-r)+r*sin(angle)))
            rings.append(ring)
        m.loft(slot,rings)
    shell(walnut,0,1.04,7.08,.83,19.5)
    shell(black,1.09,.55,6.63,.42,19.15)
    shell("MI_Ocra",2.32,1.24,6.37,1.09,18.86)
    for sign in (-1,1):
        x=sign*11.74
        y,z=datum(x)
        # Bande piegate fissate al multistrato con contropiastre sagomate.
        m.rod(iron,(x,-52,55.92),(x,-60.26,55.92),1.41,16)
        m.tube(alloy,[(x,b,h,r) for b,h,r in (
            (-58.85,55.92,1.31),(-62.43,55.92,1.28),(-64.39,56.35,1.26),
            (-65.63,57.86,1.27),(-65.94,60.17,1.27),(-65.94,69.82,1.27),
            (-65.68,71.87,1.28),(-64.38,74.18,1.34))],18)
        m.rod(iron,(x,-65.94,63.74),(x,-65.94,68.54),1.58,18)
        m.rod(brass,(x,-65.94,67.82),(x,-65.94,68.61),1.64,18)
        m.box(iron,(x,y-1.11,z),(4.52,10.22,1.58),1.82,.61,4,(90,0,sign*23))
        m.rod(alloy,(x,y-.88,z-1.72),(x,y-2.83,z-1.72),1.61,18)
        bolt(m,(x,y-2.79,z-1.72),out,.84)
        bolt(m,(x,y-1.87,z+3.14),out,.56)
    # Profilo di battuta, piatto portante e collarino dell'ammortizzatore.
    m.collar(black,(0,-42,2),up,26.45,25.61,1.61,48)
    m.collar(brass,(0,-42,2.82),up,24.23,23.41,.63,48)
    m.collar(black,(0,-42,21.62),up,20.86,19.57,2.3,48)
    m.collar(alloy,(0,-42,53.72),up,5.41,4.73,1.47,32)
    for i in range(6):
        a=i*tau/6
        m.rod(brass,(4.58*cos(a),-42+4.58*sin(a),23.31),
              (4.58*cos(a),-42+4.58*sin(a),28.36),.37,9)
    for i in range(8):
        a=i*tau/8
        bolt(m,(16.86*cos(a),-42+16.86*sin(a),55.43),(0,0,-1),.64)


def viewer(m):
    # Visore a prisma per la messa in quadro. Il piede poggia interamente
    # sul tappetino, a destra della giuntatrice e dietro lo sfrido di film.
    x=121
    m.box(black,(x,12.76,90.88),(31.12,10.43,1.08),2.13,.42,4)
    m.box(enamel,(x,13.61,93.62),(31.72,13.81,5.24),2.37,1.06,5)
    m.box(alloy,(x,13.61,96.19),(31.45,13.51,.83),2.26,.31,5)
    m.box(iron,(x,16.15,101.41),(24.14,9.43,10.31),1.72,.56,4)
    # Piste di trascinamento, sportello e due volani di avanzamento manuale.
    for sign in (-1,1):
        a=x+sign*11.31
        m.box(iron,(a,11.02,98.33),(6.75,7.99,3.8),1.03,.51,3)
        m.rod(brass,(a,7.21,98.22),(a,5.91,98.22),2.16,22)
        m.rod(iron,(a,6.12,98.22),(a,2.77,98.22),2.86,32)
        m.rod(alloy,(a,2.88,98.22),(a,2.31,98.22),2.64,28)
        m.rod(enamel,(a,2.42,98.22),(a,2.11,98.22),2.22,26)
        for j in range(18):
            angle=tau*j/18
            u,z=a+2.86*cos(angle),98.22+2.86*sin(angle)
            m.rod(black,(u,5.68,z),(u,3.1,z),.14,7)
        bolt(m,(a,2.17,98.22),out,.88)
        m.rod(iron,(a+1.57,2.15,98.22),(a+1.57,1.1,98.22),.55,14)
    m.box(black,(x,10.6,98.12),(14.43,3.76,3.57),1.43,.57,4,front)
    m.box(alloy,(x,8.88,98.26),(13.75,2.41,.63),.82,.21,4,front)
    m.box(black,(x,8.49,98.26),(11.52,.83,.44),.39,.14,3,front)
    for u in (-8.26,8.26):
        bolt(m,(x+u,6.72,93.68),out,.62)
    for u,slot in ((-3.1,screen),(0,paint),(3.1,red)):
        m.rod(iron,(x+u,6.88,93.71),(x+u,6.17,93.71),1.11,18)
        m.rod(slot,(x+u,6.28,93.71),(x+u,5.82,93.71),.81,18)

    # Cassa in lamiera smaltata e collare d'ispezione del prisma.
    m.box(paint,(x,16.13,107.82),(32.46,12.55,8.18),2.48,1.11,4)
    m.box(enamel,(x,15.19,123.17),(35.64,28.28,15.23),4.57,2.07,5,front)
    m.box(iron,(x,9.72,107.22),(30.16,5.16,1.26),1.01,.44,4,front)
    m.box(brass,(x,9.07,107.22),(24.41,4.35,.61),.74,.22,4,front)
    m.box(black,(x,8.74,107.22),(23.73,3.79,.32),.58,.13,3,front)
    for u in (-13.61,13.61):
        bolt(m,(x+u,9.13,107.22),out,.68)
    for i in range(-6,7):
        m.box(iron,(x+2.14*i,15.43,137.27),(1.17,7.16,.54),.56,.19,3)
    # Paraluce a sezione variabile con apertura reale. Le ali sono più
    # corte sotto il vetro per mantenere l'accesso alla finestra del film.
    def ring(d,w,h,r,tilt):
        profile=[]
        for i,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for j in range(6):
                a=tau*(i+j/5)/4
                dx=sx*(w/2-r)+r*cos(a)
                dz=sz*(h/2-r)+r*sin(a)
                profile.append((x+dx,d-tilt*dz,123.18+dz))
        return profile
    profile=[(9.4,32.4,24.8,3.7,0),(7.13,32.4,24.8,3.7,0),
             (6.28,31.76,24.16,3.54,0),(5.73,30.68,23.08,3.09,0),
             (1.3,30.68,23.08,2.98,.25),(.48,30.29,22.69,2.79,.25),
             (.41,29.03,21.43,2.23,.25),(.94,28.48,20.88,2,.25),
             (6.21,26.67,19.09,1.84,0),(8.44,26.67,19.09,1.84,0)]
    base=len(m.faces)
    m.loft(iron,[ring(*p) for p in profile],closed=True)
    for j in range(24):
        m.surface[base+2*24+j]=alloy,True
        for row in (6,7,8):
            m.surface[base+row*24+j]=black,True
    m.box(glass,(x,7.24,123.18),(27.36,20.07,1.12),2.26,.51,5,front)
    # Vetro di riferimento serigrafato. Rettangoli di sicurezza, crocino
    # centrale, tacche di registro e cunei di risoluzione ai quattro angoli.
    c=123.18
    m.collar(screen,(x,6.64,c),(0,1,0),4.71,4.49,.18,48)
    m.collar(paper,(x,6.65,c),(0,1,0),2.06,1.88,.18,32)
    for sign in (-1,1):
        m.box(paper,(x+sign*3.48,6.61,c),(5.6,.24,.13))
        m.box(paper,(x,6.61,c+sign*3.48),(.13,.24,5.6))
        for other in (-1,1):
            m.box(screen,(x+sign*9.41,6.66,c+7.61*other),(4.16,.18,.19))
            m.box(screen,(x+sign*11.4,6.66,c+6.21*other),(.18,.18,2.66))
            for j in range(5):
                m.box(paper,(x+sign*(7.31+.53*j),6.64,c+other*4.29),
                      (.28,.22,3.61-j*.42))
        for i in range(9):
            m.box(paper,(x+sign*12.23,6.64,c+(i-4)*1.13),(.67,.19,.23))
    # Spina con collarino e cavo al punto di alimentazione vicino.
    for a,r in ((90.35,1.69),(108.35,1.37)):
        m.rod(iron,(a,26.06,98.68),(a,22.42,98.68),r,16)
        m.rod(black,(a,22.54,98.68),(a,20.21,98.68),r*.69,14)
    m.tube(black,[(u,v,h,.51) for u,v,h in
            ((90.35,21,98.68),(90.35,17,98.68),(91.41,13.73,97.72),
             (94.21,11.86,96.22),(98.46,11.91,94.21),(103.62,13,93.51),
             (106.69,13,93.51))],12)
    m.rod(alloy,(104.11,13,93.51),(106.11,13,93.51),1.09,18)
    m.tube(black,[(u,v,h,.48) for u,v,h in
            ((108.35,21,98.68),(108.35,19.2,98.68),(109.45,18.48,99.81),
             (111.98,18.44,100.08))],12)


def tensiometer(m):
    # Dinamometro fra i portabobina. La traversa prende appoggio dietro
    # i rinvii senza chiudere l'accesso al nastro teso a quota variabile.
    x,z=-97,121.52
    m.box(iron,(x,17.92,95.23),(18.93,8.52,2.77),1.69,.67,4)
    for sign in (-1,1):
        a=x+sign*7.52
        bolt(m,(a,17.92,96.56),up,.78)
        m.rod(alloy,(x+sign*5.34,17.91,96.22),(x+sign*5.34,17.91,108.7),1.26,20)
        m.rod(black,(x+sign*5.34,17.91,96.52),(x+sign*5.34,17.91,99.13),1.58,20)
        m.rod(brass,(x+sign*5.34,17.91,99.06),(x+sign*5.34,17.91,99.87),1.37,20)
        m.rod(iron,(x+sign*5.34,17.91,105.5),(x+sign*5.34,17.91,110.65),1.63,20)
    m.box(enamel,(x,15.52,119.82),(19.18,25.24,10.43),4.21,1.51,5,front)
    m.box(iron,(x,10.01,109.8),(15.37,3.54,2.61),.83,.41,4,front)
    for sign in (-1,1):
        bolt(m,(x+sign*6.92,8.75,109.8),out,.41)
    m.rod(black,(x,10.59,z),(x,9.23,z),8.94,48)
    m.collar(alloy,(x,8.43,z),out,8.63,7.77,1.82,48)
    m.collar(brass,(x,7.47,z),out,8.35,7.91,.37,48)
    m.collar(iron,(x,8.46,z),out,7.93,7.31,1.67,48)
    m.rod(paper,(x,9.31,z),(x,8.57,z),7.51,48)
    def dial(r,a,d):
        return x+r*cos(a),d,z+r*sin(a)
    for j in range(31):
        a=tau*(.6-j*.7/30)
        slot=iron if j<25 else red
        length=1.16 if j%5==0 else .69
        m.rod(slot,dial(6.88,a,8.54),dial(6.88-length,a,8.54),
              .144 if j%5==0 else .091,8)
        if j%5==0:
            m.rod(slot,dial(5.04,a,8.59),dial(5.04,a,8.39),.26,10)
    m.rod(iron,(x,8.64,z),(x,7.67,z),1.07,24)
    m.rod(brass,(x,7.77,z),(x,7.44,z),.73,20)
    m.tube(black,[(*dial(r,1.958,8.09),w) for r,w in
                  ((-2.31,.27),(-1.86,.41),(-1.21,.19),(.99,.23),(6.49,.117))],9)
    m.rod(red,dial(3.21,1.958,8.02),dial(6.11,1.958,8.02),.135,8)
    m.box(iron,(x,8.56,z-3.41),(6.76,1.86,.41),.69,.17,3,front)
    for i in range(4):
        m.box(enamel,(x+1.48*(i-1.5),8.29,z-3.41),(1.24,1.47,.24),.22,.09,2,front)
        m.box(paper,(x+1.48*(i-1.5),8.13,z-3.41),(.31,.91,.17))
    # Il registro del punto zero è protetto da una coppetta in bachelite.
    m.rod(iron,(x,15.42,132.13),(x,15.42,133.7),3.49,26)
    m.rod(brass,(x,15.42,133.64),(x,15.42,134.37),2.59,24)
    m.rod(black,(x,15.42,134.24),(x,15.42,136.41),2.82,26)
    for j in range(16):
        a=tau*j/16
        u,v=x+2.78*cos(a),15.42+2.78*sin(a)
        m.rod(iron,(u,v,134.56),(u,v,136.06),.17,8)
    bolt(m,(x,15.42,136.41),up,.74)
    # Foderi del freno e tirante obliquo di trasmissione al comparatore.
    m.rod(iron,(x,17.97,98.33),(x,17.97,107.36),.59,14)
    m.tube(brass,[(x+1.24*cos(a),17.97+1.24*sin(a),97.12+.071*a,.167)
                  for i in range(176) for a in (i*tau/10,)],7)
    for sign in (-1,1):
        p=x+sign*6.0
        m.rod(alloy,(p,12.37,102.17),(x+sign*3.84,16.22,106.98),.43,12)
        m.rod(iron,(p,12.21,100.96),(p,13.43,100.96),1.87,18)
        bolt(m,(p,13.38,100.96),(0,1,0),.88)


def shears(m):
    # Forbici da negativo con due occhielli sagomati e lame a bisello.
    # Sono appoggiate tra la scheda di lavorazione e il visore retroilluminato.
    x,y=-46.85,-23.32
    for sign in (-1,1):
        a=-.21+sign*.16
        z=90.57+sign*.142
        def at(u,v,d):
            return x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),z+d
        blade=[(-9.83,.53,.74),(-7.31,.61,.8),(-4.38,.26,.56),
               (-2.32,0,.68),(-1.02,0,1.12),(0,0,1.36),
               (1.16,-.44,.85),(6.11,-.36,.63),(10.47,-.22,.42),(12.48,-.08,.14)]
        rings=[]
        for u,off,w in blade:
            ring=[at(u,sign*off+w*k,h) for k,h in
                  ((-.96,-.124),(.59,-.124),(1,-.027),(.55,.126),(-.91,.126),(-1,.03))]
            rings.append(ring)
        m.loft(alloy,rings,False)
        # Occhielli ellittici d'acciaio con guaina sfilabile.
        for mat,rx,ry,r,depth in ((iron,3.79,2.41,.4,.32),
                                   (enamel,3.49,2.11,.38,.42)):
            sections=[]
            for j in range(32):
                phi=tau*j/32
                sections.append([at(-10.49+(rx+b*r)*cos(phi),-sign*1.41+(ry+b*r)*sin(phi),k*depth)
                                 for b,k in ((1,0),(.72,-.72),(0,-1),(-.79,-.67),
                                             (-1,0),(-.76,.76),(0,1),(.72,.72))])
            m.loft(mat,sections,closed=True)
    m.rod(iron,(x,y,90.13),(x,y,90.89),.87,18)
    m.rod(brass,(x,y,90.83),(x,y,91.08),.67,18)
    m.box(black,(x,y,91.07),(.21,.98,.14),.09,0,2,(0,0,-33))

    # Pennello da pulizia e soffietto in gomma. Il beccuccio è rivolto
    # verso lo sfrido, con le setole lontane dall'emulsione.
    path=[(34.84,1.05),(35.61,1.82),(36.97,2.06),(44.57,1.46),(51.33,.81)]
    m.tube(oak,[(u,-26.44,92.06,r) for u,r in path],18)
    m.tube(brass,[(u,-26.44,91.97,r) for u,r in
                  ((48.9,1.03),(49.18,1.28),(52.6,1.28),(53.15,1.21))],20)
    for i in range(14):
        a=tau*i/14
        u,v=cos(a),sin(a)
        m.tube(walnut if i%4 else iron,[(52.93,-26.44+.76*u,91.97+.76*v,.27),
               (55.18,-26.44+1.13*u,91.89+1.08*v,.35),
               (58.21+.53*sin(3*a),-26.44+1.46*u,91.87+1.22*v,.32)],8)
    m.tube(black,[(u,-27.09,93.61,r) for u,r in
                  ((72,1.43),(72.3,1.84),(73.34,2.66),(75.63,3.11),(78.91,3.14),
                   (81.44,2.77),(83.28,1.86),(83.98,1.34))],24)
    m.rod(brass,(83.71,-27.09,93.61),(85.46,-27.09,93.61),1.52,18)
    m.tube(iron,[(85.3,-27.09,93.61,1.18),(90.03,-27.09,93.61,.62),
                 (95.82,-27.09,93.61,.43)],14)
    for j in range(4):
        m.collar(iron,(74.56+1.71*j,-27.09,93.61),right,
                 3.21 if j in (1,2) else 3.03,2.64,.52,24)


def fittings(m):
    # Portalampada con collarino ventilato, interruttore a bilanciere e
    # compensatore del braccio. Il montante lascia libera la molla a vista.
    x,y=8,-5
    m.collar(black,(x,y,144.51),up,5.27,4.14,.79,32)
    for i in range(16):
        a=tau*i/16
        u,v=cos(a),sin(a)
        m.rod(iron,(x+4.46*u,y+4.46*v,144.67),(x+6.85*u,y+6.85*v,142.91),.22,8)
    for z,r in ((136.61,13.43),(139.54,11.38)):
        m.collar(iron,(x,y,z),up,r+.19,r-.34,.38,48)
    m.box(iron,(34,9.37,92.1),(5.84,3.54,1.71),1.23,.56,4)
    m.box(enamel,(34,9.37,93.04),(4.83,2.38,1.21),.88,.41,3,(0,11,0))
    m.box(red,(32.74,9.37,93.88),(.58,1.38,.22),.21,0,2,(0,11,0))
    for j in range(12):
        a=j*tau/12
        if sin(a)<-.58 or sin(a)>.58:
            continue
        bolt(m,(34+6.38*cos(a),15+6.38*sin(a),92.01),up,.48)
    for u,v,h in ((34,15,101),(50,15,140),(8,-5,151)):
        m.collar(alloy,(u,v-3.13,h),out,3.21,2.65,.42,26)
        m.collar(black,(u,v-3.86,h),out,2.31,1.58,.27,20)
    # Protezione del film. Nelle gole sono leggibili i singoli giri
    # dal lato interno della guancia di carico.
    for cx,r in ((-130,17.48),(-64,8.48)):
        m.collar(alloy,(cx,2.63,118.64),out,21.78,21.42,.51,56)
        for k in range(6):
            a=(-.24 if cx< -100 else .24)+tau*k/6
            u,v=cx+12.79*cos(a),118.64+12.79*sin(a)
            m.collar(iron,(u,2.51,v),out,5.62,5.39,.24,30)
        for b in range(3 if cx< -100 else 1):
            q=r-1.11-b*2.67
            m.collar(iron,(cx,3.53,118.64),out,q,q-.13,.19,48)
    # Frizione della manovella, ghiera assiale e due fermi del basamento.
    for h in (-4.17,-13.27):
        m.collar(brass,(-54.56,h,109.23),out,1.95 if h>-5 else 2.26,1.61,.58,22)
    for cx in (-150,-44):
        m.box(iron,(cx,-1.62,94.08),(10.05,5.54,.56),1.06,.22,3)
        m.box(black,(cx,-1.62,94.46),(8.64,4.19,.56),1.18,.21,3)
        for sign in (-1,1):
            u=cx+sign*2.01
            m.rod(alloy,(u,-1.62,94.67),(u,-1.62,95.24),1.64,18)
            m.rod(enamel if sign<0 else iron,(u,-1.62,95.18),(u,-1.62,95.76),1.36,18)
            m.box(paper if sign<0 else red,(u,-1.62,95.78),(1.19,.42,.18),.18,0,2)
    # Lente sopra il portanegativi e guida del coltello di taglio.
    for u in (76.39,87.61):
        m.collar(brass,(u,-.8,97.31),right,1.58,.91,1.68,22)
        m.rod(iron,(u,-.31,94.18),(u,-.31,96.27),1.14,16)
    m.collar(paint,(44,-15,92.17),up,4.61,3.89,.36,28)
    for j in range(3):
        a=tau*j/3
        u,v=44+3.26*cos(a),-15+3.26*sin(a)
        m.rod(brass,(u,v,95.76),(u,v,96.46),.71,12)
    # Piccola cerniera a molla sul portablocco.
    for u in (-92.61,-83.39):
        m.tube(brass,[(u+.057*a,-12.39+.61*cos(a),91.9+.61*sin(a),.12)
                     for j in range(33) for a in (j*tau/8,)],7)
        m.box(iron,(u+.68,-13.38,91.97),(1.86,1.61,.47),.44,.18,2)
    m.tube(iron,[(-91.94,-13.43,92.13,.19),(-91.71,-15.08,91.91,.19),
                 (-90.92,-15.66,91.71,.19),(-84.22,-15.66,91.71,.19),
                 (-83.18,-15.09,91.91,.19),(-82.64,-13.43,92.13,.19)],9)


def build(name):
    m = Model()
    stool(m)
    bench(m)
    rewinder(m)
    inspector(m)
    task_light(m)
    splicer(m)
    tools(m)
    records(m)
    finishing(m)
    woodwork(m)
    backrest(m)
    fittings(m)
    tensiometer(m)
    shears(m)
    viewer(m)
    return m.finish(name, 205000)


if __name__ == "__main__":
    export_static(__file__, build)
