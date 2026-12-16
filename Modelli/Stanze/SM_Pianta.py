"""Strelitzia in ceramica. Misure in cm, dal rizoma alle due infiorescenze."""

import sys
from array import array
from math import atan2, cos, exp, pi, radians, sin, tau
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static
from vaso import pot, pot_uv


UP = Vector((0, 0, 1))
LEAVES = ("MI_Foglia", "MI_Lamina", "MI_Germoglio")
STEM, RIB = "MI_Stelo", "MI_Costa"


def direction(angle):
    a = radians(angle)
    return Vector((cos(a), sin(a), 0))


def flex_uv(data, flex):
    """Unreal ribalta V. UV1 identifica il getto e il peso, UV2 la posizione sulla lamina.
    Gli indici del modello sono per vertice, quelli delle UV per angolo di faccia.
    """
    vertices = array("i", [0])*len(data.loops)
    data.loops.foreach_get("vertex_index", vertices)
    fixed = (0., 0., 0., 0.)
    for channel, name in ((0, "Fusto"), (2, "Lembo")):
        layer = data.uv_layers.new(name=name, do_init=False)
        values = array("f")
        for i in vertices:
            record = flex[i] if i < len(flex) else fixed
            values.append(record[channel])
            values.append(1-record[channel+1])
        layer.data.foreach_set("uv", values)
    data.uv_layers.active_index = 0


def blade(m, slot, rows, uv_faces, flex, group):
    """Due pagine con le stesse UV, connesse da un orlo sottile a normali separate.
    Ogni riga contiene la quota V e le coppie di vertici superiore/inferiore.
    Gli orli campionano una striscia di tessuto prossima al taglio.
    """
    base = len(m.vertices)
    n = len(rows[0][1])
    for t, pairs in rows:
        for j, (top, bottom) in enumerate(pairs):
            m.vertices.extend((top, bottom))
            flex.extend([(group, .55+.45*t, t, 2*j/(n-1)-1)]*2)

    def page(u):
        # UV0 ha due campi, lamina a sinistra e picciolo a destra, con margini.
        return (12+872*u)/1024

    def rim(a, b, c, d, x, y, w, h):
        x, w = page(x), page(w)
        uv_faces[len(m.faces)] = ((x, y), (x, h), (w, h), (w, y))
        m.face((a, b, c, d), slot)

    for i, (v, _) in enumerate(rows):
        start = base + 2*n*i
        for j in range(n-1):
            u, end = page(j/(n-1)), page((j+1)/(n-1))
            a = start + 2*j
            if i:
                b = a - 2*n
                prev = rows[i-1][0]
                # La stessa diagonale su entrambe le pagine. Lasciando triangolare
                # le due facce in modo indipendente, le pieghe fini si attraversano.
                for tri, coords in (
                    ((b, a, a+2), ((u, prev), (u, v), (end, v))),
                    ((b, a+2, b+2), ((u, prev), (end, v), (end, prev))),
                ):
                    uv_faces[len(m.faces)] = coords
                    m.face(tri, slot, True)
                    uv_faces[len(m.faces)] = coords[::-1]
                    m.face((k+1 for k in reversed(tri)), slot, True)
            if i == 0:
                rim(a+1, a, a+2, a+3, j/(n-1), .004, (j+1)/(n-1), 0)
            elif i == len(rows)-1:
                rim(a, a+1, a+3, a+2, j/(n-1), 1, (j+1)/(n-1), .996)
        if i:
            a = start
            b = a - 2*n
            rim(a, b, b+1, a+1, 0, v, .004, prev)
            a, b = a + 2*n-2, b + 2*n-2
            rim(b, a, a+1, b+1, 1, prev, .996, v)


