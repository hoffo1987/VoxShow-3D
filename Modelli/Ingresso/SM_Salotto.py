"""Tre posti del foyer. Fianchi in noce piegato, schienali a coste e cordoni a contrasto."""

import sys
from math import cos, exp, pi, radians, sin, tau
from pathlib import Path

from mathutils import Euler, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


WOOD, WALNUT, BRASS = "MI_Legno", "MI_Noce", "MI_Ottone"
VELVET, HONEY, TEAL = "MI_Ocra", "MI_Tela", "MI_Petrolio"


def stitch(m, slot, path, spacing, axis, *, closed=False):
    """Un punto entra ed esce dalla stoffa. Mantieni il passo misurato sulla curva."""
    points = [Vector(p) for p in path]
    if closed:
        points.append(points[0])
    next_at = spacing*.5
    for p, q in zip(points, points[1:]):
        edge = q-p
        tangent = edge.normalized()
        normal = tangent.cross(Vector(axis)).normalized()
        while next_at < edge.length:
            at = p+next_at*tangent
            m.tube(slot, [(*(at + tangent*(t*spacing) + normal*h), radius)
                          for t, h, radius in ((-.38, -.087, .054), (0, .083, .072), (.38, -.087, .054))], 4)
            next_at += spacing
        next_at -= edge.length


def embroidery(m, surface):
    """Quattro ventagli ricamati. Ogni filo ricade esattamente sul profilo gonfio."""
    for quadrant in range(4):
        middle = 9+quadrant*18
        for i, spread in ((14, 7), (15, 5), (16, 3)):
            path = []
            for j in range(-spread, spread+1):
                p = Vector(surface[i][(middle+j) % 72])
                depth = -.12 if abs(j) == spread else .092
                path.append((p.x, p.y, p.z+depth, .141))
            m.tube(HONEY, path, 5)
        for step in (0, 4, -4):
            edge = (middle+step) % 72
            m.tube(HONEY, [(x, y, z+h, .113) for (x, y, z), h in
                           zip((row[edge] for row in surface[10:15]), (-.14, .11, .13, .11, -.09))], 5)


def cushion(m, center, size, angles=(0, 0, 0), *, pillow=False):
    """I cordoni seguono la stessa sagoma della fodera, anche sugli angoli raccolti."""
    first = len(m.vertices)
    phase = center[0]*.15
    slot = TEAL if pillow else VELVET

    def ring(r, h):
        points = []
        for i in range(72):
            a = tau*i/72
            u, v = cos(a), sin(a)
            power = 4.7 if pillow else 8
            scale = r/(abs(u)**power+abs(v)**power)**(1/power)
            x, y = size[0]*u*scale*.5, size[1]*v*scale*.5
            z = size[2]*h*.5
            # La fodera si raccoglie in pieghe oblique vicino al filetto,
            # più lunghe sulle diagonali, appena percettibili al centro.
            fold = 16*a+sin(3*a)+phase+6*r
            tuck = exp(-((r-.89)/.139)**2)*max(0, h)
            z += tuck*(.28*sin(fold) - (.82+1.6*abs(u*v))*(.5+.5*cos(fold))**5)
            z -= .26*max(0, h)*exp(-((r-.947)/.024)**2)
            if pillow:
                z -= max(0, h)*exp(-(r/.25)**2)*(2.5+.6*sin(3*a+.26)**2)
                y += .52*r*r*sin(5*a+phase)
            else:
                z -= .85*max(0, h)*exp(-(r/.56)**2) + .019*y
            points.append((x, y, z))
        return points

    profile = [(.56, -.94), (.84, -.87), (.95, -.68), (.99, -.46),
               (1, -.16), (.993, 0), (1, .16), (.996, .33), (.983, .51), (.963, .625),
               (.946, .69), (.921, .76), (.887, .82), (.84, .87), (.766, .92),
               (.661, .96), (.53, .99), (.38, 1.018), (.255, 1.032), (.15, 1.044), (.05, 1.04)]
    surface = [ring(r, h) for r, h in profile]
    m.loft(slot, surface)
    # Il bordo della superellisse è quasi rettilineo in prossimità
    # degli assi. Chiudi i due fondi sui rispettivi centri, evitando di
    # triangolare fra tre punti che coincidono in proiezione a 32 bit.
    caps = m.faces[-2:]
    del m.faces[-2:]
    del m.surface[-2:]
    for rim in caps:
        pole = len(m.vertices)
        m.vertices.append(sum((m.vertices[j] for j in rim),Vector())/len(rim))
        for a,b in zip(rim,rim[1:]+rim[:1]):
            m.face((a,b,pole),slot,True)
    m.loft(HONEY, [ring(r, h) for r, h in
                   ((.994, -.035), (1.004, -.028), (1.01, 0), (1.004, .028), (.994, .035))], closed=True)
    if pillow:
        embroidery(m, surface)
        stitch(m, HONEY, surface[6], 1.72, (0, 0, 1), closed=True)
        button = size[2]*.52 - 2.72
        m.tube(HONEY, [(0, 0, button+h, radius) for h, radius in
                       ((-.2, .95), (.6, 1.24), (.94, 1.07), (1.08, .53))], 14)
        for side in (-1, 1):
            m.tube(TEAL, [(u, side*u, button+h, .082) for u, h in
                          ((-.36, .86), (-.18, 1.14), (.18, 1.15), (.36, .86))], 6)
    else:
        stitch(m, HONEY, surface[6][43:66], 1.47, (0, 0, 1))

    transform = Euler(tuple(radians(a) for a in angles)).to_matrix()
    for i in range(first, len(m.vertices)):
        m.vertices[i] = Vector(center) + transform @ m.vertices[i]


