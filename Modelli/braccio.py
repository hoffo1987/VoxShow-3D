"""Braccio da studio in cm. Tre assi paralleli a Y, quote nella posa di lettura."""

from math import atan2, cos, degrees, hypot, sin, tau

from comune import Model
from microfonia import finish_audio


BASE = (30, 46)
ELBOW = (14, 85)
WRIST = (-25, 72)
BLACK, BRASS, STEEL = "MI_Ghisa", "MI_Tornito", "MI_Cromo"
RUBBER, ENAMEL, RED, INK = "MI_Gomma", "MI_SmaltoPetrolio", "MI_LaccaRame", "MI_Tampografia"
AXIS = (0, 1, 0)
UP = (0, 0, 1)


def finish(m, name, hulls):
    """Conserva l'origine del microfono anche sulle collisioni orientate."""
    for part in [m, *hulls]:
        for vertex in part.vertices:
            vertex.x += .9
            vertex.y += 2.5
    for i, part in enumerate(hulls):
        part.finish(f"UCX_{name}_{i:02}", 96).data.materials.clear()
    return finish_audio(m, name, 76000)


def box(center, size, rotation=(0, 0, 0)):
    hull = Model()
    hull.box("MI_Metallo", center, size, rotation=rotation)
    return hull


def cylinder(start, end, radius):
    hull = Model()
    hull.rod("MI_Metallo", start, end, radius, 16)
    return hull


def pivot_hull(point):
    x, z = point
    return cylinder((x, -2.77, z), (x, 2.77, z), 2.46)


def radial(center, axis):
    """Coordinate di tornitura per una testa rivolta lungo X, Y o Z."""
    x, y, z = center
    a, b, c = axis
    if a:
        return lambda h, u, v: (x+a*h, y+u, z+a*v)
    if b:
        return lambda h, u, v: (x+u, y+b*h, z-b*v)
    return lambda h, u, v: (x+u, y+c*v, z+c*h)


def socket(m, center, axis, radius, metal=STEEL):
    """Testa conica con incavo a brugola. La sede ha sei pareti e un fondo opaco."""
    point = radial(center, axis)
    rings = []
    sides = 24
    for h, r in ((-.09, .94), (.03, 1.), (.29, .98), (.39, .87),
                 (.39, .57), (.32, .5), (.08, .5), (.073, .397)):
        ring = []
        for i in range(sides):
            a = tau*i/sides
            # La parete è esagonale, il fondo circolare evita vertici allineati sulla calotta.
            size = radius*r
            if .5 <= r <= .57:
                size *= cos(tau/12)/cos((i%4-2)*tau/sides)
            ring.append(point(h*radius, size*cos(a), size*sin(a)))
        rings.append(ring)
    m.loft(metal, rings)
    m.surface[-1] = (RUBBER, False)
    m.surface[-2*sides-2:-2] = [(metal, False)]*sides + [(RUBBER, False)]*sides


def knurl(m, center, axis, radius, height, count, slot):
    """Godronatura assiale con smusso alle due estremità dei denti."""
    point = radial(center, axis)
    rings = []
    for h, depth in ((-.5, -.05), (-.36, 0), (.36, 0), (.5, -.05)):
        ring = []
        for i in range(count*3):
            a = tau*i/(count*3)
            r = radius*(1+depth-(.041 if i%3 == 0 else 0))
            ring.append(point(h*height, r*cos(a), r*sin(a)))
        rings.append(ring)
    m.loft(slot, rings, False)


def pivot(m, point):
    """Mozzo solidale al montante, al bilanciere o alla testata."""
    x, z = point
    # Portata centrale e spallamenti torniti. Perno da 14,8 mm nella bronzina da 15,4.
    m.tube(BLACK, [(x, y, z, r) for y, r in (
        (-1.09, 2.11), (-1.05, 2.24), (-.96, 2.32), (-.82, 2.35),
        (.82, 2.35), (.96, 2.32), (1.05, 2.24), (1.09, 2.11))], 56)
    m.rod(STEEL, (x, -2.61, z), (x, 2.61, z), .74, 32)
    for side in (-1, 1):
        def at(y):
            return x, side*y, z

        axis = (0, side, 0)
        # Gioco assiale di 0,3 mm da entrambi i lati della bronzina.
        m.collar(STEEL, at(1.14), AXIS, 1.89, .74, .14, 40)
        m.collar(RUBBER, at(2.515), AXIS, 1.78, .74, .09, 48)
        if side < 0 and point == WRIST:
            # Sede libera per il codolo da 13,4 mm. Spallamento a 28,7 mm dal centro.
            m.collar(BLACK, at(2.63), AXIS, 1.81, .69, .24, 56)
        else:
            m.tube(BLACK, [(*at(y), r) for y, r in (
                (2.51, 1.73), (2.56, 1.83), (2.65, 1.83), (2.72, 1.76), (2.75, 1.61))], 56)
        m.collar(BRASS, at(2.711), AXIS, 1.76, 1.59, .126, 56)
        m.collar(ENAMEL, at(2.75), AXIS, 1.565, .87, .095, 48)
        if side < 0 and point == WRIST:
            # La presa del flessibile antipop sostituisce la vite centrale.
            m.collar(STEEL, at(2.78), AXIS, 1.05, .69, .18, 32)
        elif side > 0 or point != ELBOW:
            m.collar(RUBBER, at(2.79), AXIS, .97, .69, .12, 36)
            socket(m, at(2.78), axis, .79)
            for i in range(3):
                a = tau*(i+.25)/3
                socket(m, (x+1.27*cos(a), side*2.79, z+1.27*sin(a)), axis, .131, BRASS)


