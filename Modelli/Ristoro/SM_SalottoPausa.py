"""Pausa. Tavolo a ciottolo, una nuova stesura e la colazione per due."""
import sys
from math import cos, sin, tau, pi, exp, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comune import Model, export_static
from loose import mark
import SM_BarDolci as bakery
from salotto import NUT, WOOD, DARK, BRASS, HONEY, BONE, GLAZE, BLACK
from salotto import leg, turn, wire, piping, rotate

CREAM, RED, STEEL, POLLEN, GREEN = 'MI_Ceramica', 'MI_InOnda', 'MI_Alluminio', 'MI_Miele', 'MI_Foglia'
COFFEE = 'MI_Suola'
TOP = 40


def frame(m):
    def pebble(slot, profile):
        rows = []
        for z, k in profile:
            line = []
            for j in range(104):
                a = tau*j/104
                line.append((k*75*(cos(a)+.11*sin(2*a)), k*44*(sin(a)+.17*cos(2*a)+.04), z))
            rows.append(line)
        m.loft(slot, rows)
    # Piano di rovere col bordo in massello di noce. Lo spessore si
    # assottiglia verso l'esterno. Il ripiano basso segue la stessa dima.
    pebble(NUT, [(35.2, .898), (35.83, .933), (37.29, .989),
                 (37.94, 1), (38.72, .999), (39.14, .994)])
    pebble(WOOD, [(39.11, .994), (39.49, .99), (39.91, .978), (TOP, .971)])
    pebble(BRASS, [(38.05, 1.001), (38.47, 1.001)])
    pebble(NUT, [(12.41, .639), (13.51, .702), (14.63, .723), (15.24, .717)])
    pebble(WOOD, [(15.19, .719), (15.54, .71)])
    for x, y in ((-53, 14), (53, 14), (0, -38)):
        leg(m, x, y, -x*.23, -y*.24, 35.77, 4.81)
        m.tube(BRASS, [(x*.914, y*.91, 13.11, 3.91), (x*.899, y*.89, 15.71, 4.11)], 20)
        m.tube(NUT, [(x*.8, y*.75, 31.71, 4.31), (x*.78, y*.74, 34, 7.31),
                     (x*.78, y*.74, 35.51, 7.63)], 24)
    # Affiancati e a filo del ripiano, per poter puntare entrambe le coste.
    for mat, yaw, x in ((GLAZE, -2, -13), (RED, 2, 13)):
        start = len(m.vertices)
        m.box(BONE, (.61, 0, 1.66), (21.71, 30, 2.98), .32)
        for z in (.12, 3.21):
            m.box(mat, (0, 0, z), (23, 31, .24), .47, .08)
        m.box(mat, (-11.24, 0, 1.65), (.69, 31, 3.31), .32, .21)
        rotate(m, start, x, 16, 15.54, yaw)
        mark(m, start, 'il raccoglitore', 'Paper', .65, 'hull', pull=(0, -42, 0))


