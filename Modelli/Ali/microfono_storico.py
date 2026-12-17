"""Microfono a nastro su sospensione elastica. Quote in centimetri nella nicchia."""

from math import cos, sin, pi, tau, sqrt
from banco_film import BLACK, DARK, ENAMEL, GOLD, LACQUER, MESH, SILVER
from banco_film import cord, disc, plate, ring, screw, turn


# L'asse dei perni attraversa il centro dell'anello e della capsula.
_DEPTH = 15.3
_AXIS = 80.4


def _casting(m, mat, profile, sides=32, power=2):
    """Fusione a sezioni ellittiche o a rettangolo bombato. Quote (z, semilarghezza, semiprofondità)."""
    circle = []
    for j in range(sides):
        a = tau*j/sides
        c, s = cos(a), sin(a)
        r = (abs(c)**power + abs(s)**power)**(-1/power)
        circle.append((r*c, r*s))
    m.loft(mat, [[(w*x, -_DEPTH+d*y, z) for x, y in circle] for z, w, d in profile])


def _shaft(m, mat, x, d, z, direction, profile, n=16):
    """Tornitura lungo l'asse X. Il verso è quello in cui aumenta la quota assiale."""
    m.tube(mat, [(x+direction*u, -d, z, r) for u, r in profile], n)


def _fluted(m, mat, x, d, z, direction, radius, length, grooves):
    rings = []
    for u, inset in ((0, .22), (.26, 0), (length-.26, 0), (length, .22)):
        row = []
        for j in range(2*grooves):
            a = pi*j/grooves
            r = radius-inset-.23*(j%2)
            row.append((x+direction*u, -d+r*cos(a), z+direction*r*sin(a)))
        rings.append(row)
    m.loft(mat, rings, False)


def _base(m):
    # Pattino isolante, zoccolo pressofuso e collare svasato. Lo schiacciamento
    # sul retro lascia posto alla discesa del cavo senza alleggerire il piede.
    _casting(m, BLACK, [(0, 27.1, 11.6), (.37, 28.1, 12.4), (1.76, 28.1, 12.4)], 48)
    _casting(m, DARK, [(1.44, 27.9, 12.31), (1.89, 29.8, 13.31), (2.34, 30, 13.46),
                       (3.94, 30, 13.46), (4.39, 29.33, 13.22)], 48)
    _casting(m, SILVER, [(4.16, 29.58, 13.38), (4.56, 29.58, 13.38), (4.81, 29.24, 13.23)], 48)
    _casting(m, ENAMEL, [(4.71, 29.23, 13.19), (5.66, 29, 13.05), (7.47, 26.1, 12.08),
                         (8.76, 20.54, 10.74), (9.77, 12.26, 9.54), (10.13, 9.62, 9.11)], 48)
    for s in (-1, 1):
        for d in (11, 19.6):
            x = 20.24*s
            m.rod(DARK, (x, -d, 7.61), (x, -d, 8.67), 1.77, 14)
            m.rod(SILVER, (x, -d, 8.51), (x, -d, 9.11), 1.36, 8)
            m.box(BLACK, (x, -d, 9.13), (1.77, .23, .11), rotation=(0, 0, s*27))
    _casting(m, SILVER, [(9.9, 9.21, 8.82), (10.64, 9.27, 8.92), (11.54, 8.41, 8.41),
                         (12.07, 6.93, 6.93), (13.34, 5.76, 5.76), (14.83, 5.21, 5.21)])
    _casting(m, DARK, [(14.64, 5.47, 5.47), (15.74, 5.47, 5.47),
                       (16.26, 5.11, 5.11), (23.93, 5.11, 5.11)])
    _casting(m, SILVER, [(23, 4.26, 4.26), (29, 4.26, 4.26), (30.22, 6.2, 6.2),
                         (32.91, 6.2, 6.2), (33.43, 5.17, 5.17)])
    for h in (16.94, 22.68):
        m.collar(GOLD, (0, -_DEPTH, h), (0, 0, 1), 5.35, 4.99, .66, 24)
    _shaft(m, GOLD, 0, _DEPTH, 20, 1, [(4.41, 1.48), (7.6, 1.48)], 12)
    _fluted(m, BLACK, 7.35, _DEPTH, 20, 1, 2.73, 2.92, 18)
    _shaft(m, SILVER, 0, _DEPTH, 20, 1, [(10.2, 1.83), (10.76, 1.51)], 8)


