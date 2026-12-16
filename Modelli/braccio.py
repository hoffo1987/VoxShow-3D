"""Snodi della postazione in cm. I tre assi paralleli a Y stanno nella posa di lettura."""

from math import atan2, cos, degrees, hypot, sin, tau

from comune import Model


BASE = (30, 46)
ELBOW = (14, 85)
WRIST = (-25, 72)
BLACK, BRASS, STEEL = "MI_Metallo", "MI_Ottone", "MI_Alluminio"
AXIS = (0, 1, 0)


def finish(m, name, hulls):
    """Conserva l'origine del microfono anche sulle collisioni orientate."""
    for part in [m, *hulls]:
        for vertex in part.vertices:
            vertex.x += .9
            vertex.y += 2.5
    for i, part in enumerate(hulls):
        part.finish(f"UCX_{name}_{i:02}", 96).data.materials.clear()
    return m.finish(name, 24000)


def box(center, size, rotation=(0, 0, 0)):
    hull = Model()
    hull.box(BLACK, center, size, rotation=rotation)
    return hull


def cylinder(start, end, radius):
    hull = Model()
    hull.rod(BLACK, start, end, radius, 16)
    return hull


def pivot_hull(point):
    x, z = point
    return cylinder((x, -2.77, z), (x, 2.77, z), 2.46)


def pivot(m, point):
    """Mozzo solidale al montante, al bilanciere o alla testata. La forcella gira sul perno."""
    x, z = point
    # La boccola ha raggio interno 7,7 mm e il perno 7,4. Fra le rondelle
    # e i due fianchi della forcella resta un gioco assiale di 0,3 mm per lato.
    m.tube(BLACK, [(x, y, z, r) for y, r in (
        (-1.09, 2.16), (-1.02, 2.30), (-.88, 2.35),
        (.88, 2.35), (1.02, 2.30), (1.09, 2.16))], 40)
    m.rod(STEEL, (x, -2.61, z), (x, 2.61, z), .74, 28)
    for side in (-1, 1):
        def at(y):
            return x, side*y, z

        m.collar(STEEL, at(1.14), AXIS, 1.89, .74, .14, 32)
        m.tube(BLACK, [(*at(y), r) for y, r in (
            (2.47, 1.76), (2.51, 1.83), (2.61, 1.83), (2.71, 1.68))], 40)
        m.collar(BRASS, at(2.69), AXIS, 1.73, 1.51, .11, 40)
        if side < 0 and point == WRIST:
            # La presa del flessibile antipop sostituisce la vite centrale.
            m.collar(STEEL, at(2.78), AXIS, 1.05, .69, .18, 24)
        elif side > 0 or point != ELBOW:
            m.rod(BLACK, at(2.67), at(2.85), .96, 28)
            m.collar(STEEL, at(2.86), AXIS, .91, .44, .17, 6)


def fork(m, point):
    x, z = point
    for side in (-1, 1):
        at = (x, side*1.84, z)
        m.collar(BLACK, at, AXIS, 2.46, .92, 1.14, 40)
        m.collar(BRASS, at, AXIS, .94, .77, 1.2, 32)
        m.collar(STEEL, (x, side*2.41, z), AXIS, 2.32, 2.22, .058, 40)
    if point == ELBOW:
        # La scala segue l'avambraccio. L'indice sopra di essa segue il bilanciere.
        for i in range(13):
            a = (.032*i+.072)*tau
            start = 1.89 if i%3 == 0 else 2.04
            m.rod(BRASS, (x+start*cos(a), -2.415, z+start*sin(a)),
                  (x+2.18*cos(a), -2.415, z+2.18*sin(a)), .047, 8)