def service(m, x, y, yaw, mat, level):
    start = len(m.vertices)
    turn(m, CREAM, 0, 0, [(0, 3.61), (.19, 3.84), (.37, 5.26),
                          (.98, 7.91), (1.24, 8.04), (1.33, 7.84),
                          (.93, 5.71), (.74, 4.68), (.63, 3.31)], 48)
    turn(m, mat, 0, 0, [(1.26, 7.89), (1.34, 7.86), (1.32, 7.61), (1.21, 7.54)], 48, True)
    cup = len(m.vertices)
    turn(m, mat, 0, 0, [(.63, 2.54), (.87, 2.64), (1.24, 2.49), (1.73, 2.59),
                        (2.36, 3.29), (3.04, 3.66), (5.86, 4.04), (6.3, 4.06),
                        (6.49, 3.93), (6.47, 3.77), (5.94, 3.66), (1.71, 2.11)], 48)
    turn(m, CREAM, 0, 0, [(1.66, 2.24), (5.93, 3.81), (6.41, 3.98),
                          (6.54, 3.92), (6.54, 3.74), (6.43, 3.61), (5.41, 3.44),
                          (2.17, 2.03), (1.93, 1.54)], 40)
    # Il caffè corto ha un velo nocciola frastagliato, il cappuccino
    # un menisco spesso e una rosetta ricavata con le passate di latte.
    q = 2.04+.43*(level-2.17)
    turn(m, COFFEE, 0, 0, [(2.11, 2.04), (level-.14, q+.14),
                           (level-.03, q+.04), (level, q-.16)], 48)
    rows = []
    for r, dz, wobble in ((q+.11, -.13, 0), (q, .091, 0), (q-.36, .061, 1),
                           (q-.53, -.036, 1)):
        line = []
        for j in range(64):
            t = tau*j/64
            d = r+wobble*(.19*sin(t*4+.4)+.093*sin(t*9))
            line.append((d*cos(t), d*sin(t), level+dz))
        rows.append(line)
    m.loft(bakery.CRUMB, rows, closed=True)
    for k in range(22):
        a = k*.21+.047*cos(k*3)
        r = q-.34-.17*cos(a*7)
        s = .119+.071*sin(k*4)
        turn(m, COFFEE if k%4 else bakery.CREAM, r*cos(a), r*sin(a),
             [(level-.017, s), (level+.086, .93*s), (level+.119, .67*s)], 9)
    if mat==GLAZE:
        for i in range(6):
            for side in (-1, 1):
                line = []
                for j in range(19):
                    t = j/18
                    a = side*(.011+(2.31-.23*i)*sin(.61*pi*t))
                    b = 1.07-.596*i+1.11*sin(t*1.49)
                    line.append((a, b, level+.031, .049+(.29-.024*i)*sin(t*pi)**.77))
                m.tube(bakery.CREAM, line, 9)
        m.tube(bakery.CREAM, [(0, 2.64, level+.031, .061), (0, 1.01, level+.047, .16),
                              (0, -1.91, level+.071, .14), (0, -2.81, level+.049, .041)], 9)
        for i in range(16):
            bakery.morsel(m, bakery.COCOA, 1.69+.67*sin(i*3.4), -1.29+.79*cos(i*1.27),
                          level+.061, .07+.029*sin(i*.81), i*.71)
    m.tube(mat, [(3.71, 0, 5.83, .61), (4.81, 0, 5.93, .57), (5.44, 0, 5.86, .51),
                 (5.94, 0, 5.41, .48), (6.14, 0, 4.83, .48), (6, 0, 4.17, .46),
                 (5.64, 0, 3.67, .44), (4.91, 0, 3.31, .49), (3.34, 0, 2.79, .64)], 12)
    # Il cucchiaino si appoggia sul bordo del piattino.
    spoon = len(m.vertices)
    m.loft(STEEL, [[(-3.11+1.79*f*cos(tau*j/24), -5.33+1.21*f*sin(tau*j/24), z)
                    for j in range(24)]
                   for z, f in ((1.04, .26), (1.19, .67), (1.51, 1), (1.64, .97),
                                (1.31, .61), (1.14, .17))])
    m.tube(STEEL, [(-1.81, -5.33, 1.46, .22), (2.16, -5.33, 1.49, .19),
                   (5.46, -5.33, 1.61, .27), (7.41, -5.33, 1.66, .32),
                   (7.93, -5.33, 1.64, .27)], 10)
    end = len(m.vertices)
    if mat==GLAZE:
        almond_biscuit(m)
        for p in m.vertices[start:]:
            p.x *= 1.31
            p.y *= 1.31
            p.z *= 1.16
    rotate(m, start, x, y, TOP, yaw)
    mark(m, start, 'il piattino', 'Ceramic', .169, 'plate', end=cup,
         surface=TOP+.63*(1.16 if mat==GLAZE else 1))
    mark(m, cup, 'il cappuccino' if mat==GLAZE else 'il caffè', 'Ceramic',
         .348 if mat==GLAZE else .177, 'hull', end=spoon)
    mark(m, spoon, 'il cucchiaino', 'Metal', .027, 'hull', end=end)
    if mat==GLAZE:
        mark(m, end, 'il cantuccio al cioccolato', 'Biscuit', .022, 'hull')
    if mat == RED:
        # Zolletta di canna appoggiata sul lato libero del piattino.
        start = len(m.vertices)
        m.box(bakery.CRUMB, (0, 0, .74), (1.63, 1.67, 1.53), .26, .21, 3)
        for i in range(24):
            u, v = .66*sin(i*.88), .69*cos(i*2.39)
            bakery.morsel(m, bakery.ICING if i%7==0 else bakery.CRUMB, u, v, 1.51,
                          .114+.068*sin(i), .91*i, .83)
        a = yaw*pi/180
        rotate(m, start, x-5.67*sin(a), y+5.67*cos(a), TOP+1.01, yaw-13)
        mark(m, start, 'la zolletta', 'Food', .006, 'box')