def _strap(m, mat, radius, depth, width, thickness, closed=True, n=80):
    """Nastro piegato lungo un cerchio o il semicerchio inferiore della forcella."""
    a, b = width*.5, thickness*.5
    k = min(a*.46, b*.46, .71)
    outline = ((a, b-k), (a-k, b), (-a+k, b), (-a, b-k),
               (-a, -b+k), (-a+k, -b), (a-k, -b), (a, -b+k))
    rings = []
    for i in range(n if closed else n+1):
        t = i*tau/n if closed else pi+i*pi/n
        rings.append([((radius+u)*cos(t), -depth+v, _AXIS+(radius+u)*sin(t))
                      for u, v in outline])
    m.loft(mat, rings, closed=closed)


def _cradle(m):
    _strap(m, ENAMEL, 46.83, _DEPTH, 5.51, 9.26, False, 44)
    _strap(m, SILVER, 46.83, _DEPTH+4.44, 1.26, .97, False, 44)
    _strap(m, SILVER, 39.83, _DEPTH, 4.11, 7.22, True, 84)
    _strap(m, DARK, 39.83, _DEPTH+3.46, 1.83, .67, True, 84)
    # Le boccole sono coassiali con la culla. I dadi a corona si stringono
    # ai due lati della forcella metallica, trattenuta dalle rondelle in gomma.
    for s in (-1, 1):
        def axle(mat, profile, n=20):
            _shaft(m, mat, 0, _DEPTH, _AXIS, s, profile, n)
        axle(DARK, [(40.64, 3.37), (47, 3.37)])
        axle(GOLD, [(41.51, 4.34), (42.12, 4.83), (43, 4.83), (43.36, 4.44)])
        axle(BLACK, [(43.24, 4.33), (44.41, 4.33)])
        axle(ENAMEL, [(44.16, 5.42), (44.74, 5.83), (49.41, 5.83), (49.81, 5.33)])
        axle(SILVER, [(49.66, 5.26), (50.47, 5.26), (50.72, 4.51)])
        _fluted(m, DARK, 50.63*s, _DEPTH, _AXIS, s, 5.14, 3.18, 22)
        axle(SILVER, [(53.73, 3.88), (54.52, 3.31), (54.75, 2.61)])
        axle(GOLD, [(54.68, 2.39), (55.66, 2.39)], 6)
        disc(m, DARK, s*46.93, 20.33, _AXIS, 2.58, 1.08, 20)
        screw(m, s*46.93, 21.43, _AXIS, 1.42, 44*s)
        for t in (33, 89, 147):
            a = pi*t/180
            screw(m, 39.83*cos(a), 19.06, _AXIS+s*39.83*sin(a), .82, t)


def _spring(m, x0, z0, x1, z1):
    """Molla in trazione con due occhielli, agganciata ai perni di fissaggio."""
    length = sqrt((x1-x0)**2+(z1-z0)**2)
    dx, dz = (x1-x0)/length, (z1-z0)/length
    d = _DEPTH+1.11

    def point(u, v, w):
        return x0+dx*u-dz*v, -d+w, z0+dz*u+dx*v

    path = []
    for j in range(10):
        t = pi+j*pi/9
        path.append(point(.74*cos(t), .74*sin(t), 0))
    path += [point(1.61, .26, 0)]
    count = 6 if length>14 else 4
    for i in range(10*count+1):
        phase = i*tau/10
        path.append(point(2.36+(length-4.72)*i/(10*count), 1.05*cos(phase), 1.05*sin(phase)))
    path.append(point(length-1.61, .26, 0))
    for j in range(10):
        t = pi-j*pi/9
        path.append(point(length+.74*cos(t), .74*sin(t), 0))
    m.tube(SILVER, [(*p, .246) for p in path], 6)
    for u in (0, length):
        x, _, z = point(u, 0, 0)
        disc(m, GOLD, x, d-1.39, z, .61, 2.24, 10)
        disc(m, DARK, x, d+.49, z, 1, .53, 12)


def _mounts(m):
    # Due sospensioni diagonali e due laterali per ogni lato. Gli appigli
    # arrivano all'interno del cerchio e non ne interrompono il profilo.
    for s in (-1, 1):
        for x, h, angle in ((16.31, 22.61, 55), (19.92, 4.66, 17),
                            (19.92, -4.66, -17), (16.31, -22.61, -55)):
            t = angle*pi/180
            x0, z0 = s*x, _AXIS+h
            x1, z1 = s*36.46*cos(t), _AXIS+36.46*sin(t)
            p, q = (x1-x0)*.32, (z1-z0)*.32
            m.rod(DARK, (x0-p, -_DEPTH, z0-q), (x0, -_DEPTH, z0), 1.66, 10)
            m.rod(DARK, (x1, -_DEPTH, z1), (x1+s*2.9*cos(t), -_DEPTH, z1+2.9*sin(t)), 1.61, 10)
            _spring(m, x0, z0, x1, z1)