def petiole(m, roots, uv_faces, flex, angle, root, elbow, height, slope, rib=()):
    """Le guaine avvolgono il piede dei piccioli e si aprono sul lato interno."""
    radial = direction(angle)
    side = UP.cross(radial)
    phase = angle*1.78 + root*.61
    scale = (.85 if root < 4 else 1) * (1+.075*sin(phase))
    rise = height-30
    reach = min(.38*rise, .88*(elbow-root)/slope) if slope else rise/3

    def center(t):
        # Curva cubica con la stessa tangente della costa all'innesto.
        r = root+(elbow-root)*t*t*(3-2*t)-3*reach*slope*t*t*(1-t)
        z = 30+rise*t + (rise-3*reach)*t*t*(1-t)
        return radial*r + UP*z

    def frame(t):
        p = center(t)
        normal = (center(t+.001)-center(t-.001)).normalized().cross(side)
        # L'attacco al rizoma è largo e schiacciato, la parte alta si arrotonda.
        foot = exp(-((p.z-30)/7.8)**2)
        size = (1.01-.54*t+.16*exp(-((t-.97)/.05)**2))*(1+(scale-1)*(1-t))
        return p, normal, size*(1+.29*foot), .89-.17*foot

    def level(z):
        low, high = 0., 1.
        for _ in range(14):
            t = (low+high)*.5
            if center(t).z < z:
                low = t
            else:
                high = t
        return (low+high)*.5

    # Il terreno segue il centro effettivo della sezione, anche sui gambi inclinati.
    p, _, size, _ = frame(level(32.5))
    roots.append((p[0], p[1], size+.21*scale))

    def pleated(slot, sections, distances=None):
        # La striscia di 128 texel sul lato destro di T_Lamina è periodica
        # intorno al picciolo. La costa e il gambo conservano le stesse fibre.
        n = len(sections[0])
        first = len(m.faces)
        m.loft(slot, sections)

        def uv(row, col):
            length = distances[row] if distances is not None else (sections[row][col % n].z-30)/rise
            # Le guaine hanno una porzione di filamenti propri, lontano dall'innesto.
            if distances is None:
                return .078+.27*length, .45+.17*sin(phase)+.084*col/n
            return (912+96*col/n)/1024, length

        for k in range(len(sections)-1):
            for i in range(n):
                uv_faces[first+k*n+i] = (uv(k,i), uv(k,i+1), uv(k+1,i+1), uv(k+1,i))

    # Il picciolo e la nervatura centrale sono un unico profilo. Il ginocchio
    # si gonfia sul dorso e si orienta gradualmente sul piano della lamina.
    sides = 24
    stalk, distances, stations = [], [], []
    joint = center(1)
    turn = atan2(rib[0][2].dot(frame(1)[1]), rib[0][2].dot(side)) if rib else 0

    def section(p, across, normal, size, flat, d, tip):
        shoulder = exp(-((d+1.6)/1.14)**2) if rib else 0
        socket = exp(-(d/1.26)**2) if rib else 0
        width = size+.105*shoulder+.254*socket
        depth = size*flat+.125*shoulder+.064*socket
        groove = .23*(1-min(1, max(0, d+2)/2)) if rib else .23
        ring = []
        for j in range(sides):
            a = j*tau/sides
            # Le nervature seguono la torsione del fusto fino alla lamina.
            ridge = .032*cos(7*a+.5*sin(phase+2*d/rise))+.038*cos(3*a+phase)
            ridge += .031*cos(10*a)*exp(-((d+3)/6)**2)
            keel = (.08+.13*shoulder)*max(0, -sin(a))**10
            y = depth*(sin(a)-keel)-size*groove*max(0, sin(a))**8
            ring.append(p+(across*(width*cos(a))+normal*y)*(1+ridge*(1-tip)))
        stalk.append(ring)
        stations.append(d)

    levels = [-1/rise]+[(i/23)**1.35 for i in range(24)]
    if rib:
        levels = [t for t in levels if center(t).z < height-5.3]
        levels += [level(height-d) for d in (4.9, 3.8, 3, 2.4, 1.8, 1.35, 1, .6, .35, .17)]
        levels.append(1.)
    for t in levels:
        p, normal, size, flat = frame(t)
        d = -(joint-p).length_squared**.5
        tilt = turn*.5*(1+cos(pi*min(1, -d/7)))
        across = side*cos(tilt)+normal*sin(tilt)
        normal = normal*cos(tilt)-side*sin(tilt)
        if rib:
            blend = exp(-(d/1.55)**2)
            size += (.474-size)*blend
            flat += (1-flat)*blend
        section(p, across, normal, size, flat, d, 0)
        # Lascia 160 texel agli ultimi 5 cm, anche sui getti più alti.
        if rib and d > -5:
            distances.append(.621+.0156*d)
        else:
            distances.append(.024+.519*min(1., (p.z-29)/(rise-4) if rib else (p.z-29)/(rise+1)))

    length = 0
    for i, (t, p, across, normal) in enumerate(rib[1:]):
        length += (p-rib[i][1]).length_squared**.5
        size = .044+.43*(1-t)**1.28
        section(p-normal*(.037*(1-t**4)), across, normal, size, 1, length, t)
        distances.append(.621+.357*t)

    pleated(RIB, stalk, distances)

    group = len(roots)
    def weight_at(z):
        return .55*min(1., max(0., (z-36)/(height-36)))**1.45

    for i, ring in enumerate(stalk):
        if i >= len(levels):
            tip = rib[i-len(levels)+1][0]
            flex.extend([(group, .55+.45*tip, tip, 0)]*sides)
        else:
            for point in ring:
                weight = weight_at(point.z)
                if rib and stations[i] > -1:
                    weight = .55+(.55-weight)*stations[i]
                flex.append((group, weight, 0, 0))

    def sheath(slot, tip, turn, span, layer, dry=False):
        # La guaina abbraccia il gambo in basso. Il margine sale obliquo,
        # le fibre secche si separano e si arricciano sul fianco del getto.
        length = level(tip)
        rings = []
        steps = 8 if dry else 12
        count = 10 if dry else 16
        for k in range(steps+1):
            t = k/steps
            p, normal, size, flat = frame(length*t)
            ring = []
            for j in range(count+1):
                u = 2*j/count-1
                a = turn+span*u*(1-(.63 if dry else .95)*t**1.8)+(.64*sin(phase)+.35*layer)*t
                distance = side*sin(a)-normal*flat*cos(a)
                pleat = .028*sin(15*u+phase+t)+.019*cos(7*u+phase)
                if not dry:
                    relief = .026*cos(27*u+.45*sin(phase+2*t))+.048*exp(-(u/.13)**2)
                    pleat += relief*sin(pi*t)*min(1., max(0., p.z-33.5))
                # Mantieni il lembo chiaro esterno alla guaina verde sottostante.
                # Rientra al margine, senza attraversare la faccia a metà altezza.
                flare = .12*(1-t**1.8)+pleat*(1-t)
                if layer:
                    flare = .36+.046*layer-.093*t+.51*pleat-.088*u**6
                offset = 0
                if dry:
                    flare += t**3*(1.12+.35*sin(phase)+.08*cos(4*u))
                    offset = t**5*(.081*sin(9*u+phase)-.21*u)
                width = .056 if dry else .074
                point = p + distance*(size+scale*flare) + UP*offset
                inner = point-width*distance
                if layer == 1 or (dry and k <= 1):
                    inner = p + distance*(size-.01)
                ring.append((point+width*distance, inner))
            rings.append([x for x, _ in ring] + [y for _, y in reversed(ring)])
        if dry:
            m.loft(slot, rings)
        else:
            pleated(slot, rings)
        for point in m.vertices[len(flex):]:
            flex.append((group, weight_at(point.z), 0, 0))

    sheath(STEM, 47+4*sin(phase), .14*sin(phase), 2.71, 0)
    if root >= 5:
        sheath(RIB, 40+2.6*cos(phase), -.84*cos(phase), 1.55, 1)
    if root >= 8 or angle in (159, 96):
        sheath("MI_FibraSecca", 36.3+1.6*sin(phase), .85*sin(phase), .82, 2, True)
        if cos(phase) > 0:
            sheath("MI_FibraSecca", 35.6, -.95, .41, 2, True)