def almond_biscuit(m):
    # Cantuccio spezzato. Una sola estremità è immersa nel fondente,
    # le mandorle compaiono anche sulla sezione in vista.
    start = len(m.vertices)
    line = []
    for u, f in ((-2.81, .79), (-2.67, .93), (-2.11, 1.02), (-1.71, .97),
                 (-1.17, 1), (-.41, 1.04), (.21, .97), (1.26, 1), (1.79, 1.03),
                 (2.31, 1.07), (2.74, .94)):
        row = []
        for j in range(16):
            a = tau*j/16
            c, s = cos(a), sin(a)
            h = max(0., .41+.86*s)
            row.append((u+.13*cos(a*7+u), f*c*1.14, h+.16*h*f+.11*c+.074*sin(4*a+u)))
        line.append(row)
    first = len(m.faces)
    m.loft(bakery.CRUMB, line)
    for i in range(len(line)-1):
        for j in range(16):
            mat = bakery.CRUMB if 2<=j<=5 else bakery.PASTRY
            if i>=7 or i==6 and j%5==1:
                mat = bakery.GANACHE
            m.surface[first+16*i+j] = (mat, True)
    m.surface[-1] = (bakery.GANACHE, False)
    for i in range(7):
        x, y = -2.29+.48*i, .43*cos(i*3.71)
        m.tube(bakery.CREAM, [(x-.31, y-.11, 1.21, .093), (x, y, 1.41, .18),
                              (x+.27, y+.14, 1.33, .13)], 7)
    for i in range(15):
        bakery.morsel(m, bakery.PASTRY, 1.46+1.13*sin(i*1.79), .79*cos(3*i),
                      1.48-.24*abs(cos(3*i)), .096, i*.7)
    rotate(m, start, x=-.66, y=5.86, z=1.02, angle=7)