def _grille(m):
    # La reticella nera si vede fra le lamelle. La bocca rettangolare si
    # chiude in una calotta continua, compresa la faccia rivolta al fondale.
    _casting(m, MESH, [(70, 16.58, 10.77), (72, 17.36, 11.31),
                       (96, 17.36, 11.31), (99, 17, 11.03), (102, 15.92, 10.19),
                       (104, 14.49, 9.11), (106, 11.52, 7.18), (107.56, 7.69, 4.77),
                       (108, 4.56, 2.92)], 40, 3.2)
    # Fine trama metallica tesa in verticale dietro le aperture del pettine.
    for j in range(-13, 14):
        x = j*1.17
        row = []
        for z, w, d in ((72, 17.36, 11.31), (96, 17.36, 11.31), (99, 17, 11.03),
                        (102, 15.92, 10.19), (104, 14.49, 9.11), (106, 11.52, 7.18)):
            if abs(x) < w:
                row.append((x, -_DEPTH-d*(1-abs(x/w)**3.2)**(1/3.2), z, .118))
        m.tube(DARK, row, 5)
    # Ciascuna lamella è una fascia cava, raccordata ai due spigoli esterni.
    count = 36
    for z, a, b in ((73, 18.51, 12.59), (75.81, 18.51, 12.59), (78.62, 18.51, 12.59),
                    (81.43, 18.51, 12.59), (84.24, 18.51, 12.59), (87.05, 18.51, 12.59),
                    (89.86, 18.51, 12.59), (92.67, 18.51, 12.59), (95.48, 18.51, 12.59),
                    (98.29, 18.21, 12.36), (101.1, 17.36, 11.68), (103.91, 15.56, 10.41)):
        sections = []
        for h, inset in ((-.62, .28), (-.36, 0), (.36, 0), (.62, .28), (.58, 2.16), (-.58, 2.16)):
            ring_points = []
            for j in range(count):
                t = tau*j/count
                c, s = cos(t), sin(t)
                r = (abs(c)**3.2+abs(s)**3.2)**(-1/3.2)
                ring_points.append(((a-inset)*r*c, -_DEPTH+(b-inset)*r*s, z+h))
            sections.append(ring_points)
        m.loft(SILVER, sections, closed=True)
    # Nervatura centrale, calotta e montanti di protezione laterali.
    for s in (-1, 1):
        m.loft(SILVER, [[(x*s+1.14*cos(t), -_DEPTH+2.42*sin(t), z)
                         for t in (tau*j/10 for j in range(10))]
                        for z, x in ((70, 17.56), (96, 17.56), (99, 17.21),
                                     (102, 16.17), (104.5, 14.33), (106, 12.11))])
    _casting(m, SILVER, [(105.81, 12.83, 8.44), (107, 11.29, 7.14),
                         (108.21, 8.06, 5.41), (108.92, 4.11, 3.14)], 32, 3.2)
    m.loft(SILVER, [[(w*cos(t), -_DEPTH-d+1.34*sin(t), z)
                     for t in (tau*j/12 for j in range(12))]
                    for z, d, w in ((70.59, 12.2, 2.68), (74, 12.34, 2.22), (96, 12.34, 2.22),
                                    (99, 12.13, 2.33), (102, 11.43, 2.41), (105, 9.44, 2.7),
                                    (107, 6.87, 2.91), (108.23, 3.41, 3.24))])
    plate(m, DARK, 0, 28.88, 85.51, 1.36, 21, .53, .59, .19, 4)
    for z in (77, 94):
        screw(m, 0, 29.12, z, .53, 49)