def back(m, x):
    """Cinque coste imbottite, rastremate verso il basso. Le gole si aprono sul colmo."""
    def row(z, width, depth):
        ridge = max(0., min(1., (z-35)/10))
        cy = 19 + (z-32)*.166
        line = []
        for i in range(41):
            u = (i-20)/20
            pinch = (.5-.5*cos(i*pi/5))**3
            d, h = 1.4*((i % 10)-5), z-54
            pull = exp(-((h/3.5)**2+(d/2.5)**2))
            crimp = exp(-((abs(h)-abs(d))/.9)**2 - (d*d+h*h)/24)
            y = -10.6 - .34*(1-u*u) + ridge*(3.28*pinch + 1.08*pull + .56*crimp)
            crown = (2.65*(1-u*u) - .92*pinch)*max(0., (z-71)/14)
            line.append((x+28*u*width, cy+y*depth, z+crown))
        # La parte posteriore resta liscia. Il raggio agli angoli corre lungo
        # tutto il fianco e si stringe con lo spessore dell'imbottitura.
        for k, (sx, sy) in enumerate(((1, -1), (1, 1), (-1, 1), (-1, -1))):
            for t in range(1 if k == 0 else 0, 5 if k == 3 else 6):
                a = (k-1+t/5)*pi/2
                line.append((x+width*(28*sx+4.63*cos(a)), cy+depth*(5.97*sy+4.63*sin(a)), z))
        return line

    levels = [(24, .93, .6), (27, .99, .88), (35, .998, .97), (42, 1, 1),
              (49, 1, 1), (51, 1, 1), (52.6, 1, 1), (54, 1, 1), (55.4, 1, 1),
              (57, 1, 1), (59, 1, 1), (69, 1, .99), (74, .998, .97),
              (78, .989, .91), (81, .956, .78), (83, .917, .6), (84.2, .871, .38), (84.8, .79, .11)]
    lines = [row(*level) for level in levels]
    m.loft(VELVET, lines)
    for i in (5, 15, 25, 35):
        px, py, pz = lines[7][i]
        m.tube(HONEY, [(px, py-d, pz, r) for d, r in
                       ((-.84, .72), (.9, 1.19), (1.39, .98), (1.58, .48))], 12)
        for side in (-1, 1):
            m.tube(VELVET, [(px+t, py-d, pz+t*side, .092)
                            for t, d in ((-.37, 1.26), (0, 1.87), (.37, 1.26))], 5)


def arm(m, side):
    """Il noce sale dal basamento e si piega in un bracciolo aperto con profilo d'ottone."""
    x = 105*side
    path = [(-28, 17), (-31, 23), (-33, 30), (-34.4, 39), (-34.6, 45),
            (-34, 49), (-32.8, 52.3), (-30.7, 54.7), (-27.8, 56.3),
            (-24, 57.1), (-18, 57.4), (-6, 58), (7, 59.55), (16, 61.5),
            (24, 64.5), (29, 66.5), (32.7, 67.4), (34, 67.5)]
    rings = []
    for i, (y, z) in enumerate(path):
        delta = Vector(path[min(i+1, len(path)-1)]) - Vector(path[max(i-1, 0)])
        dy, dz = delta.normalized()
        ring = []
        for j, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for k in range(4):
                a = (j+k/3)*pi/2
                w, h = 4.75*sx+1.35*cos(a), .98*sy+1.35*sin(a)
                ring.append((x+w, y+h*dz, z-h*dy))
        rings.append(ring)
    start = len(m.faces)
    m.loft(WALNUT, rings)
    m.tube(BRASS, [(x+6.07*side, y, z, .24) for y, z in path], 8)
    m.rod(WALNUT, (x, 21, 18), (x, 26, 65), 3.78, 20)
    m.rod(BRASS, (x, 25.32, 58.2), (x, 25.74, 62.2), 3.89, 20)
    # La sella del gomito si adatta alla curva del sostegno, anche alle due estremità.
    first = len(m.vertices)
    m.box(VELVET, (x, -5.7, 62.62), (13.5, 44, 5.38), 5.3, 2.61, 6)
    m.box(HONEY, (x, -5.7, 62.44), (13.5, 44, .29), 5.3, .11, 6)
    for i in range(first, len(m.vertices)):
        p = m.vertices[i]
        # Asse superiore del noce interpolato fra i campioni della piega.
        height = next(z+(z1-z)*(p.y-y)/(y1-y) for (y, z), (y1, z1) in
                      zip(path[8:], path[9:]) if y <= p.y <= y1)
        p.z += height - 58
    for y, z in ((-32.4, 27.1), (26, 65.3)):
        # Puntale a vite con rondella incassata nel noce, a filo del bordo.
        m.tube(BRASS, [(x+side*d, y, z, r) for d, r in
                       ((5.7, 1.68), (6.2, 1.68), (6.39, 1.46), (6.45, .73))], 16)
        m.box(WALNUT, (x+side*6.45, y, z), (.14, 1.32, .19), rotation=(22, 0, 0))
    return start, rings