def leaf(m, roots, uv_faces, flex, index, angle, root, elbow, reach, start, end, lift, width, tint, roll, twist, cuts=()):
    radial = direction(angle)
    side = UP.cross(radial)
    phase = index*2.39
    sway = 4.1*sin(phase+.82)

    def center(t):
        r = elbow+(reach-elbow)*(.46*t+.54*t*t)
        z = start+(end-start)*t+4*lift*t*(1-t)
        return radial*r + UP*z + side*(sway*t*t)

    # La V degli spacchi segue l'inclinazione delle nervature. Linee ravvicinate
    # ai due lati consentono piccoli risvolti senza suddividere tutta la foglia.
    levels = [i/48 for i in range(49) if all(abs(i/48-pos) > .022 for pos, _ in cuts)]
    levels += [pos+d for pos, _ in cuts for d in (-.018, -.006, 0, .006, .018)]
    rows, rib = [], []
    for t in sorted(levels):
        p = center(t)
        axis = (center(t+.001)-center(t-.001)).normalized()
        n = axis.cross(side).normalized()
        turn = radians(roll+twist*t) + .11*sin(7*t+phase) + .39*t**5*cos(phase)
        across = n.cross(axis)*cos(turn) + n*sin(turn)
        normal = axis.cross(across)
        radius = .14+.38*(1-t) + width*sin(pi*t)**.54*(1.09-.14*t)*(1-.43*t**7)
        rib.append((t, p, across, normal))
        pairs = []
        for j in range(-9, 10):
            u = j/9
            curl = 0
            for pos, depth in cuts:
                if depth*u > 0:
                    d = (t-pos)/.007
                    u *= 1-abs(depth)*exp(-d*d)
                    curl += .18*d*exp(-.46*d*d)
            x = abs(u)
            # I due lembi hanno larghezze leggermente diverse.
            span = radius*u*(1+.07*u*sin(phase+3*t)+.024*x*sin(25*t+u+phase))
            fold = .42*x-.51*x**2.5+.09*u*u*sin(6*t+phase)
            fold += x**3*(curl + .1*sin(19*t+phase+u*2.6)+.042*sin(35*t+u+phase))
            fold += .014*x*sin(tau*(12*t-.28*x)+phase)
            point = p + across*span + normal*(radius*fold) + axis*(.29*abs(span))
            half = normal*(.056+.035*(1-x)**3)
            pairs.append((point+half, point-half))
        rows.append((t, pairs))
    petiole(m, roots, uv_faces, flex, angle, root, elbow, start, .46*(reach-elbow)/(end-start+4*lift), rib)
    blade(m, LEAVES[tint], rows, uv_faces, flex, len(roots))