def _transformer(m):
    # Schermatura del trasformatore, fascette e viti di manutenzione.
    _casting(m, DARK, [(51.97, 8.61, 6.61), (52.54, 11.64, 7.84),
                       (54.19, 14.19, 9.32), (55.45, 15.84, 10.41)], 32, 3.2)
    _casting(m, ENAMEL, [(55.23, 15.86, 10.42), (56.13, 16.64, 10.84),
                         (65.41, 17.54, 11.46), (71.62, 17.69, 11.56)], 36, 3.2)
    _casting(m, SILVER, [(54.71, 15.37, 10.24), (55.61, 16.56, 10.91),
                         (56.34, 16.84, 11.19)], 32, 3.2)
    _casting(m, DARK, [(69.46, 17.76, 11.64), (69.91, 18.41, 12.13),
                       (71.64, 18.49, 12.13), (72.15, 17.47, 11.51)], 36, 3.2)
    _casting(m, GOLD, [(70.43, 18.61, 12.31), (70.93, 18.61, 12.31)], 36, 3.2)
    for s in (-1, 1):
        for k in range(3):
            z = 59.72+k*2.88
            x = s*(10.44+.29*k)
            plate(m, BLACK, x, 25.31+.17*k, z, 5.71+.31*k, 1.24, 1.12, .61, .22, 4)
        screw(m, s*7, 26.33, 57.96, .64, s*44)
        screw(m, s*7, 26.67, 67.87, .64, s*33)
    # Marchio in rilievo senza caratteri stampati. Castone a tre griffe e smalto rosso.
    turn(m, SILVER, 0, 63.18, [(26.06, 5.44), (27.14, 5.72), (27.84, 5.39)], 28)
    disc(m, BLACK, 0, 27.72, 63.18, 4.97, .44, 28)
    ring(m, GOLD, 0, 28.14, 63.18, 4.43, 3.69, .79, 24)
    turn(m, LACQUER, 0, 63.18, [(28.03, 3.71), (28.91, 3.66),
                                (29.66, 3.16), (30.26, 2.41), (30.47, 1.47)], 24)
    for a in (pi*.5, pi*7/6, pi*11/6):
        m.rod(GOLD, (4.11*cos(a), -28.15, 63.18+4.11*sin(a)),
              (3.4*cos(a), -29.49, 63.18+3.4*sin(a)), .44, 8)


def _lead(m):
    # Il cavo esce dal corpo verso il fondo, passa dietro l'anello e va
    # al ripiano. Una sola curva, senza tratti rigidi dentro le molle.
    _casting(m, SILVER, [(48.81, 4.31, 4.31), (49.43, 4.58, 4.58),
                         (51.41, 4.58, 4.58), (52.24, 5.47, 5.47)], 12)
    _casting(m, DARK, [(44.76, 2.22, 2.22), (45.67, 2.71, 2.71),
                       (47.96, 2.71, 2.71), (49, 3.54, 3.54)], 16)
    m.collar(GOLD, (0, -_DEPTH, 47.76), (0, 0, 1), 2.94, 2.59, .73, 16)
    cord(m, BLACK, 1.03,
         [(0, -15.3, 45.61), (.34, -14.41, 43.86), (1.66, -10.87, 43.33),
          (4.41, -7.43, 40.14), (9.67, -6.79, 33.42), (15.24, -6.24, 23.54),
          (18.12, -5.36, 14.73), (23.93, -5.46, 7.56), (32.11, -6.32, 2.86),
          (42.68, -7.64, 1.14), (54.33, -10.18, 1.24), (59.62, -16.41, 1.51),
          (58.61, -22.66, 2.18), (54.54, -27, 2.54), (48.31, -28.43, 2.73),
          (44.82, -28.54, 2.73)], 9)
    # Presa libera con bussola zigrinata, fermacavo e tre contatti arretrati.
    def shell(mat, profile, n=16):
        _shaft(m, mat, 46, 28.54, 2.73, -1, profile, n)
    shell(BLACK, [(0, 1.21), (3.22, 1.72), (6.14, 1.87), (7.66, 2.24)])
    for i in range(4):
        r = 1.64+.16*i
        shell(DARK, [(1.74+i*1.17, r), (2.37+i*1.17, r)], 12)
    shell(SILVER, [(7.42, 2.38), (8.14, 2.69), (8.81, 2.69), (9.13, 2.39),
                   (12.52, 2.39), (12.88, 2.69), (16.71, 2.69), (17.18, 2.41)])
    _fluted(m, DARK, 37, 28.54, 2.73, -1, 2.73, 3.71, 18)
    shell(BLACK, [(17, 2.29), (18.64, 2.29)])
    m.collar(SILVER, (26.96, -28.54, 2.73), (1, 0, 0), 2.73, 2.19, 4.11, 20)
    for a in (0, tau/3, 2*tau/3):
        _shaft(m, GOLD, 27.47, 28.54+1.17*cos(a), 2.73+1.17*sin(a),
               -1, [(0, .29), (1.97, .29), (2.24, .16)], 8)


def exhibit(m):
    """Gruppo completo per la nicchia con origine sul piano d'appoggio."""
    _base(m)
    _cradle(m)
    _mounts(m)
    _grille(m)
    _transformer(m)
    _lead(m)
