"""Doppiatore 03 in stile artigianale. Coordinate di progetto in cm."""

import math
import sys
from math import cos, exp, pi, sin, sqrt, tau
from pathlib import Path

import bpy
from mathutils import Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_model

SKIN, LIP, DARK = "MI_Pelle", "MI_Labbra", "MI_Bocca"
HAIR, WHITE = "MI_Capelli", "MI_Avorio"
SHIRT, PANTS, SOLE = "MI_Ocra", "MI_Tela", "MI_Suola"


def oval(x, y, z, width, depth, sides, power=1):
    def curve(t):
        return (1 if t > 0 else -1)*abs(t)**power

    return [(x+width*curve(sin(tau*i/sides)), y-depth*curve(cos(tau*i/sides)), z)
            for i in range(sides)]


def lathe(m, slot, profile, sides=18, power=1):
    m.loft(slot, [oval(*p, sides, power) for p in profile])


def egg(m, slot, x, y, z, a, b, c, sides=12, steps=7):
    angles = [(i/(steps-1)-.5)*2.92 for i in range(steps)]
    lathe(m, slot, [(x, y, z+c*sin(t), a*cos(t), b*cos(t)) for t in angles], sides)


def sweep(m, slot, points, sides=8, steps=2):
    """Interpola il raggio e il percorso di una ciocca o di un sopracciglio."""
    p = [Vector(v) for v in [points[0], *points, points[-1]]]
    path = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for i in range(steps):
            t = i / steps
            path.append(b + .5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*b-a-3*c+d))))
    path.append(p[-2])
    m.tube(slot, path, sides)


# Quota, semilarghezza, centro in profondità e semiprofondità.
PROFILE = [
    (143, 1.44, -6.65, 2.04), (143.4, 2.89, -6.22, 3.55), (144.6, 4.35, -5, 5.42),
    (146.5, 5.87, -3.14, 7.46), (149, 7.15, -1.89, 8.99), (151, 7.91, -1.52, 9.61),
    (154, 8.8, -1, 10.1), (156.5, 9.45, -.85, 10.45), (159.5, 9.65, -.6, 10.3),
    (162, 9.75, -.5, 10.55), (164.5, 9.8, -.6, 10.8), (168, 9.65, -.5, 10.5),
    (171, 8.95, -.2, 9.6), (174, 6.7, 0, 7), (175.8, 3.2, 0, 3.6),
]


def measures(z):
    # La mandibola deve mantenere la tangente anche dove gli anelli delle
    # labbra si infittiscono. Il profilo lineare creava uno scalino sulla guancia.
    for i, (a, b) in enumerate(zip(PROFILE, PROFILE[1:])):
        if z > b[0]:
            continue
        t = (z-a[0])/(b[0]-a[0])
        if i == 0 or i >= len(PROFILE)-2:
            return [u+(v-u)*t for u, v in zip(a[1:], b[1:])]
        prev, after = PROFILE[i-1], PROFILE[i+2]
        left = (b[0]-a[0])/(b[0]-prev[0])
        right = (b[0]-a[0])/(after[0]-a[0])
        return [u+(v-u)*t*t*(3-2*t)+t*(1-t)*((1-t)*left*(v-w)-t*right*(r-u))
                for w, u, v, r in zip(prev[1:], a[1:], b[1:], after[1:])]
    return PROFILE[-1][1:]


def face_y(x, z):
    width, cy, depth = measures(z)
    cheek = .73*exp(-((abs(x)-5.8)/2.75)**2 - ((z-154.69)/2.33)**2)
    # La piega sotto il labbro rientra tra il mento e la linea del sorriso.
    chin = .24*exp(-(x/3.3)**2-((z-145.15)/1.07)**2)
    chin -= .18*exp(-(x/3.06)**2-((z-147.52)/.63)**2)
    # Il naso nasce dalla griglia della guancia, senza uno scalino tra gli occhi.
    nose = 0
    if 151 <= z < 164.5:
        radius, height = interpolate([
            (151, 2, .14), (151.4, 2.20, .84), (151.76, 2.38, 1.74),
            (152.21, 2.50, 2.84), (152.71, 2.53, 3.55), (153.28, 2.48, 3.76),
            (154, 2.36, 3.62), (156.5, 2.19, 2.68), (159.5, 2.04, 1.42),
            (162, 2.31, .48), (164.5, 2.4, 0)], z)
        nose = height * max(0, 1-(abs(x)/radius)**2.57)**1.29
        nose += 1.17*exp(-((abs(x)-1.97)/.80)**2 - ((z-152.54)/.94)**2)
        nose -= .22*exp(-((abs(x)-1.42)/.55)**2 - ((z-152.06)/.33)**2)
    # Cresta del naso e palpebra prendono luce, l'orbita rimane arretrata.
    socket = .68*exp(-((abs(x)-4.21)/2.86)**2-((z-159.87)/2.46)**2)
    return cy-depth*sqrt(max(0, 1-(x/width)**2))-cheek-nose+socket-chin