def shoot(m, roots, uv_faces, flex):
    """Al centro del cespo il germoglio si srotola a partire dalla cima."""
    petiole(m, roots, uv_faces, flex, 28, 0, 0, 96, 0)
    rows = []
    for k in range(35):
        t = k/34
        radius = .57+1.79*sin(pi*t)**.63
        pairs = []
        for i in range(37):
            u = i/36
            angle = 2.67*pi*u + 1.74*t
            normal = Vector((cos(angle), sin(angle), 0))
            r = radius*(.48+.52*u) + 2.5*t**3*u**4
            p = Vector((5*t*t, -3*t, 95+57*t-5*t**3*u*u))+normal*r
            pairs.append((p-normal*.05, p+normal*.05))
        rows.append((t, pairs))
    blade(m, LEAVES[2], rows, uv_faces, flex, len(roots))


def flower(m, roots, uv_faces, flex, angle, heading, height, size):
    """Spata a barca con chiglia, labbro, sepali a ventaglio e petali blu accoppiati."""
    radial, along = direction(angle), direction(heading)
    side = UP.cross(along)
    base = radial*23+UP*height

    def local(x, y, z):
        return base+size*(x*along+y*side+z*UP)

    petiole(m, roots, uv_faces, flex, angle, 6, 23, height, .38)
    def bloom_surface(slot, sections):
        # Le striature seguono la lunghezza dei petali e della spata.
        first = len(m.faces)
        m.loft(slot, sections)
        n = len(sections[0])
        for k in range(len(sections)-1):
            u, end = .078+.31*k/(len(sections)-1), .078+.31*(k+1)/(len(sections)-1)
            for i in range(n):
                y, top = .37+.10*i/n, .37+.10*(i+1)/n
                uv_faces[first+k*n+i] = ((u,y), (u,top), (end,top), (end,y))

    rings = []
    for i in range(25):
        t = i/24
        x = -1.7+21*t
        z = .6+4.9*t*t
        w = .1 + 3.2*sin(pi*t**.68)**.76*(1-.45*t)
        ring = []
        for j in range(24):
            a = j*tau/24
            ridge = 1.11*sin(a)-.45*max(0, sin(a))**6
            ring.append(local(x, w*cos(a), z+w*ridge))
        rings.append(ring)
    first = len(m.faces)
    bloom_surface(STEM, rings)
    for i in range(24):
        for j in (3, 8):
            m.surface[first+24*i+j] = (RIB, True)

    def petal(slot, start, tip, arch, width, twist):
        # Sezione a losanga bombata, piegata lungo la nervatura mediana.
        root, end = local(*start), local(*tip)
        bulge = local(*arch)-base
        rings = []
        for k in range(20):
            t = k/19
            center = root + (end-root)*t + bulge*(4*t*(1-t))
            axis = (end-root + bulge*(4-8*t)).normalized()
            u = side.cross(axis).normalized()
            v = axis.cross(u)
            a = twist*(.23+.77*t)
            across = u*cos(a)+v*sin(a)
            normal = axis.cross(across)
            w = size*(.067+width*sin(pi*t)**.68*(1.21-.56*t))
            ring = []
            for j in range(16):
                a = j*tau/16
                ridge = .23*sin(a)+.46*cos(a)**2
                ring.append(center+w*(across*cos(a)+normal*ridge))
            rings.append(ring)
        bloom_surface(slot, rings)

    petal("MI_Sepalo", (2.1, 0, 1.4), (-3.9, -1.2, 15.4), (1.7, -.5, .4), 1.61, -.52)
    petal("MI_Sepalo", (3, .4, 1.8), (3.3, 1.8, 19.7), (1.04, .94, 1.3), 1.84, .93)
    petal("MI_Sepalo", (4.8, -.3, 1.8), (12, -1, 15.8), (-.86, -.9, 1.4), 1.62, -.64)
    petal("MI_Sepalo", (7.2, .4, 2.5), (15.8, 1.6, 12.4), (-1.6, .28, 1.1), 1.17, .81)
    for sign in (-1, 1):
        petal("MI_Indaco", (6, sign*.39, 2), (21.9, sign*.29, 9.5),
              (-.5, sign*.69, .76), 1.08, sign*.78)
    petal("MI_Indaco", (4.4, -.45, 1.8), (7.8, -2.91, 10.6), (-.81, -.93, 1), .94, -.69)
    bloom = m.vertices[len(flex):]
    span = max(p.z for p in bloom)-height
    for point in bloom:
        flex.append((len(roots), .55+.45*max(0., (point.z-height)/span), 0, 0))