def grain(obj, start, rings):
    # La vena corre lungo il bracciolo. Alla piega il bordo esterno è più lungo.
    data = obj.data
    uv = data.uv_layers.active
    n = len(rings[0])
    length = [0.]*n
    width = [0.]
    for j in range(n):
        width.append(width[-1]+(Vector(rings[0][j])-Vector(rings[0][(j+1) % n])).length/100)
    for k, (row, following) in enumerate(zip(rings, rings[1:])):
        new = [u+(Vector(a)-Vector(b)).length/100 for u, a, b in zip(length, row, following)]
        for i in range(n):
            j = (i+1) % n
            span = ((length[i], width[i]), (length[j], width[i+1]), (new[j], width[i+1]), (new[i], width[i]))
            for corner, coord in zip(data.polygons[start+k*n+i].loop_indices, span):
                uv.data[corner].uv = coord
        length = new


def build(name):
    m = Model()
    for x in (-97, 0, 97):
        for side in (-1, 1):
            # Piedini a sciabola con il taglio inferiore parallelo a terra.
            for slot, profile in ((BRASS, ((0, 1.8), (.34, 2.05), (4.7, 2.35), (5, 2.24))),
                                  (WALNUT, ((4.8, 2.22), (8, 2.61), (13.64, 3.27))),
                                  (BRASS, ((12.3, 3.2), (12.72, 3.52), (13.44, 3.61), (14.2, 4.65)))):
                m.loft(slot, [[(x*(1-z*.0026) + r*cos(a), side*(30-.18*z)+r*sin(a), z)
                               for a in (i*tau/16 for i in range(16))] for z, r in profile])
    m.box(WALNUT, (0, 0, 17.4), (220, 71, 6.8), 11, 1.8, 7)
    m.box(BRASS, (0, 0, 17.5), (220.2, 71.2, .51), 11, steps=7)
    m.box(WOOD, (0, 0, 21.3), (211, 69, 1.95), 7, .68, 6)
    m.box(VELVET, (0, -.7, 23.8), (201, 72.2, 5.2), 5, 2.35, 6)
    # Traverse sotto le sedute. A ogni giunto dei cuscini corrisponde una
    # sella di noce avvitata al telaio, con la testa visibile sul fronte.
    for side in (-1, 1):
        x = side*32.8
        m.box(WALNUT, (x, 0, 14.14), (6.7, 70.7, 4.4), 1.52, .87)
        m.box(BRASS, (x, -35.35, 16.9), (3.15, 5.4, .58), 1.44, .22, 4, (90, 0, 0))
        for z in (15.63, 18.17):
            m.rod(WALNUT, (x, -35.6, z), (x, -35.74, z), .39, 10)
    for x in (-65.6, 0, 65.6):
        cushion(m, (x, -6.4, 33.65), (65.4, 64, 19.7))
        back(m, x)
    arms = [arm(m, side) for side in (-1, 1)]
    cushion(m, (-80.1, 2.8, 59.5), (32.4, 35.8, 15.8), (69, -11, 17), pillow=True)
    cushion(m, (79, 3.2, 56.2), (35, 28.1, 16.8), (66, 12, -14), pillow=True)
    # Centra l'origine fra il bordino anteriore e il dorso inclinato.
    shift = -(min(p.y for p in m.vertices)+max(p.y for p in m.vertices))/2
    for p in m.vertices:
        p.y += shift
    m.collision((0, shift-.85, 28.6), (197, 74.4, 29.2))
    m.collision((0, shift+23.2, 63.6), (196, 26.4, 40.8))
    for sign in (-1, 1):
        m.collision((105*sign, shift-.8, 38.8), (13, 69, 49.6))
    obj = m.finish(name, 46000)
    for start, rings in arms:
        grain(obj, start, rings)
    return obj


if __name__ == "__main__":
    export_static(__file__, build)