def fork(m, point):
    x, z = point
    for side in (-1, 1):
        def at(y):
            return x, side*y, z

        m.collar(BLACK, at(1.84), AXIS, 2.41, .92, 1.14, 56)
        m.collar(BRASS, at(1.84), AXIS, .94, .77, 1.2, 36)
        m.collar(BLACK, at(1.84), AXIS, 2.46, 2.34, .94, 56)
        m.collar(STEEL, at(2.41), AXIS, 2.34, 2.26, .058, 56)
    if point == ELBOW:
        # La scala segue l'avambraccio. L'indice sopra di essa segue il bilanciere.
        for i in range(25):
            a = (.016*i+.058)*tau
            start = 1.895 if i%4 == 0 else 2.055
            m.rod(RED if i in (0, 12, 24) else INK,
                  (x+start*cos(a), -2.421, z+start*sin(a)),
                  (x+2.18*cos(a), -2.421, z+2.18*sin(a)), .033, 8)


def lever(m):
    """Levetta a cricchetto, indice e grip rigato sul lato del lettore."""
    x, z = ELBOW
    knurl(m, (x, -2.98, z), AXIS, 1.28, .51, 40, STEEL)
    # Il dito attraversa il dislivello fra dado e scala senza toccare la forcella.
    m.box(BRASS, (x, -2.77, z+1.55), (.23, 1., .42), .094, .05, 3, (90, 0, 0))
    m.box(RED, (x, -3., z+1.84), (.126, .48, .094), .052, .029, 3, (90, 0, 0))
    rot = (90, 33, 0)
    m.box(BLACK, (15.82, -3.30, 83.83), (6.6, 1.56, .93), .68, .34, 6, rot)
    m.box(RUBBER, (16.71, -3.73, 83.24), (3.49, .82, .18), .36, .07, 5, rot)
    for i in range(-5, 6):
        a = tau*33/360
        m.box(BLACK, (16.71+.245*i*cos(a), -3.82, 83.24-.245*i*sin(a)),
              (.123, .66, .076), .053, .025, 3, rot)
    m.collar(BRASS, (x, -3.72, z), AXIS, .856, .56, .26, 40)
    socket(m, (x, -3.8, z), (0, -1, 0), .62, BLACK)


def guide(m, center, axis):
    """Cavo da 6,4 mm. Il foro in gomma da 8,4 mm prosegue oltre le due gole."""
    m.collar(BLACK, center, axis, .652, .49, 1., 32)
    m.collar(RUBBER, center, axis, .515, .42, 1.21, 32)
    for sign in (-1, 1):
        pos = tuple(v+sign*.47*u for v, u in zip(center, axis))
        m.collar(BRASS, pos, axis, .67, .508, .12, 32)
        pos = tuple(v+sign*.555*u for v, u in zip(center, axis))
        m.collar(RUBBER, pos, axis, .568, .447, .066, 32)