def build(name):
    m = Model()
    roots = []
    uv_faces = {}
    flex = []
    # Azimut, raggio al suolo e all'innesto, raggio della punta, quota di innesto e punta,
    # freccia, semilarghezza, colore, inclinazione, torsione e spacchi (quota V, profondità con lato).
    for i, spec in enumerate((
        (  1, 8, 17, 41, 58, 51, 15,  9.6, 1,  13, -38, ((.43, .52), (.7, -.23))),
        ( 63, 8, 15, 37, 54, 53, 12,  8.5, 0, -21,  44, ((.57, -.46),)),
        (124, 8, 17, 42, 62, 69, 13, 10.3, 1, -22,  14, ((.39, .31), (.68, .47))),
        (179, 8, 16, 40, 56, 49, 13,  8.8, 0,  21, -32),
        (241, 8, 18, 42, 64, 62, 16, 10.4, 1,  19, -36, ((.49, -.48), (.61, .22))),
        (308, 8, 16, 38, 55, 52, 12,  8.6, 0, -16,  48, ((.64, .29),)),
        ( 20, 5, 18, 40, 86, 109, 12, 11.1, 0,  19, -33, ((.58, .38),)),
        ( 96, 5, 16, 42, 81,  98, 14, 11.6, 0, -13, -19, ((.47, -.29),)),
        (159, 5, 18, 40, 89, 117, 11, 11.8, 1, -11,  34),
        (246, 5, 16, 40, 88, 106, 13, 10.4, 0,   9,  22, ((.68, -.42),)),
        (307, 5, 18, 42, 83,  93, 13, 10.8, 1,  28, -41, ((.4, .44),)),
        (355, 2.6, 11, 29, 112, 153, 10,  9.9, 0, -23, -10),
        ( 93, 2.6,  9, 17, 120, 170,  6,  8.8, 2,  31, -42),
        (167, 2.6, 11, 28, 117, 156,  9, 11.5, 0, -22,  53, ((.57, .33),)),
        (276, 2.6, 12, 28, 108, 143, 11, 10.4, 1,  23, -34),
    )):
        leaf(m, roots, uv_faces, flex, i, *spec)
    shoot(m, roots, uv_faces, flex)
    flower(m, roots, uv_faces, flex, 212, 161, 125, 1)
    flower(m, roots, uv_faces, flex,  53,  10, 112, .85)
    if len(flex) != len(m.vertices) or len(roots) != 18:
        raise ValueError("Pesi incompleti sui 18 getti della strelitzia")
    pot_rings = pot(m, roots)

    factor = (170 - 36) / (max(v.z for v in m.vertices) - 36)
    for v in m.vertices:
        if v.z > 36:
            v.z = 36 + (v.z - 36)*factor
    obj = m.finish(name, 310000)
    data = obj.data
    uv = data.uv_layers.active.data
    for face, coords in uv_faces.items():
        for i, point in zip(data.polygons[face].loop_indices, coords):
            uv[i].uv = point
    pot_uv(data, pot_rings)
    flex_uv(data, flex)
    data.update()
    return obj


if __name__ == "__main__":
    export_static(__file__, build)
