"""Strelitzia reginae in ceramica. Coordinate in cm. Riferimenti in docs/arte/strelitzia.md."""

import sys
from array import array
from math import atan2, cos, exp, pi, radians, sin, tau
from pathlib import Path
from random import Random

from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_model
from vaso import IVORY, glaze_atlas, pot, pot_uv
from regina import atlas, uv_at


UP = Vector((0, 0, 1))
GREEN = "MI_Foglia"  # Segnaposto di comune.py, rinominato a fine costruzione.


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


def blade(m, field, rows, uv_faces, flex, group):
    """Due pagine cucite lungo l'orlo. Gli spacchi hanno labbra di spessore reale."""
    base = len(m.vertices)
    n = len(rows[0][1])
    for t, pairs in rows:
        for j, (top, bottom, _) in enumerate(pairs):
            m.vertices.extend((top, bottom))
            flex.extend([(group, .55+.45*t, t, 2*j/(n-1)-1)]*2)

    def rim(a, b, c, d, x, y, w, h):
        uv_faces[len(m.faces)] = tuple(uv_at(field, u, v) for u, v in ((x,y), (x,h), (w,h), (w,y)))
        m.face((a, b, c, d), GREEN)

    for i, (v, row) in enumerate(rows):
        start = base + 2*n*i
        for j in range(n-1):
            u, end = j/(n-1), (j+1)/(n-1)
            a = start + 2*j
            if i:
                b = a - 2*n
                prev, last = rows[i-1]
                # La stessa diagonale sui due lati. La U finisce dove si rompe
                # la foglia, senza comprimere tutte le vene dentro uno strappo.
                for tri, coords in (
                    ((b, a, a+2), ((last[j][2],prev), (row[j][2],v), (row[j+1][2],v))),
                    ((b, a+2, b+2), ((last[j][2],prev), (row[j+1][2],v), (last[j+1][2],prev))),
                ):
                    under = tuple(k+1 for k in reversed(tri))
                    reverse = "back" if field != "young" else field
                    for face, region, points in ((tri, field, coords), (under, reverse, reversed(coords))):
                        uv_faces[len(m.faces)] = tuple(uv_at(region, x, y) for x, y in points)
                        m.face(face, GREEN, True)
            if i == 0:
                rim(a+1, a, a+2, a+3, u, .004, end, 0)
            elif i == len(rows)-1:
                rim(a, a+1, a+3, a+2, u, 1, end, .996)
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
    # I fusti seguono tre piccole file nel vaso. L'azimut della foglia
    # può divergere da quello del colletto senza interrompere la tangente.
    origin = Vector((*root, 0))
    root = origin.length
    phase = angle*1.78 + root*.61
    scale = (.85 if root < 4 else 1) * (1+.075*sin(phase))
    rise = height-30
    reach = min(.38*rise, .88*max(0., elbow-origin.dot(radial))/slope) if slope else rise/3

    def center(t):
        # Curva cubica con la stessa tangente della costa all'innesto.
        r = origin.lerp(radial*elbow, t*t*(3-2*t))-radial*(3*reach*slope*t*t*(1-t))
        z = 30+rise*t + (rise-3*reach)*t*t*(1-t)
        return r + UP*z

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

    def pleated(sections, distances=None):
        n = len(sections[0])
        first = len(m.faces)
        m.loft(GREEN, sections)

        def uv(row, col):
            if distances is None:
                return uv_at("sheath", col/n, row/(len(sections)-1))
            return uv_at("stalk", col/n, distances[row])

        for k in range(len(sections)-1):
            for i in range(n):
                uv_faces[first+k*n+i] = (uv(k,i), uv(k,i+1), uv(k+1,i+1), uv(k+1,i))
        region = "sheath" if distances is None else "stalk"
        for k, v in enumerate((.035, .965)):
            cap = first+(len(sections)-1)*n+k
            uv_faces[cap] = tuple(uv_at(region, .5+.07*cos(tau*j/n), v+.008*sin(tau*j/n))
                                  for j in range(n))

    # Il picciolo e la nervatura centrale sono un unico profilo. Il ginocchio
    # si gonfia sul dorso e si orienta gradualmente sul piano della lamina.
    sides = 16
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

    levels = [-1/rise]+[(i/20)**1.35 for i in range(21)]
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
        # Lascia 120 texel agli ultimi 5 cm, anche sui getti più alti.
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

    pleated(stalk, distances)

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

    def sheath(tip, turn, span, layer, dry=False):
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
            m.loft("MI_FibraSecca", rings)
        else:
            pleated(rings)
        for point in m.vertices[len(flex):]:
            flex.append((group, weight_at(point.z), 0, 0))

    sheath(47+4*sin(phase), .14*sin(phase), 2.71, 0)
    if root >= 5:
        sheath(40+2.6*cos(phase), -.84*cos(phase), 1.55, 1)
    if root >= 8 or angle in (163, 97):
        sheath(36.3+1.6*sin(phase), .85*sin(phase), .82, 2, True)
        if cos(phase) > 0:
            sheath(35.6, -.95, .41, 2, True)