def side_plates(m, point, angle, stop, lower):
    """Estrusi con bordi in rilievo, anima smaltata e raccordo alle due boccole."""
    rotation = (90, angle, 0)
    for side in (-1, 1):
        # Profili variabili. Davanti al gomito la prima coppia si chiude sulla
        # spina trasversale. La seconda raggiunge invece la forcella del polso.
        rings = []
        for t, width in ((1.96, 1.28), (2.43, 1.19), (3.31, .989), (4.38, .975),
                         (stop-2.44, .975), (stop-1.35, .988),
                         (stop-.44, 1.00 if lower else 1.19), (stop, .89 if lower else 1.28)):
            ring = []
            for i, (sy, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
                for j in range(5):
                    a = (i+j/4)*tau/4
                    ring.append(point(t, side*1.84+sy*.355+.175*cos(a),
                                      sz*(width-.175)+.175*sin(a)))
            rings.append(ring)
        m.loft(BLACK, rings)
        # La mostrina si prolunga fino alla vite passante anche sulla guancia corta.
        left, right = 3.59, stop-(.105 if lower else 1.63)
        mid, span = (right+left)/2, right-left
        m.box(RUBBER, point(mid, side*2.347), (span, 1.31, .135), .57, .057, 5, rotation)
        m.box(ENAMEL, point(mid, side*2.402), (span-.26, 1.052, .139), .473, .061, 5, rotation)
        for offset, slot, height in ((.393, BRASS, .081), (-.395, BLACK, .063)):
            m.box(slot, point(mid, side*2.47, offset), (span-3.13, height, .038),
                  .029, 0, 3, rotation)
        for i, size in enumerate((.21, .39, .55, .28, .63, .42, .24)):
            m.box(INK, point(mid+(i-3)*.244, side*2.468), (.103, size, .04), .045, 0, 3, rotation)
        for t in (4.72, stop-(.78 if lower else 2.76)):
            m.collar(BLACK, point(t, side*2.46), AXIS, .44, .31, .097, 28)
            socket(m, point(t, side*2.477), (0, side, 0), .327)


def clip(m, point, t, angle, axis):
    # Le due orecchie stringono un distanziale. La sella si ferma prima del cavo.
    rot = (90, angle, 0)
    m.box(BLACK, point(t, .26), (1.87, 5.82, 2.34), .6, .35, 4, (0, angle, 0))
    m.box(RUBBER, point(t, -2.607), (1.61, 2.03, .255), .58, .11, 5, rot)
    m.box(BLACK, point(t, -2.725), (1.48, 1.91, .126), .51, .05, 5, rot)
    for d in (-.48, .48):
        socket(m, point(t, -2.78, d), (0, -1, 0), .259)
    # Il segno di tenuta è rivolto verso il lettore.
    m.box(RED, point(t, -2.784), (.875, .104, .037), .044, 0, 3, rot)
    guide(m, point(t, 3.7), axis)


def tensioner(m, point, angle, length):
    """Due reggispinta con battuta elastica e molla guidata sul tirante cromato."""
    for t, sign in ((4.72, 1), (length-4.72, -1)):
        def seat(d):
            return point(t+d*sign, 0, -1.98)

        m.box(BLACK, point(t, 0, -.54), (1.64, 4.27, 2.39), .42, .24, 4, (0, angle, 0))
        m.box(BLACK, point(t, 0, -1.42), (1.31, 1.21, 1.65), .48, .21, 4, (0, angle, 0))
        m.tube(BLACK, [(*seat(d), r) for d, r in (
            (-.68, .47), (-.62, .591), (-.51, .62), (.48, .62), (.59, .58), (.62, .53))], 28)
        m.rod(STEEL, seat(-.82), seat(-.66), .432, 6)
        m.rod(RUBBER, seat(-.845), seat(-.81), .226, 20)
        m.rod(BRASS, seat(.51), seat(.835), .627, 28)
        m.rod(RUBBER, seat(.82), seat(1.11), .577, 28)
        m.rod(STEEL, seat(1.08), seat(1.29), .582, 32)
        for d in (.634, .729):
            m.rod(BLACK, seat(d), seat(d+.031), .634, 24)
        for side in (-1, 1):
            socket(m, point(t, side*.608, -1.865), (0, side, 0), .26, BRASS)
    m.rod(STEEL, point(4.39, 0, -1.98), point(length-4.39, 0, -1.98), .153, 20)
    # Due spire ravvicinate alle estremità, passo regolare nel tratto libero.
    spring = []
    turns, steps = 42, 16
    for i in range(turns*steps+1):
        u = i/steps
        a = tau*u
        t = 6.08+min(u, 2)*.205+max(0, u-turns+2)*.205
        t += min(turns-4, max(0, u-2))*(length-12.98)/(turns-4)
        spring.append((*point(t, .435*sin(a), -1.98+.435*cos(a)), .099))
    m.tube(STEEL, spring, 10)


def linkage(name, start, end):
    """Bielle mobili. Le coordinate di assi e guide sono in comune con FVoxBoom."""
    m = Model()
    x, z = start
    dx, dz = end[0]-x, end[1]-z
    length = hypot(dx, dz)
    ux, uz = dx/length, dz/length
    angle = -degrees(atan2(uz, ux))
    rotation = (0, angle, 0)

    def point(t, y=0, offset=0):
        return x+t*ux-offset*uz, y, z+t*uz+offset*ux

    fork(m, start)
    # Le guance del bilanciere terminano prima del gomito. Solo la lingua
    # centrale entra nel mozzo, così l'altra forcella può ruotare ai suoi lati.
    lower = end == ELBOW
    if lower:
        pivot(m, ELBOW)
        lever(m)
        m.box(BLACK, point(length-3.12), (3.03, 2.12, 1.95), .41, .26, 4, rotation)
    else:
        fork(m, end)
    side_plates(m, point, angle, length-(3.94 if lower else 1.93), lower)
    tensioner(m, point, angle, length)

    hulls = [box(point(length/2), (length-3.86, 4.74, 1.95), rotation),
             box(point(length/2, 0, -1.98), (length-8.6, 1.19, 1.20), rotation),
             pivot_hull(end)]
    if lower:
        hulls.append(box((15.82, -3.26, 83.83), (6.6, 1.56, .93), (90, 33, 0)))
    for t in (8.2, length-8.2):
        clip(m, point, t, angle, (ux, 0, uz))
        hulls.append(box(point(t, 3.32), (1.46, 1.98, 1.42), rotation))
    return finish(m, name, hulls)