def facial_shapes(m, start, cols, rows, jaw):
    """Movimenti in centimetri rispetto alla posa neutra, esclusi collo e capelli."""
    def add(name, index, x=0, y=0, z=0):
        if abs(x)+abs(y)+abs(z) > .0001:
            m.expressions.setdefault(name, {})[index] = (x, y, z)

    # Le vocali comprendono già la quota di apertura della mandibola.
    # Per A si usa direttamente BoccaAperta. Per gli altri suoni si sfuma tra
    # i bersagli con pesi di somma <= 1, senza aggiungere una seconda apertura.
    # Nome, apertura, allargamento, sporgenza, caduta degli angoli.
    sounds = (("VisemaE", .42, .16, -.09, .18), ("VisemaI", .21, .22, -.14, .06),
              ("VisemaO", .84, -.47, .45, 1.16), ("VisemaU", .51, -.61, .61, 1.02),
              ("VisemaFV", .07, -.04, .08, .51), ("VisemaMBP", 0, -.06, .105, .49))
    for index in range(start, start+cols*len(rows)):
        row, col = divmod(index-start, cols)
        u = (col-cols//2)/6
        if row < 3:
            # La base del mento trasla per intero senza schiacciare il lato opposto.
            swing = .72*max(0, cos(u*6*tau/cols))**1.25
            add("Mandibola_L", index, swing)
            add("Mandibola_R", index, -swing)
            continue
        if abs(u) >= 2.34:
            continue
        x, y, z = m.vertices[index]
        # Le guance seguono il sorriso. La regione inferiore del naso
        # si muove separatamente dalle palpebre e dalla rima delle labbra.
        side = "_L" if u > 0 else "_R"
        cheek = exp(-((abs(x)-5.9)/2.3)**2-((z-153.7)/2.5)**2)
        puff = exp(-((abs(x)-5.93)/2.37)**2-((z-151.4)/3.4)**2)
        add("Zigomo"+side, index, .13*u*cheek, -.49*cheek, .52*cheek)
        add("GuanceGonfie", index, .49*u*puff, -.81*puff)
        nose = exp(-((abs(x)-1.83)/1.44)**2-((z-152.9)/1.76)**2)
        add("NasoArricciato", index, .068*x*nose, -.13*nose, .45*nose)
        if row >= 16:
            continue
        # Lo stesso anello attraversa tutta la testa. La deformazione sfuma
        # verso l'orecchio per lasciare fermi nuca e attacco del collo.
        path = exp(-(abs(u)/1.34)**6)
        corner = min(1., abs(u)**1.85)*path
        height = (0, 0, .04, .21, .68, 1, 1, 1, 1, 1, 1, .95, .84, .68, .42, .17)[row]
        move = jaw.get(index, (0, 0, 0))
        forward = max(0, 1-u*u)
        if corner:
            add("Sorriso"+side, index, .45*u*height*path, .13*corner*height,
                .89*corner*height+.22*cheek)
            add("Triste"+side, index, -.23*u*height*path, -.12*height*corner,
                -(1.82+.48*u)*corner*height)
        # La commissura segue la mandibola tutta insieme, anche nella
        # smorfia laterale. Solo al centro le due labbra scorrono fra loro.
        swing = (.95, .72, .46, .43, .39, .36, .34, .29, .21, .11, .05, .02, 0)[row-3]
        if 5 <= row <= 10:
            swing += (.37-swing)*ease(abs(u))
        swing *= max(0, cos(u*6*tau/cols))
        add("Mandibola_L", index, .76*swing)
        add("Mandibola_R", index, -.76*swing)
        upper = (.12, .48, .98, 1, .54, .23, .05)[row-6] if 6 <= row <= 12 else 0
        lower = (.14, .52, .89, 1, .42, .13)[row-3] if 3 <= row <= 8 else 0
        add("LabbroSuperiore", index, 0, -.12*upper*forward, .31*upper*forward)
        add("LabbroInferiore", index, 0, -.19*lower*forward, -.42*lower*forward)
        for label, opening, width, reach, drop in sounds:
            # La linea dei denti resta sopra il labbro inferiore in F/V.
            lip = height*path
            if row > 10 and label in ("VisemaO", "VisemaU"):
                lip *= (.84, .56, .28, .10, 0)[row-11]
            dx = x*width*lip
            dy = move[1]*opening-reach*lip+.42*width*corner*height
            dz = move[2]*opening-drop*corner*height
            if label in ("VisemaO", "VisemaU") and row >= 4:
                # Si riduce l'asimmetria del sorriso e l'apertura diventa
                # ellittica. Il labbro superiore copre quasi tutti i denti.
                curve = forward**.52
                lift = (min(1., u*u)*1.17+.53*u)*exp(-(abs(u)/1.23)**6)
                radius = 1.54*opening
                dz = -(lift+.94*path)*height
                if row <= 10:
                    dz += radius*curve*(-.82, -1, -.94, -.10, .87, .92, .86)[row-4]
                    dy += reach*forward*(.08, .08, .11, 0, .13, .12, -.04)[row-4]
                if row >= 11:
                    dz += (.74 if row == 11 else .61)*forward*height
                    dz *= max(0, 1-.28*(row-11))
            if label == "VisemaFV":
                dy += .39*lower*forward
                dz += .23*lower*forward+.39*upper*forward
                if row == 8:
                    dz -= .16*forward
            if label == "VisemaMBP" and abs(u) < 1:
                # La chiusura segue la distanza effettiva dei due margini,
                # anche sotto l'arco di Cupido. Conserva un filo di spazio.
                if row in (6, 8):
                    opposite = m.vertices[index+(14-2*row)*cols]
                    dy += (opposite.y-y)*.5
                    dz += (opposite.z-z)*.5+(row-7)*.003
                elif row in (5, 9):
                    dz += (.095 if row == 5 else -.065)*forward
                    dy -= .04*forward
            add(label, index, dx, dy, dz)


def ear(m, s):
    """Padiglione scavato in un pezzo, con l'elice rivolta di lato."""
    # Dalla faccia posteriore, oltre il bordo, fino al fondo della conca.
    sections = [(.24, -1.36), (.64, -1.21), (.89, -.78), (1, -.19), (1, .53),
                (.934, 1.09), (.806, 1.39), (.69, 1.29), (.61, .97),
                (.548, .41), (.428, .04), (.296, -.083), (.13, -.15)]

    def point(u, v, depth):
        return (s*(10.53+.82*u+.572*depth), -.71+.572*u-.82*depth, 156.84+v)

    rings = []
    for r, depth in sections:
        row = []
        for i in range(24):
            a = s*tau*i/24
            u = 3.03*r*cos(a)*(1+.181*sin(a))+.49*r*sin(a)
            v = 4.02*r*sin(a)+.21*(1-r)-.08*s
            # Le bordure si fondent nel lobo invece di formare un anello.
            lobe = ease((-v-1.08)/2.25)
            row.append(point(u, v, depth+(.41-.6*depth)*lobe+.16*sin(a)*r))
        rings.append(row)
    start = len(m.faces)
    m.loft(SKIN, rings)
    for i in range(start+9*24, start+12*24):
        m.surface[i] = (LIP, True)
    sweep(m, SKIN, [(*point(u, v, d), r) for u, v, d, r in (
        (-1.43, -1.82, .58, .24), (-1.15, -.96, .91, .55), (-1.04, -.38, .86, .51),
        (-1.37, .1, .61, .28), (-1.71, .21, .29, .08))], 10, 3)
    sweep(m, SKIN, [(*point(u, v, d), r) for u, v, d, r in (
        (.14, -1.99, .28, .12), (.62, -1.27, .32, .36), (1.01, -.34, .28, .39),
        (.96, .72, .29, .41), (.49, 1.5, .31, .3), (-.53, 1.77, .39, .14))], 9, 3)
    sweep(m, SKIN, [(*point(u, v, d), r) for u, v, d, r in (
        (.97, .58, .26, .21), (.56, .91, .27, .29), (.05, 1.03, .14, .21),
        (-.45, .89, -.01, .06))], 8, 3)


def oral_cavity(m, start, cols):
    """Prosegue il bordo delle labbra verso l'interno. Misure in cm."""
    def row(k):
        left = start+k*cols+cols//2-6
        return list(range(left, left+13))

    lower, through, upper = row(6), row(7), row(8)
    # La fila del vecchio taglio diventa la parete di fondo. Ai lati i
    # vertici delle commissure restano condivisi con la guancia.
    def loop(bottom, top, left, right):
        return [*bottom, right, *top[::-1], left]

    outer = loop(lower, upper, through[0], through[-1])
    bindings = []

    def store(index, j, blend, gain):
        bindings.append((index, lower[j], upper[j], blend, gain))

    # Cavità a sezione arrotondata. Il rivestimento scuro inizia dietro
    # il vermiglio, che risvolta verso l'interno su entrambi i lati.
    # L'arcata nasce dal palato stesso. Le prime file passano dalla
    # gengiva allo smalto e tornano in alto dietro gli incisivi.
    enamel = [(.15, .023), (.87, .074), (1.06, -.26), (1.23, -.432),
              (1.43, -.466), (1.63, -.38), (1.84, .77)]
    for level, (depth, radius, height, blend) in enumerate([
            (.15, .994, .023, .00), (.34, .981, .133, .012),
            (.61, .962, .59, .037), (1.07, .947, 1.13, .055),
            (1.63, .942, 1.36, .075), (2.31, .908, 1.38, .09),
            (3.17, .831, 1.09, .16), (3.74, .742, .59, .29)]):
        bottom, top = [], []
        for j in range(13):
            u = j/6-1
            arc = sqrt(1-.96*u*u)
            base = (m.vertices[lower[j]]+m.vertices[upper[j]])*.5
            for sign, source, target in [(-1, lower, bottom), (1, upper, top)]:
                p = m.vertices[source[j]].copy()
                p.x *= radius
                p.y += depth*(1-.18*u*u)
                p.z += sign*height*arc-(base.z-148.95)*depth*.121
                if sign < 0:
                    p.z -= .46*height*ease((depth-.72)/1.61)
                follow, gain = (blend if sign < 0 else 1-blend), 1-.081*depth
                if sign > 0 and 2 <= j <= 10 and 0 < level < len(enamel):
                    d, h = enamel[level]
                    edge = (j-6)/4
                    p.x = base.x*(1-.018*d)
                    p.y = base.y+d+.22*edge*edge
                    p.z = base.z+h*(1-.49*edge*edge)-.093*edge*edge-.019*cos(4*pi*edge)
                    follow, gain = 1., .97
                target.append(len(m.vertices))
                store(target[-1], j, follow, gain)
                m.vertices.append(p)
        ends = []
        for j in (0, 12):
            p = (m.vertices[bottom[j]]+m.vertices[top[j]])*.5
            p.x *= 1.006+.026*height
            ends.append(len(m.vertices))
            store(ends[-1], j, .5, 1-.081*depth)
            m.vertices.append(p)
        inside = loop(bottom, top, *ends)
        band(m, LIP if depth < .2 else DARK, outer, inside)
        if 1 <= level <= 6:
            for col in range(16, 24):
                m.surface[len(m.surface)-len(outer)+col] = (WHITE, True)
        outer = inside

    middle = [ends[0], *through[1:-1], ends[1]]
    for j in range(1, 12):
        p = (m.vertices[bottom[j]]+m.vertices[top[j]])*.5
        p.y += .25*(1-((j-6)/6)**2)
        m.vertices[middle[j]] = p
        store(middle[j], j, .5, .61)
    for j in range(12):
        for a, b in ((bottom, middle), (middle, top)):
            m.face((a[j], a[j+1], b[j+1], b[j]), DARK, True)

    # Il dorso della lingua scende con la mandibola e resta dietro l'arcata.
    rows = []
    section = [(1.93, -.63), (2.08, -.91), (2.31, -1.02), (2.64, -.91),
               (2.92, -.52), (2.69, -.27), (2.25, -.13), (2.04, -.27)]
    for j in range(2, 11):
        u = (j-6)/4
        x, y, z = (m.vertices[lower[j]]+m.vertices[upper[j]])*.5
        z -= .05*exp(-(u/.21)**2)+.99*u*u+.17*u
        section_row = []
        for d, h in section:
            store(len(m.vertices)+len(rows)*len(section)+len(section_row), j, .16, .822)
            section_row.append((x*.834, y+d-.13*u*u, z+h*(1-.49*u*u)))
        rows.append(section_row)
    m.loft(LIP, rows)
    return bindings


def move_mouth(channels, bindings):
    """Trasferisce a cavità, denti e lingua lo stesso gesto delle labbra."""
    for offsets in channels:
        zero = Vector()
        for i, lower, upper, blend, gain in bindings:
            if lower not in offsets and upper not in offsets:
                continue
            a = Vector(offsets.get(lower, zero))
            b = Vector(offsets.get(upper, zero))
            offsets[i] = a.lerp(b, blend)*gain


def head(m, delta, blink):
    # Le labbra appartengono alla stessa superficie del mento. Le righe centrali
    # scorrono verso il basso quando si apre la bocca, mentre i denti restano fermi.
    cols = 56
    rows = [143, 143.4, 144.6, 146.5, 147.6, 148.49, 148.898, 148.942,
            148.997, 149.24, 149.58, 150.25, 151, 151.4, 151.76, 152.01, 152.21, 152.71, 153.28, 154, 155.2, 156.5,
            158, 159.5, 161, 162, 164.5, 168, 171, 174, 175.8]
    start = len(m.vertices)
    for k, z in enumerate(rows):
        width, cy, depth = measures(z)
        for i in range(cols):
            a = (i-cols//2)*tau/cols
            if abs(i-cols//2) < 6 and z >= 151:
                idx = i-cols//2
                a = (1 if idx > 0 else -1)*(0, .085, .17, .245, .337, .476)[abs(idx)]
            x = width*sin(a)
            y = face_y(x, z) if cos(a) > 0 else cy-depth*cos(a)
            u = (i-cols//2)/6
            smile = exp(-(abs(u)/1.23)**6)
            jaw = max(0, cos(a))
            height = z
            motion = -(1.76+.167*k)*jaw if k <= 3 else 0
            if k <= 3:
                # I quattro anelli si allargano dietro il mento per salire
                # verso l'angolo mandibolare, lasciando passare la gola.
                radius, mid, back, rise = [(4.42, .16, 5.73, 2.24), (4.72, -.36, 5.76, 2.14),
                                           (5.24, -1.19, 5.79, 1.77), (5.9, -2.24, 5.87, .87)][k]
                x = radius*sin(a)
                if cos(a) > 0:
                    y = mid+(face_y(0, z)-mid)*jaw**(1.61-.193*k)
                    # Ruota la superficie sotto il mento senza appiattire
                    # il solco del labbro né cambiare l'apertura della bocca.
                    y += (.17, .18, .07, -.15)[k]*jaw**3
                else:
                    y = mid-(back-mid)*cos(a)
                height += rise*(1-cos(a))*.5
                motion *= jaw**.33
            if 4 <= k <= 11:
                w = max(0, 1-u*u)
                lift = min(1.0, u*u)*1.17 + .53*u
                height += lift*smile*(.42 if k in (4, 11) else 1)
                if 5 <= k <= 10 and abs(u) <= 1:
                    # I due margini rientrano insieme nella guancia. La
                    # distanza si riduce prima di calcolare la profondità.
                    pinch = u**4*.88
                    x = 7.15*sin(a)
                    height += (148.95-z)*pinch
                    height += (-.055, .024, 0, -.019, 0, 0)[k-5]*w
                    y = face_y(x, z+(148.95-z)*pinch+lift*smile*ease(abs(u)))
                ridge = (.36, .50, .54-.14*w, .54, .54-.11*w, .6, .50, .26)[k-4]
                # La curva si appiattisce oltre l'angolo del sorriso, senza
                # prolungare il solco sulla pelle della guancia.
                if 5 <= k <= 10:
                    ridge += (.54-ridge)*ease((abs(u)-.8)/.2)
                y -= ridge*smile*(.23+.77*w)
                y += .022*exp(-((abs(u)-1)/.29)**2-((k-7)/3.45)**2)
                if 8 <= k <= 10:
                    height += .048*w*exp(-((abs(x)-.85)/.62)**2)
                motion = (-2.50, -2.87, -2.92, -1.37, .105, .11, .069, .037)[k-4]*w**1.18
                motion -= .25*u*u*smile if abs(u) < 1.8 else 0
                if k <= 6:
                    motion -= (1-w)*jaw*(1.17 if k == 4 else .12)*ease((1.69-abs(u))/.79)
                if 5 <= k <= 10 and 1 < abs(u) < 1.8:
                    # Dopo l'angolo del labbro ridistribuire gli anelli sulla
                    # guancia. File troppo ravvicinate lasciano una piega obliqua.
                    spread = ease((1.8-abs(u))/.55)
                    middle = 148.95+lift*smile
                    end = rows[4 if k < 7 else 11]+.42*lift*smile
                    t = abs(k-7)/(3 if k < 7 else 4)
                    height += (middle+(end-middle)*t-height)*spread
                    x += (measures(height)[0]*sin(a)-x)*spread
                    y += (face_y(x, height)-y)*spread
            if abs(motion) > .0001:
                retreat = (.228, .211, .173, .214, .169, .172, .183)[k] if k <= 6 else .169
                delta[len(m.vertices)] = (0, -retreat*motion, motion)
            m.vertices.append(Vector((x, y, height)))
    for k in range(len(rows)-1):
        for i in range(cols):
            a = start + k*cols + i
            b = start + k*cols + (i+1) % cols
            slot = SKIN
            if cols//2-6 <= i < cols//2+6:
                if k in (6, 7):
                    continue
                if k in (5, 8):
                    slot = LIP
            m.face((a, b, b+cols, a+cols), slot, True)
    m.face(range(len(m.vertices)-cols, len(m.vertices)), SKIN)
    m.jaw_rim = list(range(start, start+cols))
    bindings = oral_cavity(m, start, cols)
    for s in (-1, 1):
        nostril = len(m.vertices)
        # La narice affiora appena, in ombra sotto l'ala del naso.
        egg(m, LIP, s*1.434, face_y(1.434, 152.02)+.13, 152.02, .344, .265, .112, 12, 6)
        for index in range(nostril, len(m.vertices)):
            m.expressions.setdefault("NasoArricciato", {})[index] = (.084*s, -.08, .31)
        ear(m, s)
        eye(m, s, blink)
    facial_shapes(m, start, cols, rows, delta)
    move_mouth([delta, *m.expressions.values()], bindings)


def close_patch(m, start, columns, rows, slot, depth, blink):
    """Dai spessore alla griglia di un occhio, anche quando si abbassa la palpebra."""
    count = columns*rows
    for i in range(start, start+count):
        m.vertices.append(m.vertices[i]+Vector((0, depth, 0)))
        if i in blink:
            blink[i+count] = blink[i]
    for i in range(columns-1):
        for j in range(rows-1):
            p = start+count+i*rows+j
            m.face((p, p+1, p+1+rows, p+rows), slot)
    rim = (list(range(0, count, rows)) + list(range(count-rows+1, count))
           + list(range(count-rows-1, 0, -rows)) + list(range(rows-2, 0, -1)))
    for i, j in zip(rim, rim[1:]+rim[:1]):
        a, b = start+i, start+j
        m.face((a, a+count, b+count, b), slot)


def brow(m, s):
    """Arcata appiattita, con leggere solcature modellate lungo il pelo."""
    rings = []
    for i in range(25):
        t = i/24
        x = 1.74+6.41*t
        z = 165.05-1.08*t-1.91*t**3+(.19 if s > 0 else -.42)*(1-t)
        edge = (.19+.81*ease(t/.105))*(1-.91*ease((t-.793)/.207))
        radius = edge*(.951-.335*t*t+.076*sin(7*t))
        row = []
        for j in range(16):
            a = -s*tau*j/16
            ridge = .074*sin(3*pi*sin(a)+1.2*t+.45*s)*max(0, cos(a))
            u = s*(x+(.17+.37*t*t)*radius*sin(a))
            h = z+radius*sin(a)
            row.append((u, face_y(u, h)-.202-radius*(.632*cos(a)+ridge), h))
        rings.append(row)
    m.loft(HAIR, rings)


def eye(m, s, blink):
    """Palpebra, occhio e pupilla condividono la curvatura del viso."""
    center = 4.6*s
    z = 159.25 + (.04 if s < 0 else -.046)

    def surf(u, v, bias=0):
        x = center+u
        bulge = .98*max(.03, 1-(u/3.05)**2-(v/2.5)**2)
        return x, face_y(x, z+v)-bulge-bias, z+v

    def lid(u):
        return .29-.13*s*u-.047*u*u+.058*s

    # La piega superiore e il bordo umido sono ricavati nella palpebra
    # stessa. I pesi descrivono anche come si distende quando alza lo sguardo.
    slots = (SKIN, SKIN, SKIN, SKIN, WHITE, WHITE, HAIR, SKIN, SKIN, SKIN, SKIN)
    opening = (0, .01, .02, .03, .04, .52, 1, 1, .73, .59, .47, .03)
    stride = len(opening)
    n = 24
    lid_start = start = len(m.vertices)
    for i in range(n+1):
        t = 2*i/n-1
        u = 2.72*t
        arc = max(.002, 1-t*t)**.599
        top = lid(u)
        bottom = top-2.02*arc
        line = top-1.63*arc
        # I tre anelli della sclera rientrano sotto il bordo della palpebra.
        opened = [(bottom-1.31*arc, -.27), (bottom-1.09*arc, .001),
                  (bottom-.74*arc, .113), (bottom-.22*arc, .168), (bottom, .068),
                  ((bottom+top)/2, 0), (top, .078), (top+.216*arc, .265),
                  (top+1.06*arc, .411), (top+1.58*arc, .29),
                  (top+1.76*arc, .067), (top+2.49*arc, -.345)]
        closed = [opened[0], (line-1.26*arc, -.19), (line-.71*arc, .13),
                  (line-.26*arc, .21), (line-.04*arc, .061), (line-.02*arc, -.048),
                  (line, .07), (line+.182*arc, .382), (top+.27*arc, .59),
                  (top+1.43*arc, .35), (top+1.69*arc, .071), opened[-1]]
        for (v, offset), (h, bias) in zip(opened, closed):
            p = Vector(surf(u, v, offset))
            blink[len(m.vertices)] = Vector(surf(u, h, bias))-p
            m.vertices.append(p)
        if i:
            for j, slot in enumerate(slots):
                a = start+(i-1)*stride+j
                m.face((a, a+stride, a+stride+1, a+1), slot, True)
    close_patch(m, start, n+1, stride, SKIN, .55, blink)
    # L'iride si arresta sotto la palpebra. Un piccolo punto luce rimane leggibile a distanza.
    pupils = []
    # Un sottile anello scuro separa l'iride castana dalla sclera.
    for slot, r, h in ((DARK, 1.18, .092), (HAIR, 1.04, .135), (DARK, .694, .187)):
        start = len(m.vertices)
        pupils.append((start, r, h))
        for i in range(13):
            t = (i/6-1)*.997
            u = t*r+.16
            d = r*sqrt(1-t*t)
            low = -.03-d
            high = min(lid(u), -.03+d)
            for v in (low, (low+high)/2, high):
                m.vertices.append(Vector(surf(u, v, h)))
            if i:
                for j in (0, 1):
                    a = start+(i-1)*3+j
                    m.face((a, a+3, a+4, a+1), slot, True)
        close_patch(m, start, 13, 3, slot, .07, blink)
    highlight = len(m.vertices)
    egg(m, WHITE, *surf(.32, .021, .237), .146, .095, .142, 9, 6)
    for index in range(highlight, len(m.vertices)):
        blink[index] = (0, .34, 0)
    eyebrow = len(m.vertices)
    brow(m, s)
    # I canali destro e sinistro usano lo stesso riferimento anatomico
    # delle mani. La chiusura singola sostituisce quella comune sul lato.
    side = "_L" if s > 0 else "_R"
    m.expressions["OcchioChiuso"+side] = {i: blink[i] for i in range(lid_start, eyebrow) if i in blink}
    for name, lift, angle, shift in (("SopracciglioAlto", 1.14, -.31, 0),
                                     ("SopracciglioBasso", -.79, .58, -.28)):
        offsets = m.expressions[name+side] = {}
        for i in range(eyebrow, len(m.vertices)):
            x, _, h = m.vertices[i]
            t = (abs(x)-4.5)/3.3
            dz = lift+angle*t
            dx = s*shift*(1-.6*t)
            dy = face_y(x+dx, h+dz)-face_y(x, h)
            offsets[i] = (dx, dy, dz)

    # La curva della palpebra taglia l'iride anche ai lati. L'iride,
    # la pupilla e il punto di luce scorrono sulla stessa superficie.
    for name, dx, dz, lift in (("Sguardo_L", .73, 0, 0), ("Sguardo_R", -.73, 0, 0),
                                ("SguardoSu", 0, .37, .34), ("SguardoGiu", 0, -.45, -.22),
                                ("OcchioSpalancato"+side, 0, 0, .94)):
        offsets = m.expressions.setdefault(name, {})
        if lift:
            for j in range((n+1)*stride):
                i = lid_start+j
                u = m.vertices[i].x-center
                a = max(.002, 1-(u/2.72)**2)**.599
                rise = lift*a*opening[j % stride]
                v = m.vertices[i].z-z
                dy = surf(u, v+rise)[1]-surf(u, v)[1]
                offsets[i] = offsets[i+(n+1)*stride] = (0, dy, rise)
        for start, r, h in pupils:
            for j in range(13):
                t = (j/6-1)*.997
                u = t*r+.16+dx
                d = r*sqrt(1-t*t)
                low = -.03-d+dz
                cap = lid(u)+lift*max(.002, 1-(u/2.72)**2)**.599
                high = max(low+.026, min(cap, -.03+d+dz))
                for k, v in enumerate((low, (low+high)/2, high)):
                    i = start+j*3+k
                    offsets[i] = offsets[i+39] = Vector(surf(u, v, h))-m.vertices[i]
        glint = Vector(surf(.32+dx, .021+dz, .237))-Vector(surf(.32, .021, .237))
        for i in range(highlight, eyebrow):
            offsets[i] = glint


def hair(m):
    shapes = {name: {} for name in ("HairFringe", "HairCrest", "HairNape", "HairSide")}

    def bend(indices, centers, name, direction, degrees):
        # La prima sezione resta cucita. Ruota la tangente e trasporta
        # l'anello lungo l'arco per conservare lunghezza e volume in punta.
        axis = (centers[-1]-centers[0]).cross(Vector(direction))
        if axis.length < .001:
            return
        angle = math.radians(degrees)
        lengths = [(b-a).length for a, b in zip(centers, centers[1:])]
        total, arc = sum(lengths), 0.
        pos = centers[0].copy()
        for j, length in enumerate(lengths, 1):
            arc += length
            swing = Quaternion(axis, angle*ease((arc-.5*length)/total))
            pos += swing @ (centers[j]-centers[j-1])
            roll = Quaternion(axis, angle*ease(arc/total))
            for k in indices[j]:
                vertex = m.vertices[k]
                offset = pos + (roll @ (vertex-centers[j])) - vertex
                offset.x *= 1.052  # come fit sulla testa
                shapes[name][k] = offset

    # La massa di base segue il cranio. Le ciocche sono schiacciate radialmente,
    # larghe sulle tempie e corte alla nuca, con punte sollevate alla sommità.
    rows = []
    for j in range(10):
        row = []
        for i in range(40):
            a = tau*i/40
            t = j/9
            bottom = 159.5 + 9.5*cos(a) + 1.4*cos(2*a) + .42*sin(3*a)
            z = bottom + t*(176.8-bottom)
            width, cy, depth = measures(min(z, 175.8))
            extra = .4 + 1.54*sin(pi*t) - 2.45*t**16
            extra += (.26*sin(9*a+4*t) + .14*sin(17*a+6*t))*sin(pi*t)
            row.append(((width+extra)*sin(a), cy+.36-(depth+extra)*cos(a)+1.2*max(0, -cos(a))*(1-t), z))
        rows.append(row)
    m.loft(HAIR, rows)

    def lock(*path, thickness=.68):
        points = [Vector(v) for v in path]
        # La faccia esterna della ciocca ha più punti per i segni della stecca.
        # Seguono la curva, si spengono in punta e restano nella stessa superficie.
        broad = max(p.w for p in points) > 1.65
        # Ammorbidisce le svolte anche nell'FBX, prima della suddivisione del ritratto.
        if broad:
            path = points
            points = [path[0]]
            for i, p in enumerate(path[1:-1], 1):
                points.append((path[i-1]+p)/2)
                points.append((path[i-1]+6*p+path[i+1])/8)
            points.extend(((path[-2]+path[-1])/2, path[-1]))
        angles = ((0, 30, 60, 90, 120, 150, 180, 207, 225, 238, 247, 255,
                   263, 275, 288, 297, 305, 314, 332) if broad else range(0, 360, 30))
        phase = .23*points[1].x + .42*points[1].y
        sections = []
        for i, p in enumerate(points):
            axis = (points[min(i+1, len(points)-1)].xyz-points[max(0, i-1)].xyz).normalized()
            radial = p.xyz-Vector((0, 0, 163))
            if i == 0:
                u = axis.cross(radial).normalized()
            v = axis.cross(u).normalized()
            u = v.cross(axis)
            row = []
            t = i/(len(points)-1)
            for degrees in angles:
                a = math.radians(degrees)
                cut = 0
                if broad:
                    a += .17*sin(pi*t+phase)*sin(pi*t)
                    cut = (.166 if degrees == 255 else .081 if degrees == 297 else 0)*sin(pi*t)
                twist = i*.5 if broad else i
                r = p.w*(1+.07*sin(5*a-.24*twist)+.055*cos(3*a+.28*twist)-cut)
                row.append(p.xyz+r*(u*cos(a)+thickness*v*sin(a)))
            sections.append(row)
        # La punta resta schiacciata come la ciocca. Chiuderla con un piano
        # lascia un disco in controluce. Il raccordo si accorcia dove il
        # profilo è già molto rastremato, soprattutto dietro le orecchie.
        end = points[-1]
        slope = (points[-2].w-end.w)/(end.xyz-points[-2].xyz).length
        reach = end.w/(.96+1.24*slope)
        pole = end.xyz+axis*reach
        # Meridiano quadratico con tangente orizzontale in sommità.
        middle = end.xyz+axis*(.75*reach)
        scale = .75-.5*slope*reach/end.w
        sections.append([middle+(v-end.xyz)*scale for v in sections[-1]])
        previous = ring(m, sections[0])
        indices = [previous]
        m.face(reversed(previous), HAIR)
        for row in sections[1:]:
            current = ring(m, row)
            indices.append(current)
            band(m, HAIR, previous, current)
            previous = current
        tip = len(m.vertices)
        m.vertices.append(pole)
        for j, index in enumerate(previous):
            m.face((index, previous[(j+1) % len(previous)], tip), HAIR, True)
        if m.portrait:
            return
        indices.append([tip])
        centers = [p.xyz.copy() for p in points] + [middle, pole]
        # Separare la frangia dalle punte alte e dalla nuca lascia intatta
        # la calotta. I piccoli ciuffi in cima piegano di più al vento.
        if pole.z > 175:
            bend(indices, centers, "HairCrest", (.25, 1, .32), 46 if not broad else 32)
        elif pole.y < 0 and pole.z > 160:
            bend(indices, centers, "HairFringe", (.08, -.34, 1), 32+4*sin(phase))
        elif pole.y > 0 and pole.z < 164:
            bend(indices, centers, "HairNape", (0, 1, .6), 24+5*sin(phase))
        else:
            bend(indices, centers, "HairCrest", (0, 1, .92), 26+6*cos(phase))
        bend(indices, centers, "HairSide", (1, 0, 0), 16 if pole.z > 164 else 10)

    for s in (-1, 1):
        def side(*path):
            lock(*[(s*x, y, z, r) for x, y, z, r in path])

        side((7, -5, 170, 1.8), (9.1, -5, 166, 2.3), (9.92, -4.51, 162.8, 1.83),
             (9.67, -4.23, 159.8, 1.21), (9.46, -3.72, 157.1+.19*s, .87),
             (9.24, -3.25, 156.62+.19*s, .38))
        # Ciocche dietro l'orecchio e lungo la nuca.
        side((9, 1, 167, 1.8), (10.45, 2, 162.8, 2.65), (9.8, 3.2, 158.3, 2.7),
             (9.05, 3.65, 153.7, 2.1), (9.42, 4.25, 151.4+s*.57, 1.23),
             (9.8, 4.91, 151.04+s*.57, .39))
        side((6, 8, 163, 2), (7.5, 7.85, 159.1, 3.04), (6.2, 7.8, 154, 2.94),
             (5.49+s*.51, 6.46, 150.8, 2.14), (6.21+s*.62, 6.62, 149.26+s*.58, 1.22),
             (6.98+s*.61, 7.55, 148.99+s*.58, .46))
        side((2.3, 9.6, 165, 2), (3.4, 11, 159, 3.54), (2.1+s*.57, 10.1, 154, 3.08),
             (2.31+s*.93, 8.49, 150, 2.32), (2.39+s*.64, 8.39, 148.83+s*.58, 1.42),
             (2.56+s*.19, 9.42, 148.04+s*.58, .53))
        side((5, 6, 170, 2.36), (9.1, 6.2, 166, 3.5), (9.26, 6.88, 161, 3.57),
             (7.41+s*.48, 8.38, 156.5+s, 2.45), (7.71+s*.55, 8.72, 153.29+s, .48))
        side((0, 8, 173, 1.5), (3.65, 10.6, 168, 3.4), (5+s*.32, 11.4, 163, 3.4),
             (4+s*.65, 11.65, 158+s*.84, 2.61), (3.14+s, 11.5, 155.29+s, .55))
        side((3, -1.6, 174, 2), (7.9, -1.2, 172, 3.9), (10.3, -.9, 168, 3.81),
             (11.4, .44, 164.58, 2.54), (12.7, 2.2, 162.55+s, .53))
        side((2, 2.4, 175.55, 1.4), (7, 3.4, 174, 3.44), (10.6, 4.21, 170, 3.86),
             (11.73, 5.5, 165.12, 2.29), (12.45, 7.46, 163.85+s*.61, 1.13),
             (12.97, 8.92, 163.95+s*.61, .38))
        side((1, 1, 175.13, 1.4), (4, 6, 174.35, 3.66), (8.9, 8.35, 171.45, 3.52),
             (11, 9.1, 169, 2.34), (11.91, 10.3, 168.69+s*.7, 1.34),
             (12.76, 11.74, 169.18+s*.83, .4))
    # Il vortice sul retro è sfalsato rispetto alla riga e al ciuffo sulla fronte.
    lock((-1.7, 1.7, 175.12, 1.79), (2.92, 3.51, 175.79, 2.59),
         (6.95, 4.42, 174.86, 2.49), (9.67, 4.86, 173.14, 1.65),
         (11.72, 5.45, 173.14, .35))
    lock((1.3, 1.6, 174.7, 1.6), (-2.47, 6.87, 174.35, 3),
         (-5.85, 10.38, 170.25, 3.24), (-6.89, 11.48, 165.64, 2.72),
         (-6.12, 12.21, 161.89, .41))
    lock((-.5, 3, 174.2, 1.74), (3.53, 7.09, 174, 2.96), (6.44, 9.72, 171, 3.02),
         (8.1, 11.41, 167.28, 2.25), (10.26, 11.89, 165.69, .43))
    lock((-1, 0, 174, 2.1), (-2, 5.8, 175, 3.53), (-.68, 10, 171.2, 4.27),
         (1.35, 12.32, 166.76, 2.76), (.04, 13.4, 162, .53))
    lock((2.61, 9.93, 166.8, 1.77), (.67, 12.04, 162.53, 2.83),
         (-1.09, 12.34, 158.72, 2.2), (-2.67, 12.4, 155.91, .48))
    lock((3, -3, 174.44, 2.6), (-3.54, -.32, 176.22, 3.36), (-7.68, 2, 175, 3.32),
         (-10.5, 3.6, 174.32, 1.6), (-12, 4.2, 176, .52))
    lock((2, -4, 174, 1.84), (1, 0, 176, 2.66), (-1, 3.25, 177.28, 1.81),
         (-3.41, 4, 178.4, 1.23), (-3.81, 4, 179.85, .4))
    lock((3, -7, 172.42, 1.01), (4, -5, 176, 1.35), (4.1, -5.3, 178.51, 1),
         (3.32, -5.5, 179.88, .33))
    lock((3, -6.5, 172.25, 1.3), (5.4, -5.71, 175.41, 1.54),
         (7.1, -4.1, 176.72, .97), (9.12, -3, 176.32, .36))
    # La riga cade a destra, due frange sfalsate interrompono l'attaccatura.
    lock((2, -5.5, 173.12, 1.1), (-2.4, -5.6, 175.07, 3.38), (-7.1, -5.23, 173.7, 3.9),
         (-11.63, -3.2, 171.23, 2.54), (-14.83, -.64, 171.9, .47))
    lock((.88, -7.5, 172.1, 1.46), (-4, -9.6, 173.02, 3.74), (-8.47, -8.7, 170.06, 3.52),
         (-10.52, -6.35, 164.8, 2.84), (-12.92, -4.6, 162.6, .56))
    lock((4.12, -5.6, 172.73, 1.22), (7.44, -6.4, 173.14, 3.12), (10.34, -5.2, 170.64, 3.35),
         (12.83, -3.7, 167.74, 2.3), (14.92, -1.03, 168.41, .42))
    lock((2.45, -8, 171.84, 1.14), (5.7, -9.95, 172.12, 3.06), (7.81, -9.1, 168.36, 3.08),
         (9.97, -7.82, 166.31, 2), (12.43, -6.8, 166.13, .52))
    lock((3.72, -7.17, 172.55, 1.5), (.31, -10.21, 174.71, 2.62), (-3.85, -10.2, 174.2, 2.7),
         (-6.77, -9.51, 173.53, 1.88), (-8.02, -8.77, 174.48, .51))
    lock((2.9, -9.42, 172.12, 1.36), (.5, -11.81, 172.33, 2.53), (-2.5, -12.06, 170.1, 2.63),
         (-4.2, -11.55, 167.94, 1.84), (-5.05, -11.43, 167.2, .61), thickness=.82)
    lock((2.1, -9.07, 171.52, .9), (3.25, -11.34, 171.61, 2.53), (5.12, -11.3, 169.53, 2.07),
         (6.3, -10.83, 166.84, 1.36), (6.95, -10.42, 166.04, .52))
    return shapes


# Il secondo elemento di ogni quota è la semilarghezza. L'ultimo misura
# l'apertura davanti, dal piccolo spacco sull'orlo fino al collo a scialle.
COAT = [
    (71.12, 17.27, 11.76, 2.97), (71.61, 17.62, 12.03, 2.85), (73, 17.81, 12.21, 2.7),
    (76.8, 17.88, 12.53, 2.14), (77.4, 17.91, 12.59, 2.04), (78.6, 18.42, 13.09, 1.91),
    (81, 18.99, 13.35, 1.60), (87, 18.84, 13.36, 1.09), (93, 18.62, 12.96, .57),
    (100, 17.42, 12.14, 0), (106, 16.56, 11.62, 0), (113, 15.92, 11.42, 0),
    (117, 15.78, 11.55, 1.53), (121, 16.31, 11.68, 4.05), (125, 16.58, 11.61, 6.05),
    (129, 16.92, 11.28, 7.68), (133, 16.78, 10.36, 8.44),
    (135.6, 15.32, 9.24, 9.02), (137, 12.74, 8.49, 9.09), (139.3, 7.18, 7.74, 7.44),
]
WOOD, PATCH = "MI_Legno", "MI_Suola"


def interpolate(profile, z):
    for a, b in zip(profile, profile[1:]):
        if z <= b[0]:
            return [x+(y-x)*(z-a[0])/(b[0]-a[0]) for x, y in zip(a[1:], b[1:])]
    return profile[-1][1:]


def cloth(m, rows, columns, courses, rib=False, cyclic=True):
    # Il ritratto e le coordinate UV usano lo stesso cartamodello.
    m.panels.append((rows, columns, courses, rib, cyclic))


def fabric_loft(m, slot, rows, columns, courses, rib=False, trim=0):
    start = len(m.vertices)
    m.loft(slot, rows)
    n = len(rows[0])
    grid = [list(range(i, i+n)) for i in range(start, len(m.vertices), n)]
    cloth(m, grid[trim:len(grid)-trim], columns, courses, rib)
    return grid


def drape(x, z, back):
    # Dall'ascella due pieghe oblique si attenuano sul petto.
    u = abs(x)
    s = 1 if x > 0 else -1
    underarm = exp(-((u-13.5)/4.3)**2-((z-114.2)/7)**2)
    raised = .83 if s > 0 else 1.21
    fold = raised*underarm*sin((z-.74*u)*.91-s*.86)
    # Tasche e peso della lana fanno avanzare l'orlo. Sul dorso il tessuto
    # rientra all'altezza della cintura e tende in diagonale tra le scapole.
    tuck = exp(-((z-85)/10.5)**2)
    fullness = (.46*sin(.84*x+.08*z)+.27*sin(1.33*x-.17*z))*tuck
    rib = .32*exp(-((u-11)/6)**2)*sin(.61*x+.17*z)*exp(-((z-104)/17)**2)
    rise = (.69*sin(x*.245+1.71)+.52*s)*min(1, u/9)*exp(-((z-77)/17)**2)
    # La maglia si raccoglie sopra l'orlo a coste e si tende
    # verso la tasca destra. Le pieghe terminano ad altezze diverse.
    side = exp(-((u-13.6)/4.5)**2)
    gather = side*(.79*exp(-((z-81-1.6*s)/3.2)**2)-.66*exp(-((z-88+.41*x)/3.8)**2))
    drag = .67*exp(-((z-98+.54*x)/6)**2)*sin(x*.6-z*.19)
    # Un piccolo sbuffo sopra l'elastico e la tensione in diagonale delle tasche.
    l = z-80.2-.22*u+.72*s
    roll = (.98*exp(-(l/2.71)**2)-.48*exp(-((l-3.85)/2.13)**2))*min(1., u/7)
    diagonal = z-96.7+.51*u+.77*s
    pleat = .68*exp(-(diagonal/3.2)**2)*min(1., u/10)
    return fold+fullness+rib+gather+drag+roll-pleat+(.39*tuck if back else 0), rise


def coat_point(x, z, back=False, offset=0):
    a, b, _ = interpolate(COAT, z)
    y = b*sqrt(max(.001, 1-(x/a)**2))
    roll, rise = drape(x, z, back)
    return Vector((x, (1 if back else -1)*(y+offset+roll*y/b), z+rise))


def button(m, x, z, depth):
    center = coat_point(x, z, False, depth+.448)
    start = len(m.vertices)
    rows = []
    for r, h in [(1.48, -.97), (1.77, -.18), (1.79, .29), (1.57, .51),
                 (1.33, .53), (1.19, .25), (.92, .23)]:
        rows.append([center+Vector((r*.908*cos(tau*j/24), -h, r*.908*sin(tau*j/24))) for j in range(24)])
    m.loft("MI_Noce", rows)
    for s in (-1, 1):
        for k in (-1, 1):
            egg(m, DARK, *(center+Vector((s*.44, -.235, k*.44))), .225, .055, .225, 8, 4)
        m.tube("MI_Camoscio", [(*(center+Vector((.44*t, -.265-.14*(1-t*t), s*.44*t))), .103)
                       for t in (-1, 0, 1)], 7)
    m.buttons.append((start, [v-center for v in m.vertices[start:]]))


def pocket(m, s):
    rows = []
    for z, half, rise in [(78.1, 3.89, .41), (78.44, 5.21, .94), (79.6, 5.92, 1.63),
                          (82, 6.18, 2), (89, 6.13, 2.04), (91.32, 6.18, 2.17),
                          (91.7, 6.27, 2.39), (93.9, 6.52, 2.42), (94.48, 6.39, 2.18)]:
        row = []
        for i in range(32):
            a = tau*i/32
            u = sin(a)
            x = s*12.89+half*u*.817
            h = z-.19*s*u+.23*sin(u*3.1+s)+s*.38-1.49*max(0, cos(a))
            weight = max(0, cos(a))**.74
            bulge = (.86*rise+.53+.28*sin(6.7*u+.17*z))*weight-.49
            if s > 0:
                bulge += (2.44 if m.portrait else .52)*weight*exp(-((h-91.24)/6.89)**2)
            row.append(coat_point(x, h, offset=bulge)-Vector((0, .45, 0)))
        rows.append(row)
    start = len(m.vertices)
    # Il bordo gira all'interno. Il fondo della fodera resta sopra la
    # cucitura inferiore della tasca, lasciando libera l'apertura in alto.
    outside = len(rows)
    for j in range(outside-1, 1, -1):
        inside = []
        for i, point in enumerate(rows[j]):
            a = tau*i/32
            margin = .24 if j == outside-1 else .36
            inside.append(point+Vector((-.20*sin(a), margin*cos(a), .15 if j == outside-1 else .05)))
        rows.append(inside)
    m.loft(SHIRT, rows)
    if s > 0 and m.portrait:
        # La mano tende la tasca solo durante il saluto. La costa superiore
        # si allarga sulle nocche e il fondo resta cucito al pannello.
        for j in range(len(rows)):
            for i in range(32):
                a = tau*i/32
                level = min(j, 2*outside-1-j)
                stretch = ease((level-1)/3)*max(0., cos(a))**.48
                rise = 1.58*ease((level-4)/3)
                # Il mignolo porta verso l'esterno la cucitura sul fianco.
                # Anche la fodera accompagna la mano lungo il bordo.
                rim = ease((level-1)/2)
                spread = Vector((1.91*sin(a), -1.72*max(0., sin(a)), .27))*rim
                m.gesture[start+32*j+i] = spread+Vector((.56*sin(a), -3.17, rise-.26))*stretch
    grid = [[start+32*j+i%32 for i in range(-8, 9)] for j in range(len(rows))]
    cloth(m, grid[:6], 13, 14, cyclic=False)
    cloth(m, grid[5:outside], 12, 3, True, False)


def shawl(m):
    # Due bande a coste sul davanti che si arrotolano intorno alla nuca.
    halves = []
    for s in (-1, 1):
        rows = []
        path = []
        for z, a, b, opening in COAT:
            x = s*opening
            if z < 94:
                x = s*(.96*opening+.05+.49*exp(-((z-86)/4.3)**2))
            if z > 114:
                x = s*(opening-.22)
            extra = max(0, min(1, (z-111)/17))
            depth = (.43 if s < 0 else 1.08) + .23*extra
            if z > 114:
                depth = 1.12 + .48*extra
            if z > 137:
                continue
            center = coat_point(x, z, offset=depth)
            center.x += .30*sin(.18*z-.8)*min(1, max(0, (z-109)/11))
            path.append((center, 1.68+.72*extra, .48+.26*extra))
        path.extend([(Vector((s*8.82, -6.16, 137.95)), 2.69, .79),
                     (Vector((s*8.72, -3.63, 138.97)), 2.84, .89),
                     (Vector((s*8.58, 0, 139.36)), 3.17, .99)])
        for j in range(1, 10):
            a = j*pi/18
            path.append((Vector((s*8.58*cos(a), 8.82*sin(a), 139.36-.61*sin(a))), 3.17, 1.02))
        right = Vector((1, 0, 0))
        for i, (p, width, height) in enumerate(path):
            tangent = (path[min(len(path)-1, i+1)][0]-path[max(0, i-1)][0]).normalized()
            # Il collo si ripiega all'esterno in alto e si appoggia sulle spalle.
            roll = min(1., max(0., (p.z-129)/9.3))
            a = max(0, i-len(path)+10)*pi/18
            right = Vector((cos(a), s*sin(a), -s*2.3*roll**1.4))
            if i == len(path)-1:
                tangent = Vector((-s, 0, 0))
            front = right.cross(tangent).normalized()
            right = tangent.cross(front)
            row = []
            for j in range(16):
                a = tau*j/16
                row.append(p+right*width*sin(a)+front*height*(cos(a)+.11*sin(a)**2))
            rows.append(row)
        halves.append(rows)
    # La costa continua da un lembo all'altro, anche al centro della nuca.
    continuous = halves[0][:-1]+[[r[-i % 16] for i in range(16)] for r in reversed(halves[1])]
    first = len(m.faces)
    fabric_loft(m, SHIRT, continuous, 11, 144, "cross")
    m.placket = m.faces[first:]
    for x, z, depth in [(.04, 111.36, 2.19), (.03, 98.34, 2.18), (-1.75, 85.48, 1.81), (-2.43, 74.4, 1.44)]:
        button(m, x, z, depth)
    for z in (74.7, 85.61):
        x = interpolate(COAT, z)[-1]*.91+.05+.49*exp(-((z-86)/4.3)**2)
        m.tube(PATCH, [(*coat_point(x+t, z+.092*t, offset=2.04), r)
                       for t, r in [(-1, .107), (0, .244), (1, .107)]], 7)


def sweater(m):
    grid = []
    count = 64
    cuts = (12, 44)
    holes = [i+j for i in cuts for j in range(1, 8)]
    gaps = [i+j for i in cuts for j in range(8)]
    for z, a, b, opening in COAT:
        row = []
        for i in range(count):
            angle = tau*(i-count//2)/count
            x, y = a*sin(angle), -b*cos(angle)
            front = cos(angle) > 0
            gap = max(0, opening-1.42)
            if front and z >= 94 and abs(x) < gap:
                y += .89
            roll, rise = drape(x, z, not front)
            y -= roll*cos(angle)
            x += (.63*sin(4*angle+.45*z)+.48*cos(.18*z))*sin(angle)**5*exp(-((z-97)/16)**2)
            h = z+rise+.27*sin(angle*3+.07*z)*sin(angle)**2
            # La maglia chiara scende sotto la costina, seguendo la curva del collo.
            if z > 137:
                h -= 1.52*sin(angle)**4
            if front and z >= 129:
                v = max(0, 1-(x/8.2)**2)
                weight = v*min(1, (z-129)/10.3)
                h -= 4.93*weight
                y -= 1.55*weight
            row.append((x, y, h))
        current = ring(m, row, holes if 117 < z < 137 else ())
        if grid:
            for i, p in enumerate(current):
                if 117 < z <= 137 and i in gaps:
                    continue
                j = (i+1) % count
                center = abs((row[i][0]+row[j][0])/2)
                slot = SHIRT
                if row[i][1] < 0 and center < (5.83 if z > 137 else opening-(1.45 if z >= 116 else 1.03)):
                    slot = WHITE if z >= 116 else PANTS
                m.face((grid[-1][i], grid[-1][j], current[j], p), slot, True)
        grid.append(current)
    m.face(current, WHITE)
    # L'orlo risvolta verso l'interno del capo. Chiudere direttamente il
    # girovita deformato genera triangoli lunghi visibili da sotto.
    bottom = grid[0]
    m.hem = []
    for _ in range(3):
        inner = ring(m, [m.vertices[i] for i in bottom])
        band(m, SHIRT, inner, bottom)
        m.hem.append(inner)
        bottom = inner
    m.face(reversed(bottom), SHIRT)
    m.slit = [row[30:35] for row in grid[:7]]
    # Lo scalfo è un'apertura nella stessa superficie del busto. Il bordo
    # comune alla manica descrive la salita dall'ascella all'acromion.
    rims = {}
    for s, i in zip((-1, 1), cuts):
        rim = (grid[12][i:i+9]+[r[i+8] for r in grid[13:18]]
               +grid[18][i:i+9][::-1]+[r[i] for r in grid[17:12:-1]])
        for j, index in enumerate(rim):
            a = tau*(j+3)/28
            m.vertices[index] = Vector((s*(15.16-1.05*sin(a)-1.18*cos(a)**2),
                                        -s*5.96*cos(a), 125.34-8.68*sin(a)))
        rims[s] = rim

    m.body = [v for row in grid for v in row if v is not None]
    m.seams = [v for rim in rims.values() for v in rim]
    # Regge la maglia anche in corrispondenza del dorso della spalla.
    m.shoulders = {s: grid[19][i:i+9][::-1] for s, i in zip((-1, 1), cuts)}
    cloth(m, grid[:5], 65, 6, "hem")
    cloth(m, [r[23:42] for r in grid[11:]], 47, 49, "vest", False)
    cloth(m, [r[20:45] for r in grid[4:]], 27, 49, "body", False)
    cloth(m, [r[52:]+r[:13] for r in grid[4:]], 27, 49, "back", False)
    for i in cuts:
        cloth(m, [r[i:i+9] for r in grid[4:13]], 8, 32, False, False)

    # Bordo a coste della maglia avorio, più basso sul davanti.
    collar = []
    for z, w, d in [(135.92, 7.96, 8.53), (136.71, 7.91, 10.24), (137.7, 7.79, 10.12),
                    (138.08, 7.42, 9.53), (138.27, 6.17, 6.19)]:
        collar.append([(x, .59*y if y > 0 else y, z+.268*min(0, y)+.008*x*x)
                       for x, y, _ in oval(0, 0, z, w, d, 40)])
    fabric_loft(m, WHITE, collar, 59, 4, "ivory")
    shawl(m)
    for s in (-1, 1):
        pocket(m, s)
    return rims


def patch(m, center, across, up, normal, width, height, shape, bend, slot=PATCH, surface=None):
    # Punto a sopraggitto. L'ago entra nella toppa e ritorna nel tessuto,
    # con passo e inclinazione leggermente diversi a ogni punto.
    def sample(t, r, h):
        u, v = cos(t), sin(t)
        factor = (abs(u)**(2/shape)+abs(v)**(2/shape))**(-shape/2)
        x, z = width*r*u*factor, height*r*v*factor
        if surface:
            return surface(x, z, h)
        lift = h-bend*x*x-.008*z*z+.043*sin(2.1*x+.75*z)
        return center+across*x+up*z+normal*lift

    rows = []
    for r, h in [(.22, -.8), (.91, -.6), (1, .07), (.986, .24), (.82, .29), (.48, .31), (.1, .34)]:
        rows.append([sample(tau*i/64, r, h) for i in range(64)])
    # La parametrizzazione della gamba destra è specchiata. Ricava il
    # verso dal rilievo della toppa per mantenere il diritto all'esterno.
    dx = sample(.0, .5, 0)-sample(pi, .5, 0)
    dz = sample(pi/2, .5, 0)-sample(-pi/2, .5, 0)
    if dx.cross(dz).dot(sample(0, 0, 1)-sample(0, 0, 0)) < 0:
        rows = [row[::-1] for row in rows]
    m.loft(slot, rows)
    distance = 0
    for i in range(720):
        t = i*tau/720
        if distance >= 1.03+.086*sin(i):
            step = .023*sin(3.43*i)
            path = []
            for u, r, h in [(0, .878, .15), (.2, .913, .44), (.6, 1.011, .41), (1, 1.091, -.3)]:
                path.append((*sample(t+step*u, r, h), .092))
            m.tube("MI_Camoscio", path, 6)
            distance = 0
        distance += (sample(t, .97, .34)-sample(t+tau/720, .97, .34)).length


def sleeve(m, s, rim):
    def tuck(d, width):
        v = d/width
        return .83*exp(-((v+1.39)/1.31)**2)-exp(-v*v)

    rows = []
    sections = [
        (17.43, 0, 125.57, 7.26, .07), (19.15, .12, 125.12, 7.17, .16),
        (20.8, .27, 124.38, 6.93, .19), (22.52, .45, 122.59, 6.31, .23),
        (24.16, .64, 120.45, 5.94, .36), (25.61, .8, 118.41, 5.85, .36),
        (27.91, .86, 115.61, 5.62, .32), (29.66, .7, 113.36, 5.93, .6),
        (31, .49, 111.65, 5.32, .94), (32.81, .26, 109.14, 5.88, .61),
        (34, 0, 107, 6.11, .33), (35.47, -.75, 105, 5.74, .6),
        (37.1, -1.6, 102.6, 6.09, .66), (39.5, -2.83, 99.3, 5.56, .42),
        (41.67, -4.06, 96.41, 5.36, .51), (43, -4.7, 94.37, 5.57, .81),
        (44.24, -5.43, 92.4, 5.99, .66), (45.21, -5.8, 91.2, 5.67, .46),
        (45.91, -6.17, 90.08, 4.86, .26), (46.26, -6.35, 89.68, 4.57, .11),
        (46.81, -6.67, 88.97, 4.58, .08), (48.69, -7.58, 86.41, 4.41, .05),
        (49, -7.76, 85.88, 4.29, .02), (49.1, -7.8, 85.79, 3.98, .02),
        (48.64, -7.6, 86.4, 3.29, 0)
    ]
    # Più sezioni in corrispondenza delle pieghe. Gli indici del giro manica
    # e del polsino restano riferiti alle sezioni del cartamodello.
    cuts = []
    samples = []
    for i, current in enumerate(sections):
        if 7 <= i <= 17:
            prev = sections[i-1]
            for t in (1/3, 2/3):
                samples.append(tuple(x+(y-x)*t for x, y in zip(prev, current)))
        samples.append(current)
        cuts.append(len(samples))
    for x, y, z, radius, crease in samples:
        tilt = min(1, max(0, (111-z)/7))
        slope = min(.78, .16+.109*(x-17.43))
        axis = Vector((s*.61, -.28*tilt, -slope)).normalized()
        side = axis.cross(Vector((0, -1, 0))).normalized()
        front = side.cross(axis)
        row = []
        for j in range(28):
            a = tau*(j+3)/28 + (pi if s < 0 else 0)
            # Pieghe di compressione all'interno del gomito e sopra il polsino.
            r = radius*(.861+.043*exp(-((z-87)/3)**2))+crease*.52*cos(3*a+.5*z+s)
            # La stoffa si raccoglie in due pieghe oblique davanti al gomito.
            # Dietro resta in tensione sotto l'ovale di camoscio.
            reach = (x-34)*.61+(107-z)*.78
            inner = max(0, .38+.62*cos(a)+.12*s*sin(a))
            valley = reach+3.89*s*sin(a)+1.08*s
            gather = (1.43*exp(-((valley+4.4)/2.03)**2)-2.11*exp(-((valley+1.31)/1.94)**2)
                      + 1.45*exp(-((valley-1.6)/1.98)**2)-1.12*exp(-((reach-5.3-1.81*sin(a))/1.7)**2))
            r += inner*.21*gather+.238*cos(2*a+.91*z)*exp(-((z-94)/3.6)**2)
            r += .07*exp(-((reach-7)/6)**2)+.228*sin(a*3+reach*.22)*exp(-((reach+8)/9)**2)
            # Dal lato compresso la lana si solleva a labbro e poi rientra.
            # Il fondo della piega non fa il giro completo della manica.
            angle = s*sin(a)
            front_weight = max(0, .48+.53*cos(a))
            u = reach+1.03*s+(3.6+.47*s)*angle+.87*cos(2*a)
            v = reach-5.31-.82*s-2.42*angle
            lift = .54*tuck(u, 1.99)+.64*tuck(v, 1.81)
            lift += .54*max(0, .66+.47*angle)*tuck(reach+5.88-1.6*angle, 1.44)
            r += front_weight*lift+.24*max(0, -angle)*tuck(reach+4.4+1.92*cos(a), 1.62)
            r += .35*tuck(reach-15.31+2.42*angle+.97*s, 1.86)
            r -= .064*exp(-((reach-8.5)/6.7)**2)+.17*exp(-((reach+5.3)/4.2)**2)
            p = Vector((s*x, y, z)) + r*(cos(a)*front+sin(a)*side)
            if x < 21:
                weight = (21-x)/3.57
                p.z -= s*weight*.92*sin(a)
                p.x += weight*1.07*sin(a)
            row.append(p+axis*(.63*crease*sin(2*a+.25*z)-.42*inner*sin(.45*valley)*exp(-(reach/9)**2)))
        rows.append(row)
    grid = [rim]
    for row in rows:
        current = ring(m, row)
        band(m, SHIRT, grid[-1], current)
        grid.append(current)
    m.face(current, SHIRT)
    # Le colonne della manica proseguono sulla spalla fino alla scollatura.
    cap = rim[:14]+m.shoulders[s]+rim[23:]
    cloth(m, [cap]+grid[:cuts[18]+1], 30, 48, "sleeve")
    cloth(m, grid[cuts[18]:cuts[23]+1], 21, 6, True)
    m.arms[s] = [i for row in grid[1:] for i in row]

    def elbow(x, z, height):
        # La gomitiera usa la superficie della manica come cartamodello.
        t = cuts[10]-3*z/2.44
        i = int(t)
        angle = pi+.19*s-x/5.15
        u = ((angle-(pi if s < 0 else 0))*28/tau-3) % 28
        k, q = int(u), (int(u)+1) % 28
        a, b = grid[i], grid[i+1]
        p0 = m.vertices[a[k]].lerp(m.vertices[a[q]], u-k)
        p1 = m.vertices[b[k]].lerp(m.vertices[b[q]], u-k)
        point = p0.lerp(p1, t-i)
        centers = [sum((m.vertices[h] for h in row), Vector())/28 for row in (a, b)]
        outward = (point-centers[0].lerp(centers[1], t-i)).normalized()
        return point+outward*(.647+height)

    patch(m, None, None, None, None, 4.51, 6.36, 1, 0, surface=elbow)


def ring(m, points, skip=()):
    indices = []
    for i, point in enumerate(points):
        if i in skip:
            indices.append(None)
        else:
            indices.append(len(m.vertices))
            m.vertices.append(Vector(point))
    return indices


def band(m, slot, first, second, skip=()):
    if len(first) != len(second):
        raise ValueError("Anelli incompatibili")
    for j, a in enumerate(first):
        if j in skip:
            continue
        k = (j+1) % len(first)
        m.face((a, first[k], second[k], second[j]), slot, True)


def wrist_frame(s):
    axis = Vector((s*.56, -.27, -.78)).normalized()
    normal = axis.cross(Vector((s*.25, .96, -.13))).normalized()
    wrist = Vector((s*50.5, -8.5, 84.9))
    return wrist, axis, normal.cross(axis), normal


def nail(m, sections, dorsal, salute):
    """Ricava un'unghia nella superficie dell'ultima falange, anche nel saluto."""
    # Il rettangolo di sei quad lasciato aperto ha un contorno di dieci punti.
    # Tre file concentriche modellano plica, solco e lamina. I due vertici
    # interni della pelle chiudono il centro, senza sovrapporre altre mesh.
    rows = [row for row, _ in sections[-5:-1]]
    outline = [(-1, 0), (0, 0), (1, 0), (1, 1), (1, 2),
               (1, 3), (0, 3), (-1, 3), (-1, 2), (-1, 1)]
    previous = [rows[j][(dorsal+i) % len(rows[j])] for i, j in outline]

    def surface(posed):
        samples = []
        for row in rows:
            pts = [m.vertices[k]+m.gesture[k] if posed else m.vertices[k] for k in row]
            apex = pts[dorsal]
            lateral = (pts[(dorsal+1) % len(row)]-pts[dorsal-1])*.5
            crown = apex-sum(pts, Vector())/len(pts)
            samples.append((apex, lateral, crown))
        return samples

    def point(samples, x, y, lift):
        i = min(2, int(y))
        apex, lateral, crown = (a.lerp(b, y-i) for a, b in zip(samples[i], samples[i+1]))
        return apex+lateral*x+crown.normalized()*(lift-.21*x*x*crown.length)

    rest = surface(False)
    target = surface(True) if salute else None
    extra = []
    for scale, lift in ((.94, -.009), (.845, -.09), (.748, .033)):
        current = []
        for i, j in outline:
            x = i*scale*(.73 if j in (0, 3) else 1)
            y = 1.5+(j-1.5)*scale*(.82 if i else 1)
            index = len(m.vertices)
            current.append(index)
            p = point(rest, x, y, lift)
            m.vertices.append(p)
            if salute:
                m.gesture[index] = point(target, x, y, lift)-p
            extra.append(index)
        band(m, SKIN, previous, current)
        previous = current
    a, b, c, d, e, f, g, h, i, j = previous
    u, v = rows[1][dorsal], rows[2][dorsal]
    for lower, upper in [((a, b, c), (j, u, d)), ((j, u, d), (i, v, e)), ((i, v, e), (h, g, f))]:
        for k in (0, 1):
            m.face((lower[k], lower[k+1], upper[k+1], upper[k]), SKIN, True)
    sections.insert(-1, (extra, 3))


def hand(m, s):
    """Una superficie continua dall'avambraccio alle quattro dita, con archi fra le nocche."""
    wrist, axis, across, normal = wrist_frame(s)
    salute = s < 0 and m.portrait

    def local(t, u, v):
        return wrist + axis*(t if t < 0 else .937*t) + across*u + normal*v

    # Registra le sezioni reali per le ossa. Il primo anello di ciascun dito
    # sfuma nel palmo, quelli a cavallo dei giunti seguono entrambe le falangi.
    digits = {}

    def add_digit(name, sections, pivot, inward, root):
        centers = [sum((m.vertices[i] for i in row), Vector())/len(row)
                   for row, _ in sections]
        chain = [root, centers[pivot[0]], centers[pivot[1]], centers[-1]]
        digits[name] = (chain, inward, sections)

    # Il polso si assottiglia sopra il palmo, con un leggero rilievo verso il mignolo.
    previous = None
    palm = []
    start = -1 if s == 1 else -2
    gap = [(start+j) % 20 for j in range(3)]
    for t, u, a, b in [
        (-21, -.13, 2.54, 2.44), (-17, -.15, 2.56, 2.44), (-12, -.12, 2.63, 2.48),
        (-7, -.08, 2.77, 2.43), (-3.4, .11, 2.7, 2.31), (-1.6, .16, 2.78, 2.19),
        (0, 0, 2.7, 2.03), (1.7, -.1, 3.03, 2.06), (3.8, -.37, 4.01, 2.22),
        (5.7, -.28, 4.58, 2.15), (7.5, -.11, 4.64, 1.84), (8.65, 0, 4.56, 1.61),
    ]:
        row = []
        for j in range(20):
            angle = -pi + tau*j/20
            x, y = cos(angle), sin(angle)
            cup = (.22-.54*x*x)*min(1, max(0, t/6))
            # Cuscinetti del palmo e quattro rilievi sul dorso, sfumati verso il polso.
            k = min(j, 20-j)
            if s*y > 0:
                relief = (.17 if k in (2, 4, 6, 8) else -.065)*exp(-((t-8.55)/2.45)**2)
            else:
                relief = .32*exp(-((t-5.8)/2.35)**2)*(1-2.7*x*x)
            row.append(local(t-.4*x*x*max(0, t/8.65), u+a*x, b*y+s*(cup+relief*y*y)))
        current = ring(m, row, gap[1:] if 1.7 < t < 7.5 else ())
        if previous is None:
            m.face(reversed(current), SKIN)
        else:
            band(m, SKIN, previous, current, gap if 1.7 < t <= 7.5 else ())
        if 1.7 <= t <= 7.5:
            palm.append([current[(start+j) % 20] for j in range(4)])
        previous = current

    # I due lati del palmo condividono tre ponti ai punti di separazione.
    row = []
    for j in range(20):
        k = min(j, 20-j)
        u = (-4.5, -4.25, -3.2, -2.12, -1.06, 0, 1.06, 2.12, 3.2, 4.25, 4.5)[k]
        depth = (0, .8, 1.42, 1.17, 1.48, 1.24, 1.45, 1.14, 1.29, .72, 0)[k]
        slope = (u/4.5)**2
        row.append(local(10.21-.92*slope-.066*u, u, (depth if j > 10 else -depth)-s*.38*slope))
    rim = ring(m, row)
    band(m, SKIN, previous, rim)
    bridges = [rim[0]]
    for j in (3, 5, 7):
        bridges.append(len(m.vertices))
        m.vertices.append((row[j]+row[20-j])/2 + axis*.1)
    bridges.append(rim[10])
    for i, length in enumerate((7.65, 8.4, 7.79, 6.27)):
        k = 2*i+2
        previous = [bridges[i], rim[k-1], rim[k], rim[k+1], bridges[i+1],
                    rim[19-k], rim[20-k], rim[21-k]]
        u = (i-1.5)*2.12
        # Ogni coppia di anelli vicini al giunto conserva il volume nelle
        # flessioni. La coordinata continua passa da 0 (palmo) a 3 (punta).
        sections = [(previous, .27)]
        root = local(9.78-.92*(u/4.5)**2-.066*u, u, -s*.38*(u/4.5)**2)
        dorsal = 2 if s < 0 else 6
        for t, size, weight in [
            (.105, .956, .84), (.208, .951, 1), (.31, .94, 1), (.393, .944, 1.09),
            (.46, .974, 1.5), (.524, .891, 1.91), (.596, .85, 2), (.678, .813, 2),
            (.724, .823, 2.12), (.78, .849, 2.5), (.837, .81, 2.89), (.88, .8, 3),
            (.945, .768, 3), (.99, .61, 3), (1.022, .32, 3)
        ]:
            center = 10.1-.92*(u/4.5)**2-.066*u+t*length
            radius = size*(.93 if i == 3 else 1.065)
            curl = .38*(u/4.5)**2+(2.34+i*.316)*t*t
            centerline = local(center-1.06*t**3, u*(1+.26*t), -s*curl)
            tangent = axis*(.937*(length-3.18*t*t)) + across*(.26*u) - normal*s*(2.34+i*.316)*2*t
            tilt = axis.rotation_difference(tangent.normalized())
            # Due pieghe sul lato del palmo e un cuscinetto sotto l'unghia.
            # Il rilievo si annulla in media, così i centri delle ossa restano in asse.
            joint = exp(-((t-.46)/.043)**2)+.72*exp(-((t-.78)/.034)**2)
            pad = exp(-((t-.945)/.066)**2)
            row = []
            for j in range(8):
                angle = -pi + tau*j/8
                depth = radius*sin(angle)-s*(.113*joint-.079*pad)*cos(2*angle)
                tip = centerline + tilt @ (across*(cos(angle)*radius)+normal*depth)
                if salute:
                    # Indice e medio divaricati. Anulare e mignolo si ripiegano sul palmo.
                    if i < 2:
                        pos = local(center, u+(i*2-1)*1.59*t+radius*cos(angle), depth+.35*t)
                    else:
                        a = .9+2.97*t
                        rr = 2.45 if i == 2 else 1.92
                        h = 10.51-.43*(i-2)+rr*(sin(a)-sin(.9))+.67*t
                        d = rr*(cos(.9)-cos(a))+.81*t
                        turn = a*min(1.0, t/.32)
                        pos = local(h-depth*sin(turn), u+radius*cos(angle), d+depth*cos(turn))
                    m.gesture[len(m.vertices)+j] = pos-tip
                row.append(tip)
            current = ring(m, row)
            band(m, SKIN, previous, current, (dorsal-1, dorsal) if .88 <= t <= .99 else ())
            sections.append((current, weight))
            previous = current
        m.face(previous, SKIN)
        add_digit(("index", "middle", "ring", "pinky")[i], sections, (5, 10), -s*normal, root)
        nail(m, sections, dorsal, salute)

    # Il pollice cresce dal bordo dell'apertura nel palmo.
    edge = palm[0] + [palm[1][-1], palm[2][-1]] + palm[3][::-1] + [palm[2][0], palm[1][0]]
    # Incavo fra indice e pollice. Arretra la commissura per non
    # comprimere il dorso della mano quando il pollice ruota.
    for j in (5, 6, 7, 8, 9, 10):
        m.vertices[edge[j]] += (across*.96-axis*.61)*(.45 if j in (5, 10) else 1)
    base = sum((m.vertices[i] for i in edge), Vector())/len(edge)
    previous = edge
    sections = [(edge, .19)]
    dorsal = 1 if s < 0 else 2
    for thumb, (t, u, v, size) in enumerate([
        (5.48, -5.47, -1.6, 1.73), (6.71, -5.85, -2.13, 1.55),
        (8.5, -6.1, -2.32, 1.36), (9.5, -6.49, -2.48, 1.34),
        (10.36, -6.76, -2.5, 1.21), (11.08, -6.91, -2.54, 1.17),
        (11.74, -7.02, -2.63, 1.067), (12.17, -7.09, -2.79, .84), (12.38, -7.1, -2.87, .46)
    ]):
        center = local(t, u, s*v)
        direction = (axis - across*(.82 if t < 7 else .45) - normal*s*.28).normalized()
        v_axis = direction.cross(m.vertices[edge[0]]-base).normalized()
        u_axis = v_axis.cross(direction)
        row = []
        # Passaggio del pollice sopra le due dita piegate.
        flex = [(5.36, -5.41, 1.88), (6.26, -5.4, 2.81), (7.48, -4, 4.12),
                (8.22, -2.96, 4.12), (8.4, -2.04, 4.91), (8.55, -1.24, 5.65),
                (8.7, -.42, 6.18), (8.83, .14, 6.43), (8.91, .53, 6.61)]
        target = local(*flex[thumb])
        tangent = (local(*flex[min(len(flex)-1, thumb+1)])-local(*flex[max(0, thumb-1)])).normalized()
        bend = direction.rotation_difference(tangent)
        for j in range(len(edge)):
            angle = tau*j/len(edge)
            p = center + size*(cos(angle)*u_axis + sin(angle)*v_axis)
            if previous is edge:
                p = p.lerp(m.vertices[edge[j]], .32)
            if salute:
                m.gesture[len(m.vertices)+j] = (target+bend@(p-center)-p)*(.1, .6, 1)[min(thumb, 2)]
            row.append(p)
        current = ring(m, row)
        if previous is edge:
            # Smussa la piega fra pollice e palmo.
            for j, index in enumerate(edge):
                m.vertices[index] = m.vertices[index].lerp(row[j], .3)
        band(m, SKIN, previous, current, (dorsal-1, dorsal) if 5 <= thumb <= 7 else ())
        sections.append((current, (.81, 1.45, 2.05, 2.5, 2.96, 3, 3, 3, 3)[thumb]))
        previous = current
    m.face(previous, SKIN)
    # Il pollice ha il metacarpo mobile, poi due falangi. Il verso di
    # opposizione è obliquo rispetto all'asse di chiusura delle altre dita.
    add_digit("thumb", sections, (2, 4), across*.43-normal*s*.96, local(3.41, -2.54, -.67*s))
    nail(m, sections, dorsal, salute)
    return digits


def trousers(m):
    CUFF = "MI_Risvolto"
    first = len(m.vertices)
    # Quota, centro in X e Y, semilarghezza e semiprofondità.
    profile = [
        (16.88, 10.91, .12, 5.31, 5.84), (19.01, 10.95, .15, 5.29, 5.69),
        (20.73, 11.06, .2, 5.92, 6.14), (22.81, 10.98, .28, 5.69, 6.06),
        (25.17, 10.81, .24, 5.82, 6.44), (27, 10.81, .24, 6.16, 6.68),
        (30.26, 10.74, .6, 6.46, 7.09), (34.3, 10.67, .5, 6.52, 6.98),
        (37.53, 10.64, .21, 6.41, 6.71), (39.82, 10.58, -.35, 6.51, 6.64),
        (41.42, 10.54, -.64, 6.63, 6.81), (43, 10.49, -.94, 6.82, 7.04),
        (44.82, 10.34, -1.02, 6.97, 7.34), (46.66, 10.19, -1.08, 7.03, 7.37),
        (49.54, 9.91, -.96, 7.21, 7.58), (51.91, 9.78, -.55, 7.39, 7.88),
        (54.52, 9.51, -.31, 7.58, 8.19), (57.42, 9.31, .03, 7.73, 8.37),
        (60.86, 8.98, .09, 7.89, 8.81), (62.9, 8.61, .15, 8.11, 9.05),
        (64.49, 8.42, .16, 8.27, 9.31), (65.92, 8.38, .21, 8.29, 9.42)]

    # Più sezioni nelle zone di compressione. Ogni piega ha un solco stretto
    # e un lembo di stoffa più largo, appena sopra la piega.
    heights = []
    for a, b in zip(profile, profile[1:]):
        n = max(1, round((b[0]-a[0])/(1.42 if 27 < a[0] < 36 else .93)))
        heights.extend(a[0]+(b[0]-a[0])*i/n for i in range(n))
    heights.append(profile[-1][0])

    def fold(d, width):
        q = d/width
        return .63*exp(-((q-1.42)/1.44)**2)-exp(-q*q)

    def leg(s, t, z):
        x, y, a, b = interpolate(profile, z)
        u, v = sin(t), cos(t)
        front, back = max(0, v), max(0, -v)
        outside = max(0, u)
        # Sopra il risvolto il velluto si raccoglie in un arco. Una piega
        # sale verso la cucitura esterna, l'altra si perde dietro il polpaccio.
        ankle = exp(-((z-23.4)/4.3)**2)
        ripples = .39*ankle*sin(2*t+.27*z+s)
        ripples += .34*exp(-((z-44)/5.7)**2)*sin(2*t+.32*z+s)
        crease = 1.94*front*fold(z-23.52+.47*s+4.74*(u+.17*s)**2, 1.43)
        crease += 1.02*outside*fold(z-25.14-3*v-.72*s, 1.21)
        crease += .84*back*fold(z-22.43-2.26*u+.93*s, 1.49)
        crease += .66*ankle*cos(5*t+.29*z+1.12*s)
        crease += .32*sin(3*t-.18*z+.84*s)*exp(-((z-31)/7.6)**2)
        crease *= min(1, max(0, (z-19)/2.26))
        # Davanti, la toppa tiene il tessuto teso sulla rotula.
        # Le pieghe si raccolgono dietro il ginocchio e sui fianchi.
        crease += 1.53*back*fold(z-43.9+1.74*u-.69*s, 1.12)
        crease += 1.05*back*fold(z-39.89-2.76*u-.43*s, 1.24)
        crease += .61*abs(u)**3*fold(z-46.9+.9*s-2.81*v, 1.88)
        crease += 1.07*front*fold(z-35.28-4.92*u+.7*s, 1.68)
        crease += .79*front*fold(z-53.38+2.42*u-1.13*s, 1.39)
        # La tensione si propaga dal cavallo verso le tasche. Dietro,
        # la stoffa si ripiega sotto la seduta.
        crease += .77*front*fold(z-57.37+3.46*u+.71*s, 1.37)
        crease += 1.23*back*fold(z-61.09-3.67*u+1.02*s, 1.52)
        crease += .94*back*fold(z-56.74-3.21*u+.93*s, 1.12)
        crease += .57*front*fold(z-63.45+.92*u+.65*s, 1.28)
        crease *= min(1, max(0, (65.92-z)/2.7))
        # Piccolo incavo ai lati della doppia cucitura.
        crease -= .17*outside*exp(-(v/.186)**2)
        # Ai lati del cavallo si distendono le sezioni tonde delle gambe.
        span = max(0, min(1, (z-60)/8))**1.5
        chord = max(0, min(pi, (t+pi/4)*2/3))
        widen = (16.34*sin(chord)**.91-x-a*u)*span
        deepen = (10.08*cos(chord)-b*v)*span if -.7854 <= t <= 3.927 else 0
        # Lascia spazio al raccordo arrotondato fra le gambe. La vecchia
        # ultima sezione si avvicinava a soli 0,3 mm dal centro.
        widen += 1.21*max(0, -u)**2*ease((z-58)/7)
        return Vector((s*(x+(a+crease)*u+widen), y-(b+crease)*v-deepen, z+ripples))

    bridge = ring(m, [(0, -9.74*cos(pi*j/10)+.17, 69.64-2.37*sin(pi*j/10)) for j in range(11)])
    halves = {}
    tubes = {}
    for s in (-1, 1):
        previous = None
        grid = []
        for z in heights:
            current = ring(m, [leg(s, tau*(j-5)/40, z) for j in range(40)])
            if s < 0:
                current.reverse()
            if previous is None:
                m.face(reversed(current), PANTS)
            else:
                band(m, PANTS, previous, current)
            previous = current
            grid.append(current)
        tubes[s] = [row[::s] for row in grid]

        # Cucitura esterna bordata su entrambi i lati.
        for shift in (-.078, .078):
            path = []
            for z in heights[2:]:
                p = leg(s, pi/2+shift, z)
                p.x += s*.074
                path.append((*p, .136))
            m.tube(CUFF, path, 7)

        for i in range(63):
            path = []
            for t in (0, .39, .75):
                p = leg(s, pi/2-.117, 20.25+.712*(i+t))
                p.x += s*.135
                path.append((*p, .066))
            m.tube(CUFF, path, 5)

        def hem(angle, z, radius):
            h = .34*sin(angle+.78*s)+.17*cos(angle*2+.43*s)+.13*s
            # L'orlo fa spessore sulla cucitura laterale e si schiaccia sul collo del piede.
            radius += .13*cos(3*angle+.42*s)+.15*exp(-(cos(angle)/.162)**2)
            return Vector((s*10.91+radius*sin(angle), .12-(radius+.26)*cos(angle), z+h))

        cuff = [[hem(tau*i/40, z, a) for i in range(40)] for z, a in
                [(15.38, 5.49), (15.42, 6.12), (16.15, 6.58), (17.88, 6.46),
                 (18.56, 6.28), (18.6, 6.45), (18.8, 6.67), (19.72, 6.61),
                 (20.11, 6.32), (20.06, 5.96), (19.71, 5.42)]]
        start = len(m.vertices)
        m.loft(CUFF, cuff)
        cloth(m, [list(range(start+i*40, start+(i+1)*40)) for i in range(5, 10)], 104, 8, "cord")
        for j in range(52):
            m.tube("MI_Camoscio", [(*hem(tau*(j+t)/52, 18.37, 6.47), .068)
                                   for t in (0, .33, .71)], 5)
        for t in (-pi/2, pi/2):
            m.tube(PANTS, [(*hem(t, z, r), .236) for z, r in
                           [(15.57, 6.12), (16.3, 6.54), (18.42, 6.47), (19.58, 6.43)]], 8)
            for i in range(5):
                m.tube("MI_Camoscio", [(*hem(t+.04, 15.92+(i+d)*.47, 6.64-.03*i), .063)
                                        for d in (0, .35, .76)], 5)

        def knee_patch(x, z, height):
            # La toppa avvolge il ginocchio e segue le sue pieghe anche agli angoli.
            level = 44.07+.39*s+z+(.047+.022*s)*x+.084*sin(1.03*x+.41*z+s)
            t = .149*x+.032+.006*s*z+.011*sin(1.69*z+.44*x)
            p = leg(s, t, level)
            outward = Vector((s*sin(t), -cos(t), 0))
            pucker = .051*sin(2.5*x+.23*z)+.054*sin(2.49*z-1.11*s*x)
            pucker += .159*fold(z-.48*x+2.32*s, 1.64)
            return p+outward*(height+.341+pucker)

        patch(m, None, None, None, None, 4.35+.091*s, 5.82+.137*s, .242, 0, "MI_Toppa", knee_patch)

        row = []
        for j in range(1, 30):
            a = pi*j/30
            row.append((s*16.35*sin(a)**.91, .17-10.14*cos(a), 69.64-.32*sin(a)))
        halves[s] = [bridge[0]] + ring(m, row) + [bridge[-1]]
        current = halves[s] + bridge[-2:0:-1]
        # All'interno la sezione sale e si piega orizzontalmente contro
        # quella dell'altra gamba, all'esterno continua verso i fianchi.
        last = tubes[s][-1]
        # Raccordo più fitto sul sottogamba, visibile nelle inquadrature
        # dal basso anche quando le cosce ruotano in direzioni opposte.
        for step in range(1, 7):
            t = step/7
            points = []
            for j, (a, b) in enumerate(zip(last, current)):
                turn = 1-ease(min(j, 30-j)/4)
                p, q = m.vertices[a], m.vertices[b]
                v = p.lerp(q, t)
                v.x += (q.x-p.x)*turn*(1-cos(t*pi/2)-t)
                v.z += (q.z-p.z)*turn*(sin(t*pi/2)-t)
                points.append(v)
            row = ring(m, points)
            tubes[s].append(row)
            band(m, PANTS, previous, row[::s])
            previous = row[::s]
        if s < 0:
            current.reverse()
        band(m, PANTS, previous, current)
        tubes[s].append(current[::s])

    previous = halves[1] + halves[-1][-2:0:-1]
    waist = [previous]
    top = [(69.64, 16.35, 10.14), (71.28, 16.26, 10.07), (73.04, 16.08, 10.31),
           (75.13, 16.31, 10.62), (78.81, 16.37, 10.72), (81, 16.24, 10.49),
           (84.55, 15.91, 10.17), (87.15, 15.18, 9.89), (91.04, 14.43, 9.64)]
    for z, w, d in top[1:]:
        current = ring(m, oval(0, .17, z, w, d, 60, .91))
        band(m, PANTS, previous, current)
        previous = current
        waist.append(current)
    m.face(previous, PANTS)
    # Le coste proseguono senza interruzioni dal risvolto alla cintura.
    for s, tube in tubes.items():
        outside = [r[:31] for r in tube]
        outside.extend([[r[j*s] for j in range(31)] for r in waist[1:]])
        cloth(m, [r[::s] for r in outside], 111, 190, "cord", False)
        inside = [r[30:]+[r[0]] for r in tube]
        cloth(m, [r[::s] for r in inside], 37, 135, "cord", False)

    def hip(x, z, sign, offset):
        w, d = interpolate(top, z)
        y = d*max(.001, 1-abs(x/w)**(2/.91))**(.91/2)
        return Vector((x, .17+sign*(y+offset), z))

    for s in (-1, 1):
        # Tasche a punta con doppia impuntura e bordo ribattuto.
        rows = []
        for level in (0, .029, .11, .71, .87, .92, .986, 1):
            row = []
            for j in range(40):
                u = 1-abs(j-20)/10
                x = s*8.46+u*(4.84+.57*level)
                bottom = 67.21+2.18*abs(u)
                z = bottom+(80.37-bottom)*level
                y = .173+(.526 if j > 20 else -.327)*min(1, (1-abs(u))*6)
                row.append(hip(x, z, 1, y+(.091 if level > .91 else 0)))
            rows.append(row)
        start = len(m.vertices)
        m.loft(PANTS, rows)
        cloth(m, [[start+40*j+i%40 for i in range(20, 41)] for j in range(len(rows))],
              32, 29, "cord", False)
        for pad in (.14, .44):
            seam = []
            for u, z in [(-5.09, 79.14), (-4.65, 69.47), (0, 67.74),
                         (4.65, 69.47), (5.09, 79.14), (0, 79.14), (-5.09, 79.14)]:
                seam.append(hip(s*8.46+u*(1-pad/5), z+pad, 1, .48))
            for a, b in zip(seam, seam[1:]):
                count = max(1, round((b-a).length/.64))
                for i in range(count):
                    points = []
                    for t in (0, .4, .77):
                        p = a.lerp(b, (i+t)/count)
                        points.append((*hip(p.x, p.z, 1, .919), .079))
                    m.tube(CUFF, points, 5)
        # Ingresso della tasca laterale e cucitura del carré sul retro.
        for sign, x0, x1, z0, z1 in [(-1, 11.32, 16.08, 86.93, 73.96),
                                      (1, .05, 15.43, 81.68, 84.29)]:
            path = [(*hip(s*(x0+(x1-x0)*t/22), z0+(z1-z0)*t/22, sign, .314), .216) for t in range(23)]
            m.tube(PANTS, path, 8)
            # Impuntura leggermente più chiara, vicina al bordo ripiegato.
            for j in range(20):
                points = []
                for d in (0, .35, .72):
                    t = (j+d)/20
                    x = x0+(x1-x0)*t
                    z = z0+(z1-z0)*t
                    points.append((*hip(s*x, z-.29, sign, .471), .068))
                m.tube(CUFF, points, 5)

    # Patta, cintura, bottone in metallo brunito e passanti.
    lathe(m, PANTS, [(0, .17, z, a, b) for z, a, b in
                     [(86.49, 15.03, 9.92), (86.66, 15.58, 10.28), (87.08, 15.68, 10.4),
                      (90.73, 15.19, 10.36), (91.09, 14.91, 10.14), (91.17, 14.36, 9.91)]], 60, .91)
    # Sulla cintura il velluto è tagliato nel verso opposto.
    def belt(t, v, lift):
        def power(u):
            return (1 if u >= 0 else -1)*abs(u)**.91
        return Vector(((15.66-.51*v+lift)*power(sin(t)),
                       .17-(10.4-.047*v+lift)*power(cos(t)), 87.02+3.74*v))

    for row in range(11):
        v = row/10
        rings = [[belt(tau*j/96, v+.035*sin(a), .022+.135*cos(a))
                  for j in range(96)] for a in (tau*k/6 for k in range(6))]
        m.loft(PANTS, rings, closed=True)
    for v in (.068, .913):
        for j in range(116):
            m.tube(CUFF, [(*belt(tau*(j+t)/116, v, .173), .053) for t in (0, .34, .68)], 5)
    for a in (-2.32, -1.41, -.52, .52, 1.41, 2.32, pi):
        # Passante ad arco, schiacciato sulla cintura dalle due travette.
        center = belt(a, .4, .241)
        tangent = Vector((cos(a), sin(a), 0))
        normal = Vector((sin(a), -cos(a), 0))
        def loop(u, v, lift):
            bow = .316*(1-v*v)-.19*v
            return center+tangent*(u+.079*sin(a)*v)+normal*(lift+bow)+Vector((0, 0, v*2.85))

        rows = []
        for v in (-1, -.96, -.8, -.6, 0, .6, .8, .96, 1):
            rows.append([loop(.69*sin(tau*i/12), v, .261*cos(tau*i/12)) for i in range(12)])
        m.loft(PANTS, rows)
        for side in (-1, 1):
            m.tube(CUFF, [(*loop(.44*side, j/8, .225), .076) for j in range(-7, 8)], 5)
            m.tube(CUFF, [(*loop(j*.224, side*.84, .231), .081) for j in range(-2, 3)], 5)
    m.box(PANTS, (1.08, -10.56, 88.84), (3.77, .77, 4.21), .35, .29)
    egg(m, PATCH, 1.12, -11.12, 88.86, .93, .26, .93, 16, 8)
    egg(m, "MI_Camoscio", 1.12, -11.34, 88.86, .555, .097, .555, 16, 6)
    egg(m, PATCH, 1.12, -11.41, 88.86, .29, .084, .29, 12, 6)
    for dx in (0, .29):
        sweep(m, CUFF, [(*hip(x+dx, z, -1, .334), .087) for x, z in
                        [(-.48, 86.74), (-.46, 77.29), (-.28, 72.62),
                         (1.42, 74.46), (2.31, 77.04), (2.33, 86.5)]], 7, 4)

    # L'abbassamento sul centro davanti comprende passanti, patta e impunture.
    # Il carré dietro rimane più alto e il velluto si tende sotto le tasche.
    for p in m.vertices[first:]:
        if p.z <= 70:
            continue
        x, y, z = p
        front = min(1., max(0., -y/8))
        back = min(1., max(0., y/8))
        sag = min(1., (z-70)/16)
        p.z += sag*(.23*back-.99*front+.23*sin(.261*x+.68))
        p.y += .29*front*fold(z-74-.26*abs(x), 1.62)
        p.y -= .21*back*fold(z-72-.29*abs(x), 1.41)


# Ultime sezioni di ciascuna scarpa. Il bordo della calza risale sotto il
# pantalone e si piega alla caviglia, mentre la tomaia resta sul piede.
SOCK = [(6.12, 3.28, 4.12), (7.84, 3.76, 4.48), (9.22, 3.68, 4.51),
        (10.15, 3.57, 4.46), (11.41, 3.53, 4.38), (12.52, 3.49, 4.22),
        (13.19, 3.51, 4.19), (14.76, 3.43, 4.03), (16.88, 3.51, 4.09),
        (17.62, 3.43, 3.98), (17.91, 3.26, 3.81)]
SOCK_SIDES = 120
# L’asse del metatarso segue l’apertura della punta, anche nella posa di riposo.
FOOT_ANGLE = .541


def shoe_parts(m, s):
    SAND = "MI_Camoscio"
    # Suola a barchetta, più stretta al tallone e sollevata sotto la punta.
    def local(x, y, z):
        # Pianta leggermente asimmetrica. L'alluce rivolge la punta verso
        # l'interno e la suola si stringe sotto la volta plantare.
        fore = exp(-((y+15.2)/6.7)**2)
        arch = exp(-((y+4.4)/4.3)**2)
        x += .04*x*fore-s*.51*fore+s*.56*arch*max(0., -s*x/5.5)
        return Vector((s*10.91+x*cos(FOOT_ANGLE)-s*y*sin(FOOT_ANGLE),
                       s*x*sin(FOOT_ANGLE)+y*cos(FOOT_ANGLE), z))

    def signed(v, power):
        return (1 if v > 0 else -1)*abs(v)**power

    def floor(y):
        return .59*(max(0, -y-12.5)/8.6)**2 + .21*(max(0, y-4.5)/4)**2

    def edge(t, inset, h):
        y = -6.31-(14.84-inset)*signed(cos(t), .78)
        width = 5.57+.65*exp(-((y+13.3)/6.7)**2)-.37*exp(-((y+1.6)/3.35)**2)
        width += .65*exp(-((y+18.19)/2.92)**2)
        return local((width-inset)*signed(sin(t), .76), y, h+floor(y))

    def sole(slot, levels):
        m.loft(slot, [[edge(tau*i/96, inset, h) for i in range(96)] for inset, h in levels])

    # Tasselli orizzontali sotto tallone e avampiede. Su entrambi resta
    # un tratto piano che poggia sul pavimento anche dopo la suddivisione.
    sole(WOOD, [(.63, .09), (.28, .1), (.14, .21), (.14, .53)])
    for i in range(15):
        y = -12+i*1.14
        width = 4.05+.77*exp(-((y+11)/3.7)**2)-.73*exp(-((y-3.98)/2.12)**2)
        pad = []
        for dz, inset in [(0, .13), (0, .07), (.033, 0), (.34, 0)]:
            pad.append([local(x, v, dz) for x, v, _ in oval(0, y, dz, width-inset, .5-inset, 12, .43)])
        m.loft(WOOD, pad)
    sole(WHITE, [(.3, .36), (.1, .41), (0, .56), (0, 1.99), (.05, 2.13), (.14, 2.21),
                 (.04, 2.29), (.04, 2.54), (.22, 2.65), (.48, 2.67)])
    for i in range(88):
        m.tube(SOLE, [(*edge(tau*(i+t)/88, -.027, 1.84), .039) for t in (0, .35, .71)], 6)
    # Il paracolpi in gomma naturale risale sul bordo solo in punta.
    bumper = []
    for i in range(-18, 19):
        t = i*.049
        peak = 1.76-.96*exp(-((18-abs(i))/2.18)**2)
        bumper.append([edge(t, d, z) for d, z in
                       [(.22, .21), (.04, .26), (-.069, .47), (-.067, peak-.14),
                        (-.021, peak), (.086, peak), (.15, .55)]])
    m.loft(SAND, bumper[::-1])
    # Quota, semilarghezza e dorso del piede. Il collo è più basso sui fianchi.
    profile = [
        # La prima sezione termina dentro la gomma, senza un foro in punta.
        (-20.32, .56, 2.91), (-20.08, 2.11, 4.16), (-19.6, 3.31, 4.78),
        (-18.64, 4.26, 5.4), (-17.24, 5.01, 5.96), (-15.61, 5.48, 6.42),
        (-13.24, 5.71, 6.98), (-11.6, 5.78, 7.63), (-9.49, 5.74, 8.82),
        (-7.81, 5.56, 10.04), (-6.14, 5.23, 11.19), (-5.32, 5.03, 11.86),
        (-4.2, 4.93, 10.94), (-3.03, 4.88, 10.12), (-.68, 4.82, 9.56),
        (2.11, 4.99, 9.87), (4.11, 4.84, 10.51), (5.76, 4.42, 10.86),
        (6.51, 3.92, 10.69), (7.18, 3.15, 10.42), (7.59, 2.01, 10.04), (7.75, .53, 9.78)]

    def top(u, y, extra=0):
        width, height = interpolate(profile, y)
        a = u*pi/2
        x = (width+extra)*signed(sin(a), .93)
        base = 2.24+.85*floor(y)
        end = max(-1, min(1, (y+17)/3)) if y < -17 else max(0, min(1, (y-5)/2.5))
        return local(x, y+extra*end*.66+.243*max(0, -end), base+(height-base+extra)*max(0, cos(a))**.81)

    rows = []
    for y, width, h in profile:
        row = [top(i/20, y) for i in range(-20, 21)]
        row += [local(width*u, y, 2.28+floor(y)-.065*(1-u*u)) for u in (.89, .38, 0, -.38, -.89)]
        rows.append(row)
    start = len(m.faces)
    m.loft(WHITE, rows)
    # Lo strato sotto il puntale conserva il colore del camoscio anche all'estremità.
    for i in range(start, len(m.faces)):
        y = sum((m.vertices[j].y*cos(FOOT_ANGLE)-s*sin(FOOT_ANGLE)*(m.vertices[j].x-s*10.91)) for j in m.faces[i])/len(m.faces[i])
        if y < -18.64 or y > 5.34:
            m.surface[i] = (SAND, m.surface[i][1])

    def panel(slot, path, rise=.16):
        # Pelle sottile ricavata direttamente sulla tomaia. I due risvolti di ogni
        # striscia rientrano nella tela ai bordi e si sovrappongono alle cuciture.
        grid = []
        for coords in path:
            row = [top(u, y, rise) for u, y in coords]
            row.extend(top(u, y, rise-.185) for u, y in coords[::-1])
            grid.append(row)
        a, b = grid[:2]
        if (a[1]-a[0]).cross(b[0]-a[0]).dot(a[0]-a[-1]) < 0:
            grid = [row[::-1] for row in grid]
        m.loft(slot, grid)

    # Un solo pezzo di camoscio raccorda le due ali al traversino centrale.
    # Il contorno rientra due volte lasciando visibili i due inserti di tela.
    contour = [(0, -13.49), (.077, -13.55), (.111, -14.04), (.134, -15.36),
               (.159, -16.88), (.199, -17.67), (.265, -17.99), (.322, -18.03),
               (.389, -17.91), (.439, -17.57), (.468, -17.12), (.487, -16.36),
               (.491, -15.41), (.499, -14.51), (.512, -13.67), (.526, -13.15),
               (.584, -12.64), (.686, -12.05), (.817, -11.54), (.914, -11.24), (1, -11.12)]
    toe = []
    for u, end in [(-a, y) for a, y in contour[:0:-1]]+contour:
        # Le prime file hanno la stessa quota della tomaia. Distribuirle
        # fino al contorno a U schiacciava il camoscio al centro della punta.
        front = [(u, y) for y in (-20.32, -20.08, -19.6, -19.11, -18.64)]
        toe.append(front+[(u, -18.64+t*(end+18.64)) for t in (.22, .47, .73, .94, 1)])
    panel(SAND, toe, .174)

    def backstitch(points, pitch, radius, slot=WHITE):
        # I punti sono distribuiti in centimetri anche nei tratti più curvi.
        lengths = [0.]
        for a, b in zip(points, points[1:]):
            lengths.append(lengths[-1]+(b-a).length)
        count = max(1, round(lengths[-1]/pitch))
        segment = 0
        for i in range(count):
            path = []
            for t in (.035, .38, .73):
                length = lengths[-1]*(i+t)/count
                while length > lengths[segment+1]:
                    segment += 1
                fraction = (length-lengths[segment])/(lengths[segment+1]-lengths[segment])
                p = points[segment].lerp(points[segment+1], fraction)
                path.append((*p, radius))
            m.tube(slot, path, 5)

    # La cucitura resta sul lato interno del rinforzo e segue anche il tallone.
    for sign in (-1, 1):
        points = []
        for j in range(2, len(contour)-1):
            u, y = contour[j]
            a, b = contour[j-1], contour[j+1]
            direction = Vector((7.8*(b[0]-a[0]), b[1]-a[1])).normalized()
            points.append(top(sign*(u+.031*direction.y), y-.249*direction.x, .191))
        backstitch(points, .55, .044)
        backstitch([top(sign*u, 5.47-2.57*u*u, .196)
                    for u in (j/25 for j in range(8, 25))], .58, .042)
    heel = []
    for i in range(33):
        u = (i-16)/16
        end = 5.25-2.57*u*u
        heel.append([(u, end+t*(7.75-end)) for t in (0, .07, .27, .61, .93, 1)])
    panel(SAND, heel, .19)
    for sign in (-1, 1):
        for j in range(2):
            rows = []
            for i in range(15):
                t = i/14
                u = sign*(.294+.702*t)
                y = -10.97+3.46*j+t*4.85
                rows.append([(u, y+offset) for offset in (-1.09, -.96, 0, .96, 1.09)])
            panel(SHIRT, rows, .192)
            for margin in (-.87, .87):
                backstitch([top(sign*(.301+.69*i/20), -10.97+3.46*j+4.85*i/20+margin, .218)
                            for i in range(1, 21)], .51, .036, SAND)
        # Occhielliera obliqua in due pezzi, con impunture a filo.
        path = []
        for j in range(23):
            y = -14.56+j*.475
            path.append([(sign*(u+.08*j/22), y) for u in (.173, .203, .302, .417, .456)])
        panel(SAND, path, .32)
        for j in range(17):
            m.tube(WHITE, [(*top(sign*(.426+.07*(j+t)/17), -14.02+(j+t)*.56, .359), .037)
                           for t in (0, .36, .72)], 6)

    # Traversino stondato sotto il primo incrocio dei lacci.
    panel(SAND, [[(i/24, -14.97+.39*(i/10)**4+t) for i in range(-10, 11)]
                 for t in (0, .06, .48, .98, 1.13)], .354)
    backstitch([top(i/24, -14.71+.39*(i/10)**4, .371)
                for i in range(-9, 10)], .55, .04)

    # La linguetta sale dietro il fiocco, con i lati imbottiti e ripiegati.
    panel(WHITE, [[(i/32, -14.29+j*.49) for i in range(-8, 9)] for j in range(18)], .235)

    def tongue(u, t, offset):
        y = -7.33+3.51*t+.52*u*u
        z = 10.36+3.15*t-(.87-.42*t)*u*u-.24*u**6
        return local(2.86*u, y-offset*.839, z+offset*.545)

    for slot, width, levels, depth in [
        (WHITE, 1, (0, .09, .42, .72, .951, 1), .245),
        (SHIRT, .521, (.544, .581, .698, .831, .875), .329)
    ]:
        rows = []
        for t in levels:
            row = [tongue(i*width/7, t, depth) for i in range(-7, 8)]
            row += [tongue(i*width/7, t, depth-(.42 if slot == WHITE else .117)) for i in range(7, -8, -1)]
            rows.append(row)
        m.loft(slot, rows)
    backstitch([tongue(i/12, .938, .263) for i in range(-11, 12)], .47, .041, SAND)
    # Il collarino è concavo sotto i malleoli, rialzato verso il tallone.
    # Il bordino ripiega sopra il camoscio e abbraccia il calzino.
    for sign in (-1, 1):
        collar = []
        seam = []
        for i in range(29):
            a = .491+(pi-.491)*i/28
            x, y = sin(a), cos(a)
            rise = 9.18+2.04*y*y+.51*max(y, 0)+.16*s*sign
            sx = 3.87+.22*y
            sy = 5.36-.68*y
            row = []
            for w, dz in [(-.1, -1.79), (.3, -1.44), (.47, -.73), (.43, -.17),
                          (.24, .12), (-.12, .19), (-.398, -.08), (-.55, -.68)]:
                row.append(local(sign*(sx+w)*x, -(sy+w)*y, rise+dz))
            collar.append(row)
            seam.append(local(sign*(sx+.465)*x, -(sy+.465)*y, rise-.48))
        m.loft(SAND, collar if sign < 0 else collar[::-1])
        backstitch(seam, .48, .048)
    panel(SHIRT, [[(i/24, 5.4+j*.282) for i in range(-11, 12)] for j in range(9)], .339)

    # Cinque coppie di occhielli, con bordo e foro scuro.
    for j in range(5):
        y = -13.49+1.94*j
        u = .315+.018*j
        for sign in (-1, 1):
            center = top(sign*u, y, .358)
            across = (top(sign*u+.01, y)-top(sign*u-.01, y)).normalized()
            tangent = (top(sign*u, y+.05)-top(sign*u, y-.05)).normalized()
            normal = across.cross(tangent).normalized()
            tangent = normal.cross(across)
            rings = []
            for r, h in [(.42, -.055), (.43, .033), (.365, .107), (.284, .088), (.26, -.055)]:
                rings.append([center+across*r*cos(a)+tangent*r*sin(a)+normal*h
                              for a in (tau*k/16 for k in range(16))])
            m.loft(SOLE, rings, closed=True)
            if j < 4:
                path = []
                for i in range(17):
                    t = i/16
                    v = sign*(u*(1-t)-(u+.018)*t)
                    height = .393+(.30+sign*.22)*sin(pi*t)**.53
                    path.append((*top(v, y+1.94*t, height), .259))
                m.tube(WHITE, path, 10)
            else:
                sweep(m, WHITE, [(*top(sign*u*f, y-d, h), .25) for f, d, h in [
                    (1, 0, .35), (.82, .22, .76), (.41, .5, .99), (0, .68, 1.17)]], 10)
    # Le asole si piegano sul collo della scarpa. I capi scendono sui fianchi.
    for sign in (-1, 1):
        sweep(m, WHITE, [(*local(x*sign, y, z), .246) for x, y, z in
                         [(0, -6.31, 12.21), (2.12, -6.64, 12.75), (4.39, -7.16, 11.88),
                          (5.14, -8.13, 10.93), (4.88, -8.68, 10.08), (3.77, -8.38, 10.54),
                          (1.63, -7.52, 12.12), (0, -6.41, 12.42)]], 9, 3)
        sweep(m, WHITE, [(*local(x*sign, y, z), .224) for x, y, z in
                         [(0, -6.38, 12.39), (1.69, -7.34, 12.41),
                          (3.56, -8.32, 11.47), (5.36, -8.81, 9.42), (6.16, -9.83, 6.72)]], 8, 3)
    egg(m, WHITE, *local(0, -6.39, 12.43), .72, .65, .56)

    # Maglia a coste sul calzino. Le pieghe corte sul davanti accompagnano
    # la flessione del piede e spariscono sotto il risvolto.
    sock = []
    for z, w, d in SOCK:
        row = []
        for j in range(SOCK_SIDES):
            a = tau*j/SOCK_SIDES
            t = max(0, min(1, (z-9)/7))
            rib = .094*cos(30*a)+.038*sin(3*a+.79*z)
            pinch = .21*sin(2.45*z+.94*sin(a))*exp(-((z-13.2)/1.7)**2)
            v = local((w+rib)*sin(a), .15-(d+rib+pinch)*cos(a), z)
            straight = Vector((s*10.91+(w+rib)*sin(a), .15-(d+rib)*cos(a), z))
            row.append(v.lerp(straight, t))
        sock.append(row)
    m.loft(WHITE, sock)


# Proporzioni ricavate dai contorni frontali a pari altezza. La stessa
# trasformazione sposta le articolazioni, i capi e i dettagli cuciti.
ARM_SHIFT = 1.62
STANCE = 1.138


def limb_point(point):
    v = Vector(point)
    v.x += math.copysign(ARM_SHIFT, v.x)
    v.z += 1.91
    return v


def ease(t):
    t = min(1., max(0., t))
    return t*t*(3-2*t)


def drape_profile(v):
    """Stesso taglio sui due lati della cucitura fra busto e manica, in cm."""
    x, y, z = v
    center = ease((23-abs(x))/9)
    chest = ease((141-z)/17)
    # Il pannello segue la curva della schiena e si stacca dal bacino.
    # La costa davanti resta lunga, quella dietro supera la seduta.
    v.y += y*(.175*center*chest+.105*(1-center)*ease((z-108)/15))
    v.x *= 1+.039*ease((87-z)/10)*center
    v.z += 2.67*ease((y+5)/17)*ease((95-z)/16)*center
    # Lo scollo si abbassa al centro e conserva il risvolto alla nuca.
    v.z -= 2.49*ease(-y/8)*ease((z-121)/13)*ease((16-abs(x))/7)
    # Il risvolto lascia libera la gola, anche nella vista di profilo.
    v.z -= 2.26*ease((6-y)/8)*ease((z-127)/10)*ease((16-abs(x))/6)
    # La linea della spalla cala verso il braccio senza scalini allo scalfo.
    outer = exp(-((abs(x)-23)/6.7)**2)*ease((z-116)/13)
    v.z -= 1.66*outer
    v.x += math.copysign(.48*outer, x)


def fit(m, sections):
    for part, _, start, end in sections:
        if part == "neck":
            # La testa ora è nello stesso spazio del collo.
            blend_nape(m, start, end)
            continue
        for i in range(start, end):
            v = m.vertices[i]
            if part == "trunk":
                # L'agio è maggiore all'orlo. L'inserto sotto il collo
                # segue la nuova inclinazione delle clavicole.
                v.x *= 1.098-.047*exp(-((v.z-139)/6)**2)
                v.z += 1.91+.45*exp(-((v.z-137)/7)**2)
                drape_profile(v)
                v.y -= 3.14*ease((v.z-135)/7)
            elif part in ("hand", "arm"):
                m.vertices[i] = limb_point(v)
                if part == "arm":
                    drape_profile(m.vertices[i])
            elif part == "trousers":
                v.x *= STANCE*(1-.036*ease((v.z-66)/7))
                v.y *= 1+.08*ease((v.z-16)/8)*ease((75-v.z)/11)
            elif part == "shoe":
                v.x = math.copysign(8.97*(STANCE-1), v.x)+v.x
            elif part == "head":
                v.x *= 1.052
                v.y -= 3.14


def neck(m, delta):
    """Sezioni nelle coordinate finali del busto, dal girocollo alla nuca."""
    profile = [(129, 7.28, 8.9, -.23), (132, 6.69, 8.1, -.28),
               (134.4, 5.82, 6.75, -.85), (136.54, 5.19, 5.81, -1.32),
               (139.62, 4.65, 5.24, -2.04), (141.41, 4.46, 5.12, -2.52),
               (142.46, 4.47, 5.12, -2.72), (142.81, 4.53, 5.21, -2.83)]
    cols = len(m.jaw_rim)
    last = None
    for z, w, d, cy in profile:
        row = []
        for i in range(cols):
            a = tau*(i-cols//2)/cols
            # I due rilievi laterali risalgono dalla clavicola verso l'orecchio.
            side = exp(-((cos(a)-.58+.104*(z-140))/.215)**2-((z-141)/5.28)**2)
            throat = exp(-((z-140.92)/1.21)**2-(sin(a)/.38)**2)*max(0, cos(a))
            under = ease((z-141.41)/1.4)
            front = max(0, cos(a))
            y = cy-(d+.19*side+.266*throat)*cos(a)-1.81*under**3*front**2
            h = z+1.66*ease((z-139)/4)*(1-cos(a))*.5
            if z > 139.62 and front > .001:
                motion = -1.69*front**1.33*ease((z-139.62)/3.35)
                delta[len(m.vertices)+i] = (0, -.09*motion, motion)
            row.append(((w+.24*side)*sin(a), y, h))
        current = ring(m, row)
        if last is None:
            m.face(reversed(current), SKIN)
        else:
            band(m, SKIN, last, current)
        last = current
    band(m, SKIN, last, m.jaw_rim)


def blend_nape(m, start, end):
    # Sul retro gli anelli del sorriso erano ammassati e la curva della nuca
    # invertiva la pendenza in 2 mm. Raccordarli in spazio busto prima del rig.
    # I vertici anteriori (mento, labbra, lingua) conservano tutte le forme.
    cols = len(m.jaw_rim)
    for i, jaw in enumerate(m.jaw_rim):
        blend = ease((.44-cos(tau*(i-cols//2)/cols))/.44)
        if not blend:
            continue
        # Dal quarto anello del collo fino alla quota della base del naso.
        strip = [*range(start+3*cols+i, end, cols), *range(jaw, jaw+15*cols, cols)]
        points = [m.vertices[k] for k in strip]
        for _ in range(7):
            points[1:-1] = [(a+2*b+c)*.25 for a, b, c in zip(points, points[1:], points[2:])]
        for k, v in zip(strip, points):
            m.vertices[k] = m.vertices[k].lerp(v, blend)


def bind_preview(obj, sections, digits, buttons):
    """Scheletro ridotto per la prova di posa in Blender. Manca il confronto col manichino del 007."""
    data = bpy.data.armatures.new("ProvaPosa")
    rig = bpy.data.objects.new("Armature", data)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")

    def bone(name, parent, a, b):
        joint = data.edit_bones.new(name)
        joint.head, joint.tail = Vector(a)/100, Vector(b)/100
        if parent:
            joint.parent = data.edit_bones[parent]

    finger_weights = {}
    bone("root", None, (0, 0, 0), (0, 0, 10))
    trunk = ["pelvis", "spine_01", "spine_02", "spine_03", "spine_04", "spine_05",
             "neck_01", "neck_02", "head"]
    levels = [85, 94, 103, 112, 121, 129, 138, 143, 148, 172]

    def joint(z):
        return 0, -3.14*ease((z-135)/7), z

    for i, name in enumerate(trunk):
        bone(name, trunk[i-1] if i else "root", joint(levels[i]), joint(levels[i+1]))
    for s, suffix in [(-1, "_r"), (1, "_l")]:
        shoulder = limb_point((s*16, 0, 130))
        elbow = limb_point((s*34, 0, 107))
        wrist = limb_point((s*50.5, -8.5, 84.9))
        bone("clavicle"+suffix, "spine_05", (s*3, 0, 132), shoulder)
        bone("upperarm"+suffix, "clavicle"+suffix, shoulder, elbow)
        bone("lowerarm"+suffix, "upperarm"+suffix, elbow, wrist)
        bone("hand"+suffix, "lowerarm"+suffix, wrist, limb_point((s*56, -11.2, 77.1)))
        for label, (chain, inward, skin) in digits[suffix].items():
            names = ["hand"+suffix]
            for j, (a, b) in enumerate(zip(chain, chain[1:]), 1):
                name = f"{label}_{j:02d}{suffix}"
                bone(name, names[-1], limb_point(a), limb_point(b))
                joint = data.edit_bones[name]
                joint.use_connect = j > 1
                # X locale positiva chiude il dito, anche sulla mano opposta.
                joint.align_roll(inward)
                names.append(name)
            for row, coordinate in skin:
                segment = min(2, int(coordinate))
                for index in row:
                    # I ponti fra due dita restano solidali con il palmo.
                    if index in finger_weights:
                        finger_weights[index] = ("hand"+suffix, None, 0)
                    else:
                        finger_weights[index] = (names[segment], names[segment+1], coordinate-segment)
        knee = (s*STANCE*9.17, -1, 46)
        ankle = (s*STANCE*8.97, 0, 9)
        toe = (s*(8.97*STANCE+12*sin(FOOT_ANGLE)), -12*cos(FOOT_ANGLE), 4)
        bone("thigh"+suffix, "pelvis", (s*STANCE*8.2, 0, 85), knee)
        bone("calf"+suffix, "thigh"+suffix, knee, ankle)
        bone("foot"+suffix, "calf"+suffix, ankle, toe)
        bone("ball"+suffix, "foot"+suffix, toe, (s*(8.97*STANCE+19*sin(FOOT_ANGLE)), -19*cos(FOOT_ANGLE), 3))
    bpy.ops.object.mode_set(mode="OBJECT")
    groups = {b.name: obj.vertex_groups.new(name=b.name) for b in data.bones}

    def assign(index, first, second=None, t=0):
        weight = min(1., max(0., t))
        if weight < 1:
            groups[first].add([index], 1-weight, "REPLACE")
        if weight > 0:
            groups[second].add([index], weight, "REPLACE")

    def hip_weights(index, point):
        # La stessa deformazione per lana e velluto, senza scegliere
        # arbitrariamente una sola coscia sui vertici comuni al cavallo.
        x, _, z = point
        saddle = ease((z-59)/10)
        center = saddle*(1-ease(abs(x)/10))
        amount = ease((85-z)/14)*(1-.56*center)
        left = ease(.5+x/(1.4+11*saddle))
        for bone_name, weight in (("pelvis", 1-amount), ("thigh_l", amount*left),
                                  ("thigh_r", amount*(1-left))):
            if weight > 0:
                groups[bone_name].add([index], weight, "REPLACE")

    anchors = {start+i: center for start, center, size in buttons for i in range(size)}
    for part, suffix, start, end in sections:
        if part == "hand":
            wrist, axis, _, _ = wrist_frame(1 if suffix == "_l" else -1)
            wrist = limb_point(wrist)
        for i in range(start, end):
            point = anchors[i] if i in anchors else obj.data.vertices[i].co*100
            x, y, z = point
            if part == "trousers":
                suffix = "_l" if x > 0 else "_r"
            x = abs(x)
            if part in ("neck", "head") and z >= 138:
                # La mandibola segue la testa prima della nuca. La stessa
                # curva sui due lati della giunzione evita una piega a collare.
                rigid = ease((z-138)/(9.6-4.8*ease((-y-2.)/6.)))
                if rigid >= 1:
                    assign(i, "head")
                else:
                    top = ease((z-138)/5)
                    for joint, weight in (("neck_01", (1-rigid)*(1-top)),
                                          ("neck_02", (1-rigid)*top), ("head", rigid)):
                        if weight > 0:
                            groups[joint].add([i], weight, "REPLACE")
            elif part in ("trunk", "neck"):
                if z < 85:
                    hip_weights(i, point)
                    continue
                k = max(0, min(len(trunk)-2, sum(z > h for h in levels)-1))
                assign(i, trunk[k], trunk[k+1], (z-levels[k])/(levels[k+1]-levels[k]))
            elif part == "arm":
                x -= ARM_SHIFT
                z -= 1.91
                if z > 95:
                    # Anche il camoscio usa la bisettrice del gomito. Sul
                    # dorso la transizione è più larga per tenere la toppa tesa.
                    along = .60*(x-34) + .15*(-y) + .79*(107-z)
                    width = 8.6+1.6*ease((y+1)/6)
                    assign(i, "upperarm"+suffix, "lowerarm"+suffix, ease(.5+.5*along/width))
                else:
                    assign(i, "lowerarm"+suffix, "hand"+suffix, (x-50.5+84.9-z+4)/8)
            elif part == "hand":
                if i in finger_weights:
                    assign(i, *finger_weights[i])
                else:
                    t = (obj.data.vertices[i].co*100-wrist).dot(axis)
                    assign(i, "lowerarm"+suffix, "hand"+suffix, (t+4.4)/7.6)
            elif part == "trousers":
                if z > 59:
                    hip_weights(i, point)
                elif z > 23:
                    assign(i, "thigh"+suffix, "calf"+suffix, (53-z)/14)
                else:
                    assign(i, "calf"+suffix, "foot"+suffix, (14-z)/6)
            elif part == "shoe":
                if i >= end-SOCK_SIDES*len(SOCK):
                    assign(i, "calf"+suffix, "foot"+suffix, (16.15-z)/5.94)
                else:
                    # Flesso in asse con il metatarso anche a piede ruotato.
                    along = (x-8.97*STANCE)*sin(FOOT_ANGLE)-y*cos(FOOT_ANGLE)
                    bend = min(1., max(0., (along-9)/6))
                    assign(i, "foot"+suffix, "ball"+suffix, bend*bend*(3-2*bend))
            else:
                assign(i, part+suffix)
    # Un solo campo di pesi attraversa la cucitura. Con la pelle lineare
    # le prime file della manica non devono ruotare di colpo con l'omero.
    for part, _, start, end in sections:
        if part not in ("trunk", "arm"):
            continue
        for i in range(start, end):
            point = anchors[i] if i in anchors else obj.data.vertices[i].co*100
            x, z = abs(point.x), point.z
            side = "_l" if point.x > 0 else "_r"
            # Sfumare in X lasciava uno spigolo obliquo sulla manica nella
            # spinta all'indietro. Usa la distanza lungo l'omero e conserva
            # il campo della cucitura nei primi centimetri sotto la spalla.
            along = .616*(x-16-ARM_SHIFT)+.788*(131.91-z)
            blend = 1-ease((along-11)/8) if part == "arm" else ease((z-102)/19)*ease((x-5)/6)
            if not blend:
                continue
            origin, reach = (11.5, 20.5) if part == "arm" else (13, 16)
            upper = ease((x-origin-.18*(z-121))/reach)*ease((z-107)/10)
            clavicle = ease((x-6)/10)*ease((z-99)/18)
            mix = {"spine_04": (1-upper)*(1-clavicle), "clavicle"+side: (1-upper)*clavicle,
                   "upperarm"+side: upper}
            current = {obj.vertex_groups[g.group].name: g.weight for g in obj.data.vertices[i].groups
                       if obj.vertex_groups[g.group].name in groups}
            for name in sorted(current.keys() | mix.keys()):
                w = current.get(name, 0)*(1-blend)+mix.get(name, 0)*blend
                if w:
                    groups[name].add([i], w, "REPLACE")
                elif name in current:
                    groups[name].remove([i])
    obj.parent = rig
    deform = obj.modifiers.new("ProvaPosa", "ARMATURE")
    deform.object = rig
    deform.use_deform_preserve_volume = True


def settle(m, sections):
    """Assesta il cardigan sulla sagoma interna prima di cucirvi tasche e bordi."""
    from mathutils.kdtree import KDTree
    import numpy as np

    # Vestibilità dei pantaloni. Il centro resta continuo al cavallo e
    # la riduzione tocca insieme le coste, i rammendi e le impunture.
    for part, _, start, end in sections:
        if part == "shoe":
            for v in m.vertices[start:end]:
                v.x -= 1.94 if v.x > 0 else -1.94
                v.z += max(0, v.z-2.67)*.104
        if part != "trousers":
            continue
        for index in range(start, end):
            p = m.vertices[index]
            a = min(1., max(0., (p.z-49)/17))
            axis = min(10.88, 10.36+.019*(45-p.z))*(1 if p.x > 0 else -1)
            narrow = .894+.031*exp(-((p.z-18)/6)**2)-.015*exp(-((p.z-40)/5)**2)
            p.x = (1-a)*(axis*.979+(p.x-axis)*narrow)+a*.938*p.x
            p.x -= (1 if p.x > 0 else -1)*(1-a)*min(1.71, .90+.021*(55-p.z))
            p.y *= .889+.037*a
            # Abbassa il risvolto dietro al tallone e lo solleva appena sopra
            # la linguetta. La variazione si perde alla base del polpaccio.
            p.z -= (.91+.086*p.y)*min(1., max(0., (28-p.z)/8))

    # Superficie di calcolo. Gli scalfi condividono sia le molle del busto
    # sia quelle delle maniche. Il bordo del collo è sostenuto dalle spalle.
    ids = m.body+m.arms[-1]+m.arms[1]
    count = len(m.body)
    index = {v: i for i, v in enumerate(ids)}
    rest = np.array([m.vertices[v][:] for v in ids])
    seams = [index[v] for v in m.seams]
    z = rest[:, 2]
    x = np.abs(rest[:, 0])
    body = np.arange(len(ids)) < count
    fitted = rest.copy()
    # Sul torace e sui fianchi rimane un agio di circa un centimetro.
    width = np.interp(z, [71, 77, 84, 99, 110, 117, 129, 135, 139],
                      [.931, .914, .909, .881, .876, .873, .929, .954, 1])
    fitted[body, 0] *= width[body]
    fitted[body, 1] *= np.interp(z[body], [71, 87, 100, 114, 132, 139], [.925, .9, .877, .89, .93, 1])
    fitted[~body, 0] *= 1-.069*np.clip((z[~body]-114)/12, 0, 1)
    fitted[:, 2] -= .94*np.exp(-((x-17)/4.3)**2-((z-133)/5)**2)
    fitted[:, 2] -= 1.49*np.exp(-((x-15)/4.4)**2-((z-118)/3.2)**2)
    # La massa dell'orlo e l'apertura dei due lembi distribuiscono la trazione.
    fitted[body, 2] += (.80*np.sin(rest[body, 0]*.15-.72)+.63*np.sign(rest[body, 1]))*np.exp(
        -((z[body]-74)/11)**2)
    fitted[body, 0] += .72*np.sign(rest[body, 0])*np.exp(-((z[body]-72)/8)**2-(x[body]/7)**2)

    springs = set()
    for face in m.faces:
        if len(face) == 4 and all(v in index for v in face):
            a, b, c, d = (index[v] for v in face)
            for i, j in [(a, b), (b, c), (c, d), (d, a), (a, c), (b, d)]:
                springs.add((min(i, j), max(i, j)))
    a, b = np.asarray(sorted(springs)).T
    target = np.linalg.norm(fitted[b]-fitted[a], axis=1)
    degree = np.bincount(np.r_[a, b], minlength=len(ids)).clip(min=1)[:, None]
    # Sezioni ellittiche del bacino, della vita, del torace e della clavicola.
    cross = [71, 80, 90, 101, 111, 121, 127, 134, 139]
    radii = np.array([np.interp(z, cross, values) for values in [
        [15.52, 15.71, 14.76, 12.62, 12.82, 13.23, 13.97, 12.52, 6.05],
        [10.22, 10.51, 10.35, 8.86, 9.03, 9.79, 10.17, 8.17, 6.02]]]).T
    pin = np.where(body, .027, .093)
    pin[z > 135.9] = .83
    pin[(z < 91) & ~body] = .91
    pin[(x < 5) & (rest[:, 1] < 0)] = .15
    pin[seams] = .081
    axis = np.zeros_like(rest)
    axis[:, 2] = 1
    gravity = .077+.051*np.exp(-((z-80)/8)**2)
    p = fitted.copy()
    velocity = np.zeros_like(p)
    for _ in range(40):
        old = p.copy()
        p += .77*velocity - gravity[:, None]*axis
        for _ in range(4):
            edge = p[b]-p[a]
            strain = 1-target/np.maximum(np.linalg.norm(edge, axis=1), 1e-6)
            force = edge*strain[:, None]
            impulse = np.zeros_like(p)
            np.add.at(impulse, a, force)
            np.add.at(impulse, b, -force)
            p += .94*impulse/degree
            p += pin[:, None]*(fitted-p)
            # La stoffa scivola sulla sagoma. Un vincolo di curvatura elimina
            # lo spigolo della giunzione e lascia aperto lo spazio sotto il braccio.
            distance = np.linalg.norm(p[:, :2]/radii, axis=1)
            contact = body & (distance < 1) & (z < 135)
            p[contact, :2] /= distance[contact, None].clip(min=.2)
            mean = np.zeros_like(p)
            np.add.at(mean, a, p[b])
            np.add.at(mean, b, p[a])
            bend = mean/degree-p
            p[seams] += .39*bend[seams]
            p += .109*bend*np.exp(-((z-126)/9)**2)[:, None]
        velocity = p-old

    # Il lato interno del giro manica percorre un arco molto più breve della
    # testa. Ripartire le prime sezioni evita che si accavallino sotto l'ascella.
    for side in (-1, 1):
        start = 28 if side > 0 else 0
        rings = np.array(seams[start:start+28]+[index[v] for v in m.arms[side][:28*6]]).reshape(-1, 28)
        inner = np.clip((124.5-p[rings[0], 2])/7.0, 0, 1)
        # Lo scalfo sale verso la piega ascellare. Il margine anteriore e
        # quello posteriore rientrano nel torace senza formare una punta.
        p[rings[0], 2] += 1.79*inner
        p[rings[0], 0] -= side*1.14*inner
        p[rings[0], 1] *= 1+.115*inner
        for k in range(1, 6):
            t = k/6
            middle = (1-t)*p[rings[0]] + t*p[rings[-1]]
            middle[:, 2] += (2.08-2.33*inner)*np.sin(t*np.pi)
            middle[:, 0] -= side*inner*1.41*np.sin(t*np.pi)
            fade = (inner*.68+.31)[:, None]
            p[rings[k]] += fade*(middle-p[rings[k]])
        for _ in range(4):
            q = p[rings]
            p[rings[1:-1]] += .36*((q[:-2]+q[2:])*.5-q[1:-1])
        # Deformazione continua della stoffa su clavicola e deltoide.
        for _ in range(6):
            smooth = np.zeros_like(p)
            np.add.at(smooth, a, p[b])
            np.add.at(smooth, b, p[a])
            indices = rings[:4]
            p[indices] += .24*(smooth[indices]/degree[indices]-p[indices])
        # Accompagna il giro della manica sul fianco nella zona di compressione.
        p[rings[0], 0] -= side*inner*1.08
        p[rings[0], 2] += inner*.79
        p[rings[1], 0] -= side*inner*.58
        # Il bordo sopra la spalla segue la pendenza della clavicola.
        cap = p[rings[0]]
        slope = np.clip((cap[:, 2]-122)/10, 0, 1)
        p[rings[0], 0] += 1.99*side*slope
        p[rings[1], 0] += .45*side*slope
        p[rings[0], 2] += 1.09*slope
        p[rings[1], 2] -= .29*slope
        for k in range(1, 6):
            p[rings[k], 0] -= side*.62*slope*np.sin(k*np.pi/6)
            # La calata segue il profilo della spalla. Una piega corta parte
            # dalla cucitura e si perde verso la parte alta del braccio.
            p[rings[k], 2] += (1.52-.26*k)*slope
            p[rings[k], 1] *= 1+.052*np.sin(k*1.1-.6*side)
        # Schiaccia la maglia sotto la cucitura e spiana la parte alta del
        # deltoide. Al di sotto, la piega devia in diagonale verso l'ascella.
        for k in range(1, 6):
            row = rings[k]
            d = k-2.17+.67*(1-slope)
            depth = -.22*np.exp(-(d/.99)**2)+.12*np.exp(-((d-1.42)/1.26)**2)
            p[row, 2] += depth*slope
            p[row, 1] *= 1+.11*depth+.043*np.sin(.62*p[row, 2]+k)*inner
    # La piega laterale si perde nel bordo della tasca.
    side = np.exp(-((np.abs(p[:, 0])-13.4)/4.3)**2)
    fold = np.sin((p[:, 2]-.52*p[:, 0])*.65 + p[:, 1]*.19)
    tension = np.exp(-((p[:, 2]-103)/10)**2)
    # Il peso dei pannelli tiene il fianco quasi verticale fra scalfo e tasca.
    ease = np.exp(-((p[:, 2]-111.6)/8.4)**2)*np.clip(1-(p[:, 1]/10.8)**2, 0, 1)
    p[body, 0] += (side*(1.67*ease*np.sign(p[:, 0])+1.09*fold*tension))[body]
    p[body, 1] += (1.36*side*fold*tension)[body]

    # Il peso dell'orlo tira il davanti verso il basso. Le spalle sostengono
    # i pannelli, con una piega obliqua che si apre ai lati delle tasche.
    u, v, h = p.T.copy()
    front = np.clip(-v/8, 0, 1)
    span = np.exp(-((h-101)/18)**2)
    bias = np.exp(-((h-99-.78*np.abs(u)+.11*u)/4.3)**2)
    flank = np.exp(-((np.abs(u)-12.3)/4.8)**2)
    p[body, 0] *= (1-.029*span+.021*np.exp(-((h-82)/7)**2))[body]
    p[body, 1] += (front*flank*(.96*bias-.83*np.sin(u*.75+h*.24)*span))[body]
    p[body, 2] += (front*(.69*np.sin(.39*u+.045*h)-.39)*span)[body]
    # La testa della manica cede sotto il suo peso all'esterno, mentre il
    # collo resta sostenuto. L'orlo risale un poco sul fianco della tasca.
    cap = np.exp(-((np.abs(u)-20.5)/5.3)**2-((h-129.5)/5.9)**2)
    p[:, 2] -= .44*cap
    p[:, 0] += .31*np.sign(u)*cap
    p[:, 2] += (1.59+.52*np.sin(.22*u))*np.exp(-((h-77.2)/11)**2)*body
    # I particolari cuciti si spostano con il pannello al quale appartengono.
    for part, suffix, start, end in sections:
        if part not in ("trunk", "arm"):
            continue
        samples = m.body if part == "trunk" else m.arms[1 if suffix == "_l" else -1]
        tree = KDTree(len(samples))
        for v in samples:
            tree.insert(m.vertices[v], index[v])
        tree.balance()
        delta = p-rest
        for v in range(start, end):
            if v in index or (part == "trunk" and m.vertices[v].z > 136.5):
                continue
            near = tree.find_n(m.vertices[v], 8)
            weights = [1/(.92+d*d) for _, _, d in near]
            d = sum((Vector(delta[j])*w for w, (_, j, _) in zip(weights, near)), Vector())
            m.vertices[v] += d/sum(weights)
    for i, v in enumerate(ids):
        m.vertices[v] = Vector(p[i])
    # Ripiega i lembi sotto l'abbottonatura dopo aver assestato le coste.
    # Al centro dello spacco si vede il pantalone che sta sotto al cardigan.
    for row in m.slit:
        a, b = m.vertices[row[0]], m.vertices[row[-1]]
        t = min(1., max(0., (83-(a.z+b.z)*.5)/6))
        # Le estremità della piega risalgono dietro i due bordi a coste.
        # A quota costante il tratto arretrato emerge sotto l'ultima asola
        # quando la camera guarda la giacca dal basso.
        curl = min(1., max(0., (79-(a.z+b.z)*.5)/8))
        a.z += .51*curl
        b.z += .74*curl
        for k, depth in enumerate((-7.52, -7.32, -7.52), 1):
            target = a.lerp(b, k/4)
            target.y = depth
            target.z += (2.65 if k == 2 else 2.37)*curl
            m.vertices[row[k]] = m.vertices[row[k]].lerp(target, t)
    # Due anelli ravvicinati arrotondano la lana. La chiusura piana resta
    # dentro il bacino, senza facce tese da un fianco all'altro in vista.
    for j, index in enumerate(m.body[:len(m.hem[0])]):
        v = m.vertices[index]
        for row, scale, height in zip(m.hem, (.982, .934, .63), (v.z-.18, v.z-.04, 80.)):
            m.vertices[row[j]] = Vector((v.x*scale, v.y*scale, height))


def tailor(m):
    """Distendi la maglia tra giromanica e collo dopo la calzata, in cm."""
    neighbors = {}
    fabric = set(m.body+m.arms[-1][:168]+m.arms[1][:168])
    for face in m.faces:
        if len(face) == 4 and face[0] in fabric:
            for a, b in zip(face, face[1:]+face[:1]):
                neighbors.setdefault(a, set()).add(b)
                neighbors.setdefault(b, set()).add(a)
    weights = {}
    for i in fabric:
        x, y, z = m.vertices[i]
        w = ease((abs(x)-7)/5)*ease((23-abs(x))/6)*ease((z-111)/12)
        if w:
            weights[i] = .52*w
    for _ in range(10):
        mean = {i: sum((m.vertices[j] for j in sorted(neighbors[i])), Vector())/len(neighbors[i])
                for i in weights}
        for i, target in mean.items():
            m.vertices[i] = m.vertices[i].lerp(target, weights[i])
    # Ogni bottone, compresi occhielli e filo, si muove con il punto di
    # cucitura. Con pesi per vertice le cosce schiacciavano il disco di legno.
    # La costa si sposta nella calzata. Cerca il punto sul lembo già deformato
    # e inclina il disco secondo la stoffa. La base penetra nella maglia.
    from mathutils.bvhtree import BVHTree
    band = BVHTree.FromPolygons(m.vertices, m.placket)
    anchors = []
    for start, local in m.buttons:
        center = sum((m.vertices[start+i]-v for i, v in enumerate(local)), Vector())/len(local)
        stitch, normal, _, _ = band.ray_cast((center.x, -40, center.z), (0, 1, 0), 40.)
        if stitch is None:
            raise ValueError(f"Bottone esterno alla costa a {center.z:.1f} cm")
        if normal.y > 0:
            normal.negate()
        facing = Vector((0, -1, 0))
        tilt = facing.rotation_difference(normal.lerp(facing, .38).normalized())
        center = stitch + normal*.19
        for i, v in enumerate(local):
            m.vertices[start+i] = center + (tilt @ v)
        anchors.append((start, stitch, len(local)))
    return anchors


def build(name, panels=None, *, fabric_folder=None):
    m = Model()
    m.portrait = panels is not None
    m.panels = panels if m.portrait else []
    m.buttons = []
    m.gesture = {}
    m.expressions = {}
    m.arms = {}
    digits = {}
    delta, blink = {}, {}
    sections = []

    def section(part, suffix=""):
        start = sections[-1][3] if sections else 0
        sections.append((part, suffix, start, len(m.vertices)))

    head(m, delta, blink)
    hair_shapes = hair(m)
    section("head")
    neck(m, delta)
    section("neck")
    rims = sweater(m)
    section("trunk")
    trousers(m)
    section("trousers")
    for s, suffix in [(-1, "_r"), (1, "_l")]:
        sleeve(m, s, rims[s])
        section("arm", suffix)
        digits[suffix] = hand(m, s)
        section("hand", suffix)
        shoe_parts(m, s)
        section("shoe", suffix)
    settle(m, sections)
    fit(m, sections)
    buttons = tailor(m)
    # Variante 03 ad alta definizione autorizzata per il 006. Il costo in gioco è da misurare.
    obj = m.finish(name, limit=None)
    obj.shape_key_add(name="Basis")
    shapes = [("BoccaAperta", delta), ("OcchiChiusi", blink)]
    shapes.extend(m.expressions.items())
    if not m.portrait:
        shapes.extend(hair_shapes.items())
    if m.gesture:
        shapes.append(("Saluto", m.gesture))
    for label, offsets in shapes:
        key = obj.shape_key_add(name=label, from_mix=False)
        key.value = 0.0
        for i, change in offsets.items():
            key.data[i].co += Vector(change)/100
    if panels is not None:
        # Gruppi di selezione per isolare i capi nella tavola di Blender.
        for label, parts in [("Pantaloni", {"trousers"}), ("Scarpe", {"shoe"}), ("Cardigan", {"arm", "trunk"})]:
            group = obj.vertex_groups.new(name=label)
            for part, _, start, end in sections:
                if part in parts:
                    group.add(list(range(start, end)), 1, "REPLACE")
    bind_preview(obj, sections, digits, buttons)
    if fabric_folder is not None:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from tessuto import dress
        dress(obj.data, m.panels, fabric_folder)
    return obj


if __name__ == "__main__":
    export_model(__file__, build, character=True, with_textures=True)