def leaf(m, roots, uv_faces, flex, index, angle, root, elbow, reach, start, end, lift, width, tint, roll, twist, cuts=()):
    radial = direction(angle)
    side = UP.cross(radial)
    phase = index*2.39
    sway = 4.1*sin(phase+.82)

    def center(t):
        # Arco del lembo. Il ginocchio parte nella direzione del picciolo.
        r = elbow+(reach-elbow)*(.69*t+.31*t*t)
        z = start+(end-start)*t+4*lift*t*(1-t)
        return radial*r + UP*z + side*(sway*t*t)

    levels = [i/44 for i in range(45) if all(abs(i/44-pos) > .023 for pos, _ in cuts)]
    levels += [pos+d for pos, _ in cuts for d in (-.021, -.005, 0, .005, .021)]
    levels += [.006, .994]
    rows, rib = [], []
    for t in sorted(levels):
        p = center(t)
        axis = (center(t+.001)-center(t-.001)).normalized()
        n = axis.cross(side).normalized()
        turn = radians(roll+twist*t) + .053*sin(7*t+phase) + .17*t**5*cos(phase)
        across = n.cross(axis)*cos(turn) + n*sin(turn)
        normal = axis.cross(across)
        # Base arrotondata, lati quasi paralleli e apice obliquo.
        radius = .11+.34*(1-t) + width*sin(pi*t)**.42*(1-.12*t)*(1-.3*t**9)
        rib.append((t, p, across, normal))
        pairs = []
        for j in range(-10, 11):
            u = j/10
            curl = 0.
            for pos, depth in cuts:
                if depth*u > 0:
                    d = (t-pos)/.004
                    u *= 1-abs(depth)*exp(-d*d)
                    curl += .081*d*exp(-.31*d*d)
            x = abs(u)
            span = radius*u*(1+.064*u*sin(phase+2*t)+.014*x*sin(25*t+u+phase))
            # Sezione a canale. Il margine si arrotola verso la costa e
            # la luce sfiora le pieghe senza rendere la foglia ondulata.
            fold = (.24+.135*sin(4*t+phase))*x + .12*x**5 + .086*u*sin(4*t+phase)
            fold += x**3*(curl + .04*sin(19*t+phase+u*2.6)+.012*sin(35*t+u+phase))
            fold += .009*x*sin(tau*(12*t-.28*x)+phase)
            point = p + across*span + normal*(radius*fold) + axis*((.36-.33*t**6)*abs(span))
            half = normal*(.047+.026*(1-x)**3)
            pairs.append((point+half, point-half, .5+.5*u))
        rows.append((t, pairs))
    petiole(m, roots, uv_faces, flex, angle, root, elbow, start, .69*(reach-elbow)/(end-start+4*lift), rib)
    blade(m, tint, rows, uv_faces, flex, len(roots))


def shoot(m, roots, uv_faces, flex):
    """Al centro del cespo il germoglio si srotola a partire dalla cima."""
    petiole(m, roots, uv_faces, flex, 28, (0, 0), 0, 103, 0)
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
            p = Vector((4*t*t, -3*t, 102+55*t-5*t**3*u*u))+normal*r
            pairs.append((p-normal*.05, p+normal*.05, u))
        rows.append((t, pairs))
    blade(m, "young", rows, uv_faces, flex, len(roots))