def lever(m):
    # Levetta a cricchetto con indice sulla scala graduata.
    m.rod(STEEL, (14, -2.65, 85), (14, -3.12, 85), 1.29, 32)
    m.box(BLACK, (15.82, -3.26, 83.83), (6.6, 1.56, .93), .68, .34, 5, (90, 33, 0))
    m.rod(BRASS, (14, -3.16, 85), (14, -3.81, 85), .84, 28)
    m.collar(BLACK, (14, -3.84, 85), AXIS, .62, .31, .19, 6)
    m.box(STEEL, (16.71, -3.73, 83.24), (2.75, .26, .12), .098, .046, 3, (90, 33, 0))
    m.box(BRASS, (14, -2.95, 86.31), (.23, 1.47, .24), .095, .04, 3, (90, 0, 0))


def guide(m, center, axis):
    # Cavo di diametro 6,4 mm in un passaggio da 8,4 mm con bordi riportati.
    m.collar(BLACK, center, axis, .65, .42, 1., 24)
    for sign in (-1, 1):
        pos = tuple(v+sign*.47*u for v, u in zip(center, axis))
        m.collar(BRASS, pos, axis, .67, .43, .12, 24)


def linkage(name, start, end):
    """Due profili a forcella con tirante e molla, guide e collisioni solidali."""
    m = Model()
    x, z = start
    dx, dz = end[0]-x, end[1]-z
    length = hypot(dx, dz)
    ux, uz = dx/length, dz/length
    rotation = (0, -degrees(atan2(uz, ux)), 0)

    def point(t, y=0, offset=0):
        return x+t*ux-offset*uz, y, z+t*uz+offset*ux

    fork(m, start)
    # Le guance del bilanciere terminano prima del gomito. Solo la lingua
    # centrale entra nel mozzo, così l'altra forcella può ruotare ai suoi lati.
    stop = length-1.93
    if end == ELBOW:
        pivot(m, ELBOW)
        lever(m)
        stop = length-3.94
        m.box(BLACK, point(length-3.12), (3.03, 2.12, 1.95), .41, .26, 4, rotation)
    else:
        fork(m, end)

    for side in (-1, 1):
        m.box(BLACK, point((stop+1.93)/2, side*1.84), (stop-1.93, 1.06, 1.95),
              .41, .24, 4, rotation)
        m.box(BRASS, point(length/2, side*2.36), (length-10.4, .11, .26),
              .045, 0, 3, rotation)

    # Le UCX seguono le due direzioni, senza la scaletta di scatole assiali.
    hulls = [box(point(length/2), (length-3.86, 4.74, 1.95), rotation),
             box(point(length/2, 0, -1.98), (length-8.6, 1.19, 1.20), rotation),
             pivot_hull(end)]
    if end == ELBOW:
        hulls.append(box((15.82, -3.26, 83.83), (6.6, 1.56, .93), (90, 33, 0)))

    # Le due guide in ogni tratto sono anche i punti di passaggio del cavo
    # dinamico della sala. La sella si ferma prima del foro.
    for t in (8.2, length-8.2):
        m.box(BLACK, point(t, .26), (1.87, 5.82, 2.34), .6, .35, 4, rotation)
        m.box(STEEL, point(t, -2.67), (.48, .16, 1.72), .068, .04, 3, rotation)
        guide(m, point(t, 3.7), (ux, 0, uz))
        hulls.append(box(point(t, 3.32), (1.46, 1.98, 1.42), rotation))

    # Molle dalla parte esterna del gomito. Due selle tengono la forza del
    # tirante fuori dalla forcella anche con il braccio completamente piegato.
    for t in (4.72, length-4.72):
        m.box(BLACK, point(t, 0, -.54), (1.64, 4.27, 2.39), .42, .24, 4, rotation)
        m.rod(BRASS, point(t-.39, 0, -1.98), point(t+.39, 0, -1.98), .59, 20)
    m.rod(STEEL, point(4.39, 0, -1.98), point(length-4.39, 0, -1.98), .16, 10)
    spring = []
    for i in range(241):
        a = tau*i/10
        spring.append((*point(5.07+(length-10.14)*i/240, .41*sin(a), -1.98+.41*cos(a)), .119))
    m.tube(STEEL, spring, 6)
    return finish(m, name, hulls)