def split_pastry(m):
    # Il cornetto è stato diviso in due per assaggiarlo. Le due superfici
    # di taglio sono inclinate verso chi si avvicina al tavolino.
    count = 32
    cut = -.061

    def point(side, t, a, scale):
        # Al taglio la sezione è piana. Altrove le spire si arrotolano
        # obliquamente sul dorso e si stringono sotto l'impasto.
        t += .061*sin(2.44*t+a)*(1-t*t)*sin((t-cut)*3.11)
        h = 1-abs(t)**1.39
        f = t*(1.37+.117*t*t)
        r = (h*3.48+.34)*scale
        r *= 1+.031*sin(4*a+2*t)+.024*cos(3*a-t*8)+.043*sin(8*t-.41)
        q = r*cos(a)
        u = 8.31*sin(f)-q*sin(f)
        v = 3.17-(8.31-q)*cos(f)
        underside = .29+2.99*h+.89*r*sin(a)
        z = .861+.5*(underside+sqrt(underside**2+.005))+.93*t**4
        if side < 0:
            return u-1.97, v+2.24, z
        return u+1.23, v-.94, z

    for side, breaks in ((-1, (-1, -.901, -.763, -.57, -.31, cut)),
                         (1, (cut, .184, .389, .584, .746, .904, 1))):
        if side > 0:
            right = len(m.vertices)
        forms = []
        colors = []
        for k, (p, q) in enumerate(zip(breaks, breaks[1:])):
            for j, (f, r) in enumerate(((0, .856), (.061, .963), (.11, .937), (.16, 1.036),
                                         (.39, 1.071), (.67, 1.093), (.91, 1.044), (.96, .976))):
                t = p+(q-p)*f
                if k==0 and j==0 and side>0:
                    r = .989
                forms.append([point(side, t, tau*i/count, r) for i in range(count)])
                colors.append(bakery.CRUMB if j in (0, 1, 7) else bakery.PASTRY)
        forms.append([point(side, breaks[-1], tau*i/count,
                            .997 if side<0 else .86) for i in range(count)])
        start = len(m.faces)
        m.loft(bakery.CRUMB, forms)
        for k, slot in enumerate(colors):
            for j in range(count):
                m.surface[start+count*k+j] = (slot, True)
        # Foglie sottilissime di pasta e granella sulle creste.
        for k in range(1, len(breaks)-1):
            for j, slot in ((1, bakery.PASTRY), (3, bakery.CRUMB)):
                wire(m, slot, forms[8*k+j][:count//2+2], .072, 5)
        for k in range(42):
            row = forms[(k*7+1)%(len(forms)-1)]
            i = round(count*(.25+.167*sin(k*2.39)))
            x, y, z = row[i]
            bakery.morsel(m, bakery.ICING, x, y, z+.047, .134+.061*cos(k*8), k*.71, .76)

        # Lamina di confettura visibile nel taglio della sfoglia.
        spiral = []
        for j in range(61):
            angle = tau*j/30
            radius = .14+.58*j/60
            u, v, w = point(side, cut, angle, radius)
            spiral.append((u-side*.046, v, w, .083+.027*sin(j*.47)))
        m.tube(bakery.PASTRY, spiral, 6)
        center = point(side, cut, 0, .0)
        x, y, z = center
        m.tube(bakery.JAM, [(x+side*.41, y, z, .71),
                             (x-side*.19, y, z, 1.11),
                             (x-side*.46, y, z-.12, .91),
                             (x-side*.57, y, z-.22, .61)], 18)
        if side<0:
            m.tube(bakery.JAM, [(x+.31, y, z-.51, .41), (x+.27, y+.14, z-1.17, .27),
                                  (x+.19, y+.36, z-2.11, .16), (x+.26, y+.41, z-2.31, .19)], 9)
            turn(m, bakery.JAM, x+.71, y+.48, [(.87, .84), (.97, .81), (1.01, .51)], 14)
    return right


def pastry(m):
    start = len(m.vertices)
    turn(m, GLAZE, 0, 0, [(0, 6), (.39, 6.24), (1.36, 13.41), (1.71, 13.91),
                           (1.86, 13.77), (1.74, 13.23), (.91, 10.77), (.87, 9.91)], 72)
    turn(m, CREAM, 0, 0, [(1.73, 13.91), (1.88, 13.81), (1.88, 13.49),
                           (1.72, 13.31)], 72, True)
    left = len(m.vertices)
    right = split_pastry(m)
    # Frutta fresca nella mezzaluna, menta e briciole sulla ceramica.
    berries = []
    for x, y, z, size, phase, sliced in ((-3.11, 5.24, 1.10, 1.39, 2.43, True),
                                         (1.41, 4.77, 1.08, 1.26, 2.94, False)):
        berries.append((len(m.vertices), 'la mezza fragola' if sliced else 'la fragola',
                        .011 if sliced else .021))
        bakery.strawberry(m, x, y, z, size, phase, sliced)
    for x, y, size in ((-.78, 7.82, 1.11), (3.99, 7.09, .97), (4.71, 4.03, .93)):
        berries.append((len(m.vertices), 'il mirtillo', .004))
        bakery.blueberry(m, x, y, .87+.09*size, size)
    garnish = len(m.vertices)
    bakery.leaf(m, .31, 4.11, 1, -1.11, 1.34)
    bakery.leaf(m, 2.41, 6.11, 1.03, .94, 1.31)
    for i in range(38):
        x, y = 6.33+2.07*sin(i*1.04), 5.43+2.84*cos(i*2.91)
        h = .87+max(0, sqrt(x*x+y*y)-9.91)*.16
        slot = (bakery.PASTRY, bakery.CRUMB, bakery.ICING)[i%3]
        bakery.morsel(m, slot, x, y, h+.036, .17+.12*cos(i*2.97), .68*i)
    rotate(m, start, -44, -3.51, TOP, 24)
    # Le briciole e la menta rimangono nel piatto, la frutta si prende singolarmente.
    mark(m, start, 'il piatto da dolce', 'Ceramic', .42, 'plate',
         end=left, group='dolce', surface=TOP+.87)
    mark(m, garnish, 'il piatto da dolce', 'Ceramic', .42, 'plate',
         group='dolce', surface=TOP+.87)
    mark(m, left, 'il mezzo cornetto', 'Food', .042, 'hull', end=right)
    mark(m, right, 'il mezzo cornetto', 'Food', .039, 'hull', end=berries[0][0])
    for index, (first, label, mass) in enumerate(berries):
        end = berries[index+1][0] if index+1<len(berries) else garnish
        mark(m, first, label, 'Food', mass, 'ellipsoid', end=end)


def reading(m):
    # Quaderno di lavorazione aperto. Le pagine sono accoppiate in segnature,
    # con curvatura attorno al dorso e segnalibro di tessuto rosso.
    start = len(m.vertices)
    m.box(GLAZE, (0, 0, .24), (35.61, 24.62, .48), .54, .17)
    m.box(RED, (-11.91, -12.61, .47), (1.84, 9.91, .21), .46, .06, rotation=(0, 0, -6))
    def page(t, f):
        return .39+f*(1.71+1.01*sin(t*pi)+.31*t+.16*sin(2*pi*t))
    for sign in (-1, 1):
        for k in range(7):
            rows = []
            for i in range(23):
                t = i/22
                line = []
                z = page(t, k/7)
                for edge, h in ((-1, z), (1, z), (1, page(t, (k+.91)/7)), (-1, page(t, (k+.91)/7))):
                    x = sign*(.057+(17.26-.046*k+.041*sin(2*k))*t+.16*k/7)
                    line.append((x, 11.91*edge, h))
                rows.append(line[::sign])
            m.loft(BONE, rows)
        # Elastico e due linguette adesive fra le pagine.
        m.box(HONEY if sign < 0 else RED, (sign*17.24, 4*sign, 1.94),
              (3, 3.74, .11), .18, rotation=(0, 0, 3*sign))

    # Il foglio di sala è un quaderno a due colonne. La rigatura segue
    # la piega della carta e le tre bande di colore segnano le entrate.
    def rule(sign, a, b, y, slot, radius):
        path = []
        for j in range(13):
            t = a+(b-a)*j/12
            x = sign*(.217+(17.26-.046*6+.041*sin(12))*t)
            path.append((x, y, page(t, 6.91/7)+.012))
        wire(m, slot, path, radius, 5)
    for sign in (-1, 1):
        for j in range(9):
            y = -8.61+2.13*j
            rule(sign, .076, .93, y, WOOD, .031)
            if (sign, j) in ((-1, 6), (1, 3), (1, 7)):
                rule(sign, .11, .33+.054*j, y+.7, HONEY, .273)
            elif (j+sign)%3:
                rule(sign, .12, .23, y+.67, GLAZE, .087)
        rule(sign, .074, .93, 10.37, GLAZE, .116)
        m.box(RED, (sign*15.51, 10.94, page(.896, 6.91/7)+.069),
              (1.11, 1.21, .22), .076, rotation=(0, sign*11, 0))
    # Occhiali da lettura piegati, appoggiati entrambi sulle pagine.
    folded = len(m.vertices)
    for s in (-1, 1):
        c = 3.64*s
        line = []
        for j in range(40):
            a = tau*j/40
            x, y = cos(a), sin(a)
            f = (abs(x)**2.41+abs(y)**2.41)**(-1/2.41)
            line.append((c+2.96*x*f, 4+2.37*y*f, 3.91+.14*y))
        piping(m, NUT, line, .214, 8)
        m.box(BRASS, (6.71*s, 4, 3.91), (.77, .87, .59), .33, .18)
        wire(m, DARK, [(6.84*s, 4, 3.84), (6.39*s, 3.99, 3.51),
                       (3.77*s, 3.41, 3.41), (-3.81*s, 2.67, 3.56),
                       (-5.53*s, 2.77, 3.46)], .113, 8)
        wire(m, NUT, [(-3.74*s, 2.67, 3.56), (-5.53*s, 2.77, 3.46),
                      (-6.14*s, 3.23, 3.39)], .19, 8)
    wire(m, BRASS, [(-.91, 4, 3.91), (-.46, 3.77, 4.12), (0, 3.71, 4.21),
                    (.46, 3.77, 4.12), (.91, 4, 3.91)], .14)
    # Stilografica con pennino e fermaglio.
    pen = len(m.vertices)
    x = -8.67
    m.tube(BLACK, [(x, y, 3.94, r) for y, r in ((-8.74, .17), (-8.49, .43),
                                                (-7.79, .61), (3.71, .61), (4.17, .46),
                                                (5.27, .49), (5.47, .39))], 18)
    for y in (-7.31, -3.64, -3.13, 5.16):
        m.rod(BRASS, (x, y, 3.94), (x, y+.21, 3.94), .64 if y<0 else .51, 18)
    wire(m, BRASS, [(x, -7.5, 4.46), (x, -7.17, 4.69), (x, -4.27, 4.69),
                     (x, -4.01, 4.51)], .134)
    m.tube(BRASS, [(x, 5.36, 3.94, .36), (x, 6.01, 3.94, .32),
                   (x, 6.94, 3.94, .041)], 6)
    rotate(m, folded, z=-.21)
    rotate(m, start, -4, -11.71, TOP, -11)
    mark(m, start, 'il quaderno', 'Paper', .36, 'hull', end=folded)
    mark(m, folded, 'gli occhiali da lettura', 'Plastic', .033, 'hull', end=pen)
    mark(m, pen, 'la stilografica', 'Metal', .031, 'hull')


def sugar(m, x, y):
    start = len(m.vertices)
    turn(m, CREAM, 0, 0, [(0, 3.73), (.71, 4.17), (1.91, 5.14), (3.96, 5.66),
                          (5.49, 5.33), (6.81, 4.24), (7.19, 4.14)], 42)
    turn(m, GLAZE, 0, 0, [(7.13, 4.41), (7.43, 4.49), (7.77, 4.31), (8.21, 3.71),
                          (8.67, 2.43), (8.77, .81)], 42)
    turn(m, BRASS, 0, 0, [(8.71, .79), (9.17, .71), (9.79, 1.14),
                          (10.13, 1.09), (10.3, .81)], 24)
    for s in (-1, 1):
        m.tube(GLAZE, [(4.34*s, 0, 6.41, .67), (5.81*s, 0, 6.87, .54),
                       (6.76*s, 0, 7.24, .61), (7.24*s, 0, 6.76, .46),
                       (7.26*s, 0, 5.71, .46), (6.51*s, 0, 4.46, .44),
                       (5.33*s, 0, 3.77, .67)], 10)
    rotate(m, start, x, y, TOP, -26)
    mark(m, start, 'la zuccheriera', 'Ceramic', .395, 'hull')


def linen(m):
    # Tovagliolo ripiegato sotto la forchettina da dolce.
    start = len(m.vertices)
    m.box(BONE, (0, 0, .13), (11.41, 20.91, .26), .24, .093)
    m.box(BONE, (-.41, 0, .37), (11.1, 20.46, .26), .27, .096,
          rotation=(0, 0, 3))
    for k in (-1, 1):
        m.box(GLAZE, (-.41-8.6*.052*k, k*8.6, .51),
              (11.04, .31, .06), .071, rotation=(0, 0, 3))
        m.box(HONEY, (-.41-9.16*.052*k, k*9.16, .51),
              (11.04, .19, .06), .066, rotation=(0, 0, 3))
    # Collo arcuato e rebbi separati.
    fork = len(m.vertices)
    m.tube(STEEL, [(0, y, z, r) for y, z, r in (
        (-8.31, .88, .33), (-7.81, .97, .51), (-6.77, .97, .49),
        (-1.71, .91, .34), (2, .79, .29), (3.71, .77, .27), (4.11, .77, .29))], 12)
    m.box(STEEL, (0, 4.41, .67), (2.54, 1.13, .33), .41, .14)
    for x in (-1.04, -.349, .349, 1.04):
        m.tube(STEEL, [(x, 4.71, .67, .183), (x, 5.91, .73, .17),
                       (x, 6.94, .94, .139), (x, 8.67, 1.41, .052)], 9)
    rotate(m, start, x=-57.5, y=16.5, z=TOP, angle=-40)
    mark(m, start, 'il tovagliolo', 'Fabric', .046, 'hull', end=fork)
    mark(m, fork, 'la forchettina', 'Metal', .034, 'hull')


def spray(m):
    # Piccolo vaso scanalato sul bordo della composizione.
    start = len(m.vertices)
    x, y = 52.33, 5
    turn(m, GLAZE, x, y, [(40, 4.31), (40.41, 4.66), (41.81, 5.19),
                          (45.66, 5.31), (48.31, 4.74), (50.61, 3.41),
                          (52.11, 2.26), (56.71, 2.14), (57.11, 2.41),
                          (57.41, 2.26), (57.41, 1.91), (51, 1.79)], 44)
    for i in range(24):
        a = tau*i/24
        wire(m, GLAZE, [(x+r*cos(a), y+r*sin(a), z)
                        for z, r in ((40.74, 4.81), (41.81, 5.19), (45.66, 5.31),
                                     (48.31, 4.74), (50.61, 3.41), (52.11, 2.26))], .191)
    for k, (dx, dy, h, shade) in enumerate(((8, 1, 71, BONE), (-6, -1, 74, HONEY),
                                             (-2, 6, 67, BONE))):
        x1, y1 = x+dx, y+dy
        wire(m, GREEN, [(x, y, 52), (x+.13*dx, y+.13*dy, 57.51),
                        (x+.47*dx, y+.47*dy, 62.31), (x1, y1, h)], .221)
        for i in range(4):
            a = i*2.41+k*1.41
            c, s = cos(a), sin(a)
            x0, y0 = x+.47*dx, y+.47*dy
            m.loft(GREEN, [[(x0+c*u-s*r*cos(tau*j/10), y0+s*u+c*r*cos(tau*j/10),
                             62.31+v+.19*r*sin(tau*j/10)) for j in range(10)]
                           for u, v, r in ((0, 0, .13), (2, 1.71, 1.23),
                                           (4.11, 2.67, 1.41), (7, 2.63, .11))])
        for i in range(17):
            a = tau*i/17
            c, s = cos(a), sin(a)
            m.loft(shade, [[(x1+c*u-s*r*cos(tau*j/10), y1+s*u+c*r*cos(tau*j/10),
                             h+v+.61*(i%2)*u/4+.37*r*sin(tau*j/10)) for j in range(10)]
                           for u, v, r in ((.17, 0, .18), (1.51, .16, .43),
                                           (2.91, .21, .71), (3.81, -.12, .51),
                                           (4.16, -.41, .18))])
        turn(m, POLLEN, x1, y1, [(h-.31, .56), (h+.23, 1.23),
                                (h+.77, 1.01), (h+1.01, .61)], 18)
    mark(m, start, 'il vaso di fiori', 'Ceramic', .631, 'hull')


def recorder(m):
    # Registratore da campo. Bobine e nastro sono in vista attraverso
    # la finestrella del caricatore. Le palette sporgono dalla costa.
    start = len(m.vertices)
    m.box(BLACK, (0, 0, 1.21), (16.71, 10.77, 2.42), .96, .44, 5)
    m.box(STEEL, (0, 0, 2.34), (16.81, 10.86, .51), 1.01, .16, 5)
    m.box(DARK, (0, 0, 2.91), (16.74, 10.71, .81), 1.04, .29, 5)
    m.box(BLACK, (-2.41, -.61, 3.37), (11.11, 8.86, .33), .64, .11)
    m.box(STEEL, (-2.41, -.61, 3.54), (10.91, 8.51, .28), .59, .11)
    m.box(GLAZE, (-2.41, -1.64, 3.71), (10.29, 5.84, .19), .54, .061)
    m.box(BLACK, (-2.41, -1.64, 3.83), (9.67, 4.77, .23), .71, .093)
    for x, r in ((-4.81, 2.11), (-.11, 1.56)):
        turn(m, DARK, x, -1.63, [(3.91, r), (4.11, r)], 32)
        m.collar(STEEL, (x, -1.63, 4.16), (0, 0, 1), 1.31, .76, .27, 24)
        turn(m, BRASS, x, -1.63, [(4.07, .46), (4.21, .46), (4.31, .31)], 12)
        for j in range(6):
            a = tau*j/6
            m.box(STEEL, (x+.76*cos(a), -1.63+.76*sin(a), 4.18), (.53, .24, .24),
                  .11, rotation=(0, 0, 60*j))
    m.box(RED, (-2.41, -3.96, 3.97), (8.54, .11, .13))
    # I due livelli di registrazione e la leva della testina.
    for x in (-5.11, .31):
        m.box(DARK, (x, 2.61, 3.76), (4.81, 1.81, .23), .17)
        m.box(BONE, (x, 2.61, 3.87), (4.46, 1.51, .11), .11)
        for k in range(-5, 6):
            m.box(RED if k<-3 else BLACK, (x+.36*k, 2.12+.011*k*k, 3.94),
                  (.056, .28 if k%2 else .41, .067), rotation=(0, 0, k*5))
        m.rod(RED, (x, 3.33, 3.99), (x+.71+.11*x, 2.13, 3.99), .067, 6)
    for j in range(7):
        x = j*1.41-6.64
        m.box(RED if j==6 else STEEL, (x, 5.14, 2.04),
              (1.24, 1.93, 1.14), .21, .16)
        for k in range(3):
            m.box(DARK, (x, 5.56+.16*k, 2.62), (1.01, .07, .084))
    # Regolazione del volume, altoparlante e interruttore scorrevole.
    turn(m, STEEL, 5.71, 3.13, [(3.19, 1.64), (3.57, 1.64), (3.64, 1.41)], 28)
    turn(m, BLACK, 5.71, 3.13, [(3.51, 1.11), (4.37, 1.14), (4.52, .94)], 24)
    m.rod(BONE, (5.71, 3.13, 4.53), (6.36, 3.62, 4.53), .092)
    for j in range(18):
        a = tau*j/18
        m.rod(BLACK, (5.71+1.12*cos(a), 3.13+1.12*sin(a), 3.71),
              (5.71+1.12*cos(a), 3.13+1.12*sin(a), 4.31), .096, 7)
    for i in range(12):
        m.box(BLACK, (5.73, -4.33+.46*i, 3.36), (3.83, .23, .17), .091)
    m.box(BLACK, (-8.39, .33, 1.41), (.49, 3.31, .71), .21)
    m.box(RED, (-8.66, .91, 1.44), (.47, 1.21, .57), .21)
    for x in (-7.81, 7.81):
        for y in (-4.74, 4.74):
            turn(m, STEEL, x, y, [(3.16, .21), (3.39, .21)], 10)
            m.rod(BLACK, (x-.119, y, 3.39), (x+.119, y, 3.39), .03, 6)
    # Passante in ottone e laccetto ripiegato sul tavolo.
    m.collar(BRASS, (8.73, -2.31, 1.41), (0, 0, 1), .88, .61, .44, 18)
    cord = []
    for i in range(37):
        a = tau*i/36
        cord.append((12.11-2.99*cos(a)+1.4*sin(a), -1.99+1.37*sin(a),
                     .16+1.24*exp(-((cos(a)-1)*6)**2)))
    wire(m, BLACK, cord, .161)
    rotate(m, start, x=1, y=19.81, z=TOP, angle=-14)
    mark(m, start, 'il registratore', 'Plastic', .38, 'hull')


def build(name):
    m = Model()
    bakery.preview_materials()
    frame(m)
    service(m, 30, -15.21, 14, GLAZE, 6.12)
    service(m, -24, 14.41, 152, RED, 5.16)
    pastry(m)
    reading(m)
    sugar(m, 27, 10.77)
    spray(m)
    recorder(m)
    linen(m)
    return m.finish(name, 90000)


if __name__ == "__main__":
    export_static(__file__, build)