def flower(m, roots, uv_faces, flex, root, angle, heading, height, size, opening):
    """Una spata cava, un fiore a tre sepali e un bocciolo ancora avvolto."""
    along = direction(heading)
    side = UP.cross(along)
    base = direction(angle)*23+UP*height

    def local(x, y, z):
        return base+size*(x*along+y*side+z*UP)

    petiole(m, roots, uv_faces, flex, angle, root, 23, height, .26)

    def skin(region, sections):
        first = len(m.faces)
        m.loft(GREEN, sections)
        n = len(sections[0])
        last = len(sections)-1

        def uv(i, j):
            return uv_at(region, i/last, j/n)

        for i in range(last):
            for j in range(n):
                uv_faces[first+i*n+j] = (uv(i,j), uv(i,j+1), uv(i+1,j+1), uv(i+1,j))
        # Taglio trasversale negli stessi colori della sezione terminale.
        for k, row in enumerate((0, last)):
            cap = first+last*n+k
            uv_faces[cap] = tuple(uv_at(region, (.03 if k == 0 else .97)+.01*cos(tau*j/n),
                                       .5+.07*sin(tau*j/n)) for j in range(n))

    # Parete in due strati raccordati ai labbri. La fessura si richiude
    # prima della punta della brattea. La chiglia si innesta sullo scapo.
    rings = []
    for i in range(37):
        t = i/36
        x = -1.35+22.6*t
        z = .14+1.15*sin(pi*t)+(.42+5.4*(1-opening))*t
        w = .065+3.45*sin(pi*t**.56)**.8*(1-.65*t)
        mouth = .12+.82*exp(-((t-.266)/.22)**2)
        ring = []
        for back in (False, True):
            for j in range(21):
                u = (10-j if back else j-10)/10
                a = (pi-mouth)*u
                r = w*(.88 if back else 1)
                ring.append(local(x, .92*r*sin(a), z-r*(cos(a)+.21*max(0., cos(a))**8)+.14*w*u))
        rings.append(ring)
    skin("spathe", rings)

    # Ricettacolo comune, incassato nel ventre della brattea. La base
    # entra nella parete interna e accoglie anche la fioritura successiva.
    rings = []
    for z, x, rx, ry in ((-2.27, 3.48, .32, .33), (-1.52, 3.46, 1.24, .69),
                         (-.46, 3.29, 2.03, .92), (.68, 3.22, 2.44, 1.04),
                         (1.63, 3.4, 2.13, .86), (2.12, 3.66, 1.69, .66),
                         (2.44, 3.76, 1.21, .5), (2.61, 3.91, .39, .14)):
        ring = []
        for j in range(24):
            u = x+rx*cos(tau*j/24)
            ring.append(local(u, ry*sin(tau*j/24), z+5.4*(1-opening)*(u+1.35)/22.6))
        rings.append(ring)
    skin("bud", rings)

    def petal(region, start, tip, arch, width, twist, wing=False):
        x, y, z = start
        root = local(x, y, z+5.4*(1-opening)*(x+1.35)/22.6)
        end = local(*tip)
        bulge = local(*arch)-base
        rings = []
        for k in range(29):
            t = k/28
            center = root + (end-root)*t + bulge*(4*t*(1-t))
            tangent = end-root + bulge*(4-8*t)
            if wing:
                # All'uscita dalla fessura il nettario è ancora stretto.
                # Le ali si allargano solo sopra il labbro della spata.
                center += UP*size*3.6*t*(1-t)**3
                tangent += UP*size*3.6*(1-4*t)*(1-t)**2
            axis = tangent.normalized()
            u = side.cross(axis).normalized()
            v = axis.cross(u)
            a = twist*(.51+.49*t) + .11*sin(5*t)
            across = u*cos(a)+v*sin(a)
            normal = axis.cross(across)
            # Le due ali del nettario si stringono intorno allo stilo.
            bulge_width = sin(pi*t)**.72*(1.18-.48*t)
            if wing:
                bulge_width = .22*sin(pi*t)**.51 + .89*exp(-((t-.34)/.167)**2)
            w = size*(.045+width*bulge_width)
            ring = []
            for j in range(20):
                a = j*tau/20
                f = cos(a)
                ridge = (.055*size+.085*w)*sin(a)+w*(.35*f*f+.06*exp(-(f/.16)**2))
                ring.append(center+across*(w*f)+normal*ridge)
            rings.append(ring)
        skin(region, rings)

    # La seconda testa è all'inizio dell'apertura. I tre sepali sono
    # ravvicinati e il nettario è più inclinato rispetto alla spata.
    petal("orange", (3, .04, 1.15), (4.4-9*opening, 1.75, 15.6), (1.45, .37, .75), 1.46, -.93)
    petal("orange", (3.4, .18, 1.36), (5.4-2*opening, 1.8, 21), (1.14, .31, .64), 1.72, .76)
    petal("orange", (3.6, -.35, 1.43), (6.3+6*opening, -2.6, 18.3), (-.85, -.93, 1.3), 1.83, -.34)
    tip_z = 13.5-5.8*opening
    tip_x = 13.6+4.4*opening
    for sign in (-1, 1):
        petal("blue", (4.5, sign*.15, 1.7), (tip_x, sign*.055, tip_z),
              (-.94, sign*.52, 1.14), 1.33, sign*.78, True)
    petal("blue", (4.6, .13, 1.88), (7.94, .72, 5.32), (.18, .46, .74), .65, .61)
    # Lo stilo avorio sporge fra le ali e porta qualche granello di polline.
    tip = local(tip_x, 0, tip_z)
    out = (tip-local(4.5-3.76, 0, 1.7+4.56)).normalized()
    skin("pollen", [[tip + out*length*size + (side*cos(j*tau/10)+UP*sin(j*tau/10))*r*size
                     for j in range(10)] for length, r in ((-.56,.046), (.02,.125), (1.6,.083), (2.1,.033))])
    rng = Random(766)
    for i in range(25):
        a = rng.uniform(.14, pi-.14)
        length = rng.uniform(.12, 1.53)
        p = tip+out*size*length+(side*cos(a)+UP*sin(a))*(.124-.026*length)*size
        r = rng.uniform(.031,.055)*size
        skin("pollen", [[p+out*d*r+(side*cos(j*tau/5)+UP*sin(j*tau/5))*w*r
                         for j in range(5)] for d, w in ((-.91,.46), (0,1), (.91,.46))])
    # Punta della fioritura successiva, ancora protetta dalla spata.
    petal("bud", (1.55, -.17, .41), (-2.45, -.48, 8.6+opening*4), (.83, -.29, .8), .78, .78)

    bloom = m.vertices[len(flex):]
    span = max(p.z for p in bloom)-height
    for point in bloom:
        flex.append((len(roots), .55+.45*max(0., (point.z-height)/span), 0, 0))


def build(name, fabric_folder=None):
    if fabric_folder is not None:
        atlas(fabric_folder)
        glaze_atlas(fabric_folder)
    m = Model()
    roots = []
    uv_faces = {}
    flex = []
    # Tre ventagli sfalsati. Coppie alternate da fuori verso il centro.
    # Azimut, colletto XY, raggio al ginocchio e alla punta, quote, freccia,
    # semilarghezza, maturità, inclinazione, torsione, spacchi (quota V, lato).
    for i, spec in enumerate((
        (  2, ( 9, 0), 23, 45,  76,  87,  8, 8.6, "old",   -8,  23, ((.39, .49), (.73, -.19))),
        (184, (-9, 0), 20, 46,  83, 106,  6, 8.3, "old",   28,   7),
        ( 24, ( 6, 0), 17, 38,  99, 138,  4, 8.9, "green", 28, -29),
        (163, (-6, 0), 14, 33, 108, 151,  5, 9.2, "green", -8, -20),
        ( 64, ( 3, 0),  7, 13, 118, 170,  2, 8.1, "green", 16, -24),
        (203, (-3, 0),  8, 16, 104, 149,  3, 7.7, "young", -9,  35),

        (137, (-7, 6), 23, 43,  70,  94,  6, 7.9, "green",-17, -10),
        ( 47, ( 7, 6), 22, 43,  79, 110,  5, 9.0, "old",   18, -38, ((.56, -.41),)),
        (108, (-4, 6), 15, 29,  94, 137,  6, 8.3, "green", 19, -20),
        ( 79, ( 4, 6), 16, 31,  87, 124,  5, 8.6, "old",  -26,  10),
        (121, ( 0, 6), 11, 19, 110, 158,  3, 8.8, "green",-23,  35),

        (218, (-8,-6), 22, 44,  67,  77, 10, 8.2, "old",   13, -17, ((.48, -.51), (.59, -.21))),
        (324, ( 8,-6), 24, 46,  80, 108,  6, 9.0, "green",-28,  24),
        (244, (-2,-6), 15, 33,  83, 115,  7, 9.1, "green", 11,  23, ((.66, .32),)),
        (295, ( 4,-6), 16, 29,  99, 142,  3, 8.3, "old",   -9, -31),
    )):
        leaf(m, roots, uv_faces, flex, i, *spec)
    shoot(m, roots, uv_faces, flex)
    flower(m, roots, uv_faces, flex, (-5,-6), 211, 159, 134, 1, 1)
    flower(m, roots, uv_faces, flex, (11,-2), 349, 338, 136, .9, .34)
    if len(flex) != len(m.vertices) or len(roots) != 18:
        raise ValueError("Pesi incompleti sui 18 getti della strelitzia")
    pot_rings = pot(m, roots)
    regions = [slot for slot, _ in m.surface]
    m.surface = [(GREEN if slot == GREEN else IVORY, smooth) for slot, smooth in m.surface]

    factor = (170 - 36) / (max(v.z for v in m.vertices) - 36)
    for v in m.vertices:
        if v.z > 36:
            v.z = 36 + (v.z - 36)*factor
    obj = m.finish(name, 310000)
    data = obj.data
    data.materials[GREEN].name = "MI_Strelitzia"
    data.materials[IVORY].name = "MI_Gres"
    uv = data.uv_layers.active.data
    for face, coords in uv_faces.items():
        for i, point in zip(data.polygons[face].loop_indices, coords):
            uv[i].uv = point
    pot_uv(data, pot_rings, regions)
    flex_uv(data, flex)
    # Il fronte del bozzetto guarda verso -Y. La conversione FBX in UE
    # inverte Y. Rivolgere fiori e fregio verso la sala, conservando le
    # trasformazioni di tutti i piazzamenti e la collisione simmetrica.
    data.transform(Matrix.Diagonal((1, -1, 1, 1)))
    data.flip_normals()
    data.update()
    return obj


if __name__ == "__main__":
    export_model(__file__, build, with_textures=True)
