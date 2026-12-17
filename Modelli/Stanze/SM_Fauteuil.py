"""Poltrona di sala con guscio curvato, cassetta ventilata e imbottiture a due corpi."""

import sys
from math import cos, dist, exp, pi, sin, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mathutils import Vector
from comune import Model, export_static


nickel, wood, panel = "MI_Ottone", "MI_Noce", "MI_Legno"
black, rubber, fabric = "MI_Tela", "MI_Metallo", "MI_Parete"
velvet, piping, trim = "MI_Petrolio", "MI_Ocra", "MI_Alluminio"


def back(x, z):
    return 21+.173*(z-60)-.0068*x*x


def screw(m, center, axis, radius):
    # Rondella, testa arrotondata e bussola esagonale scura.
    p, w = Vector(center), Vector(axis).normalized()
    def point(h):
        return p+w*(radius*h)
    m.tube(rubber, [(*point(h), radius*r) for h, r in
                    [(-.32, 1.08), (.06, 1.08), (.16, .95)]], 14)
    m.tube(nickel, [(*point(h), radius*r) for h, r in
                    [(.1, .83), (.22, .83), (.33, .61)]], 14)
    m.rod(black, point(.31), point(.35), radius*.365, 6)


def outline(width, height, radius, center=70):
    # Sul piano XZ il giro orario guarda la fila posteriore (+Y).
    points = []
    a, b = width-radius, height-radius
    for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for j in range(10):
            t = (i+j/9)*pi/2
            points.append((sx*a+radius*cos(t), center+sz*b+radius*sin(t)))
        if i % 2:
            points.extend((sx*a+sx*radius, center+sz*b*(1-j/3)) for j in range(1, 6))
        else:
            points.extend((sx*a*(1-j/9), center+sz*height) for j in range(1, 18))
    return list(reversed(points))


def casing(m):
    # Telaio portante a U nella sezione, più largo all'altezza delle spalle.
    def wrap(x, h, depth):
        z = h+(1.5-.061*(h-32))*(x/28)**2
        x *= 1+.00112*(h-70)-.051*exp(-((h-61)/14)**2)
        return x, back(x, z)+depth, z

    def frame(d):
        return outline(28.1-d, 38.1-d, 11.6-d)

    def lip(d, off):
        return [wrap(x, z, off) for x, z in frame(d)]

    start = len(m.vertices)
    m.loft(wood, [lip(d, h) for d, h in
                  [(2.8, -4.5), (1.45, -4.17), (.42, -3.27), (0, -2.05),
                   (0, .9), (.22, 2.45), (.67, 3.65), (1.4, 4.55),
                   (2.43, 5.12), (3.53, 5.29), (4.38, 5.21), (5.06, 4.93),
                   (5.47, 4.44), (5.59, 3.66), (5.59, -3.4), (5.02, -4.35)]],
           closed=True)
    # Sviluppo del legno sul bordo ripiegato, con la vena continua tra piano e spalla.
    for d in (-8.38, -7, -5.7, -4.46, -1.72, -.27, 1, 2.13, 3.16, 4.1,
              4.85, 5.52, 6.1, 6.75, 8.44, 9.02):
        for x, z in frame(d):
            u, _, v = wrap(x, z, 0)
            m.custom_uv[start] = (u/100, v/100)
            start += 1
    # Battuta continua, in parte coperta dal labbro del telaio e dall'inserto.
    m.loft(rubber, [lip(d, h) for d, h in
                    [(5.44, 1), (5.47, 3.8), (5.72, 4.08), (6.11, 4.08),
                     (6.43, 3.82), (6.6, 3.32), (6.6, 1)]], closed=True)

    def aperture(d):
        return outline(16.1-d, 6-d, 2.35-d, 54)

    def port(d, off):
        return [wrap(x, z, off) for x, z in aperture(d)]

    def field(t, off):
        return [wrap(x+(u-x)*t, z+(v-z)*t, off)
                for (x, z), (u, v) in zip(frame(7.5), aperture(0))]

    # La luce dell'aerazione è un'apertura nella controforma, senza facce di riempimento.
    rings = [lip(6.32, -.74), lip(6.32, 2.88), lip(6.48, 3.22),
             lip(6.85, 3.42), lip(7.5, 3.49)]
    rings += [field(i/5, 3.49) for i in range(1, 6)]
    rings += [port(.26, 3.41), port(.51, 3.21), port(.59, 2.85),
              port(.59, -.74), port(0, -.74)]
    rings += [field(i/5, -.74) for i in range(4, -1, -1)]
    m.loft(panel, rings, closed=True)
    m.loft(black, [port(d, h) for d, h in
                   [(.51, -.7), (.51, 2.5), (.7, 2.8), (1.08, 2.73),
                    (1.24, 2.51), (1.24, -.7)]], closed=True)
    # Fondello e alette di legno curvate e inclinate verso il basso, ancorate ai due fianchi.
    def louver(slot, profile, width):
        m.loft(slot, [[wrap(i*width/9, z, d) for z, d in profile]
                      for i in range(-9, 10)])

    louver(black, [(48.7, -2.9), (48.7, -.57), (59.3, -.57), (59.3, -2.9)], 15.26)
    for i in range(-2, 3):
        h = 54+1.79*i
        # Impiallacciatura risvoltata sul labbro delle alette. La fibra segue
        # l'arco invece di saltare alla proiezione planare in corrispondenza del naso.
        start = len(m.faces)
        section = [(h+.29, -.62), (h-.46, 1.95), (h-.43, 2.21),
                   (h-.34, 2.39), (h-.15, 2.47), (h+.031, 2.39),
                   (h+.16, 2.25), (h+.94, -.62)]
        louver(wood, section, 15.26)
        edge = [0.]
        for a, b in zip(section, section[1:]+section[:1]):
            edge.append(edge[-1]+dist(a, b)/100)
        for k in range(18):
            for j in range(len(section)):
                for vertex, u, v in zip(m.faces[start], (k, k, k+1, k+1), (j, j+1, j+1, j)):
                    if v < len(section):
                        m.custom_uv[vertex] = (u*15.26/900, edge[v]+.116*i)
                start += 1
    for x in (-19.15, 19.15):
        for z in (47, 92):
            screw(m, (x, back(x, z)+3.46, z), (.0136*x, 1, -.173), .95)
    # Il filetto sottile segue la doppia curvatura del guscio nella battuta.
    m.loft(fabric, [lip(d, h) for d, h in
                    [(5.66, 3.92), (5.71, 4.12), (5.88, 4.21),
                     (6.14, 4.17), (6.27, 4.01), (6.27, 3.81)]], closed=True)
    # Profilo di arresto della griglia, tra la svasatura e il corpo delle alette.
    m.loft(trim, [port(d, h) for d, h in
                  [(.586, 2.64), (.64, 2.815), (.746, 2.926),
                   (.928, 2.893), (1.01, 2.782), (.99, 2.59)]], closed=True)
    number_plate(m)


def number_plate(m):
    # La sella del cartiglio appoggia sulla scocca concava. La faccia anteriore
    # rettifica la curvatura sotto al testo, mantenendo l'inclinazione di 10°.
    def ring(w, h, r, depth, bend=0):
        points = []
        for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for j in range(7):
                a = (i+j/6)*pi/2
                x = sx*(w*.5-r)+r*cos(a)
                z = sz*(h*.5-r)+r*sin(a)
                points.append((x, 26.74+depth+.17633*z-bend*.0068*x*x, 73+z))
            if i % 2 == 0:
                points.extend((x, 26.74+depth+.17633*sz*h*.5-bend*.0068*x*x, 73+sz*h*.5)
                              for x in (sx*(w*.5-r)*.5, 0, -sx*(w*.5-r)*.5))
        return points[::-1]

    def solid(slot, rings):
        m.loft(slot, rings)
        caps = m.faces[-2:]
        del m.faces[-2:], m.surface[-2:]
        for face, vertices in zip(caps, (rings[0], rings[-1])):
            center = len(m.vertices)
            # La controfaccia aderisce alla scocca, la piastrina resta piana.
            m.vertices.append(Vector((0, 26.47 if vertices is rings[0] and slot == rubber
                                      else sum(p[1] for p in vertices)/len(vertices), 73)))
            for j, v in enumerate(face):
                m.face((face[j-1], v, center), slot)

    solid(rubber, [ring(*p) for p in [
        (18.4, 9.84, 3.18, -.27, 1), (18.8, 10.12, 3.31, .12, 1),
        (18.69, 10.01, 3.24, .38, .9), (18.28, 9.82, 3.15, .55, .4),
        (17.94, 9.55, 3.03, .76)]])
    # Cornice metallica satinata con doppio smusso e gola interna.
    m.loft(trim, [ring(*p) for p in [
        (17.68, 9.37, 2.95, .63), (17.68, 9.37, 2.95, 1.04),
        (17.45, 9.14, 2.84, 1.37), (17.04, 8.73, 2.63, 1.59),
        (16.71, 8.4, 2.47, 1.7), (15.83, 7.52, 2.03, 1.7),
        (15.37, 7.06, 1.8, 1.55), (15.18, 6.87, 1.71, 1.26),
        (15.18, 6.87, 1.71, .63)]], closed=True)
    solid(black, [ring(*p) for p in [
        (15.49, 7.18, 1.85, .68), (15.49, 7.18, 1.85, 1.25),
        (14.86, 6.59, 1.61, 1.38)]])


def quilt(m, head):
    # La ripresa converge sulla fascia lombare e si riapre alla radice delle spalle.
    edge = .79 if head else .815
    half = [.10, .20, .30, .40, .455, .49, .53, .565, .593, .608, .62,
            .632, .648, .672, .701, .735, .765, edge]
    half += [edge+(1-edge)*sin(i*pi/16) for i in range(1, 9)]
    cuts = [-u for u in reversed(half)] + [0.] + half
    rings = []
    for u in cuts:
        f = sqrt(max(.0016, 1-(max(0., abs(u)-edge)/(1-edge))**2))
        if head:
            bottom = 85.13-2.51*u*u+1.6*(1-f)
            top = 111.54+.81*exp(-((abs(u)-.48)/.25)**2)-2.15*u*u-3.68*(1-f)
            width, mid, front = 28.83, -8.8, -18.25
        else:
            bottom = 35
            top = 87.07-2.08*u*u-2.1*(1-f)
            width, mid, front = 25.49, -7, -13.1
        delta = abs(u)-.62
        seam = exp(-(delta/.022)**2)
        wing = exp(-((abs(u)-.78)/.152)**2)

        def point(z, offset):
            if head:
                dart = .91-4.1*exp(-((z-88)/8.7)**2)
            else:
                dart = 1.65-6.2*exp(-((z-61)/13.6)**2)
            # Lo schienale si restringe fino a lasciare luce ai due appoggi a quota 65.
            taper = .029*(z-98) if head else .082*(z-70)
            x = u*(width+taper+dart*(1-u*u))
            return x, back(x, z)+mid+(offset-mid)*f, z

        def face(z):
            # Piccoli richiami di tensione che si esauriscono a pochi cm dal filo.
            strain = exp(-(delta/.092)**2)*(1-seam)
            folds = (96, 101.5, 105) if head else (53, 61.2, 73.3, 79)
            crease = 0.
            for j, anchor in enumerate(folds):
                s = (z-anchor-(13-6*j)*delta-.43*u)/(1.11 if head else 1.53)
                crease += .215*exp(-s*s)-.101*exp(-((s-1.29)/1.13)**2)
            if head:
                pad = 1.73*exp(-((z-97.6)/7.4)**2)
                bolster = wing*(3.25+1.52*exp(-((z-96)/5.5)**2))
            else:
                pad = 2.98*exp(-((z-58.3)/10.5)**2)-.43*exp(-((z-75)/9.3)**2)
                bolster = wing*(3.82+1.72*exp(-((z-68)/13)**2))
            return front-bolster-pad+.65*seam+strain*crease

        r = 5.72 if head else 4.45
        high, low = face(top-r), face(bottom+r)
        profile = [(bottom, mid-1.35), (bottom, mid+1.35),
                   (bottom+.32, -4.3), (bottom+1.47, -2.35), (bottom+3.1, -1.32),
                   (top-4, -1.32), (top-2.5, -1.72), (top-1.04, -2.88),
                   (top-.27, -4.85), (top, mid),
                   (top-.15, high+4.03), (top-.68, high+2.35),
                   (top-1.7, high+1.12), (top-.67*r, high+.31)]
        steps = 18 if head else 24
        profile += [(z, face(z)) for j in range(steps+1)
                    for z in [top-r-(top-bottom-2*r)*j/steps]]
        profile += [(bottom+.62*r, low+.38), (bottom+1.25, low+1.4),
                    (bottom+.34, low+3.07)]
        rings.append([point(z, d) for z, d in profile])

    start = len(m.vertices)
    first = len(m.faces)
    m.loft(velvet, rings)
    for i in range(len(rings)-1):
        for j in range(9):
            m.surface[first+i*len(rings[0])+j] = fabric, True

    # Media delle lunghezze lungo il drittofilo. Le UV sono continue sulle ali.
    n = len(rings[0])
    heights = [0.]
    for j in range(1, n):
        heights.append(heights[-1]+sum(dist(row[j-1], row[j]) for row in rings)/len(rings))
    along = 0.
    for i, row in enumerate(rings):
        if i:
            along += sum(dist(rings[i-1][j], row[j]) for j in range(14, n-3))/(n-17)
        for j, v in enumerate(heights):
            m.custom_uv[start+i*n+j] = (along/24, v/24)

    # Guardolo continuo sui risvolti, più piccolo nella gola delle riprese.
    def side_edge(section):
        return [(x, back(x, z)+mid, z) for x, y, z in reversed(section[12:-2])]
    border = side_edge(rings[0])+[row[9] for row in rings]+side_edge(rings[-1])[::-1]
    if head:
        border += [row[0] for row in reversed(rings)]+border[:1]
    m.tube(piping, [(*p, .165) for p in border], 6)
    for side in (-1, 1):
        m.tube(piping, [(*p, .104) for p in rings[cuts.index(side*.62)][9:]], 6)
        line = rings[cuts.index(side*.593)][11:-1]
        for a, b in zip(line, line[1:]):
            count = max(1, round(dist(a, b)/1.11))
            for j in range(count):
                def stitch(t):
                    return tuple(p+(q-p)*(j+t)/count for p, q in zip(a, b))
                m.rod(piping, stitch(.16), stitch(.78), .071, 4)


def cushion(m):
    # Il piano portante del secchiello resta a 49,68 cm sull'asse con pendenza di 0,062.
    # Campionare anche i tratti rettilinei preserva forma, normali e trama sui raccordi.
    path = []
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for j in range(9):
            a = (i+j/8)*pi/2
            path.append((sx*15.25, sy*13.6, cos(a), sin(a)))
        for j in range(1, 8):
            t = 1-j/4
            if i % 2:
                path.append((sx*15.25, sy*13.6*t, sx, 0))
            else:
                path.append((sx*15.25*t, sy*13.6, 0, sy))

    def perimeter(inset, height):
        row = []
        for u, v, nx, ny in path:
            x = u+(11-inset)*nx
            y = v+(11-inset)*ny-3.3
            # Due fianchi rialzati e una lieve concavità fra le ginocchia.
            y += .69*exp(-(x/6.1)**2)*max(0., -ny)
            wing = exp(-((abs(x)-21)/4.3)**2-(y/21)**2)
            lift = (1-inset/10)*(.00157*x*x+2.25*wing*exp(-((height-48.4)/4.3)**2))
            row.append((x, y-8, height-.062*y+lift))
        return row

    profile = [(5, 35), (2.65, 35.4), (1.3, 36.3), (.45, 37.6), (.1, 39),
               (0, 41.64), (.056, 42.37), (.185, 42.95), (.076, 43.52), (.28, 44.68),
               (.78, 46.14), (1.68, 47.36), (2.93, 48.32), (4.39, 49.02),
               (6, 49.39), (8, 49.61), (10, 49.68)]
    sections = [perimeter(d, z) for d, z in profile]
    start = len(m.vertices)
    m.loft(velvet, sections)
    # Sviluppare ogni meridiano lungo il suo arco invece di proiettare il fianco sul piano.
    for j, (_, _, nx, ny) in enumerate(path):
        x, y, _ = sections[-1][j]
        length = 0.
        for i in reversed(range(len(sections))):
            if i < len(sections)-1:
                length += dist(sections[i][j], sections[i+1][j])
            m.custom_uv[start+i*len(path)+j] = ((x+nx*length)/24, (y+ny*length)/24)
    caps = m.faces[-2:]
    del m.faces[-2:], m.surface[-2:]
    for z, rim in zip((35, 49.68), caps):
        center = len(m.vertices)
        m.vertices.append(Vector((0, -8, z)))
        m.custom_uv[center] = (0, -8/24)
        for i, v in enumerate(rim):
            m.face((rim[i-1], v, center), velvet, True)

    # Guardolo a sezione chiusa nella gola e impuntura sul risvolto inferiore.
    m.loft(piping, [perimeter(.063-.175*cos(i*pi/3), 42.95+.175*sin(i*pi/3))
                    for i in range(6)], closed=True)
    # Doppia ribattitura da sella sui due lembi, senza proiettare il filo sulle curve.
    for row in (sections[6], sections[8]):
        for a, b in zip(row, row[1:]+row[:1]):
            if min(a[1], b[1]) > -13:
                continue
            count = max(1, round(dist(a, b)/1.07))
            for j in range(count):
                def stitch(t):
                    return tuple(p+(q-p)*(j+t)/count for p, q in zip(a, b))
                m.rod(piping, stitch(.18), stitch(.78), .074, 4)


def armrest(m, side):
    x = 30.9*side
    # Un fianco scanalato con due piani di impiallacciatura, raccordato alla traversa.
    profile = [(-6, 14), (11, 14), (14, 14.5), (15.8, 16), (17, 18.5), (19.8, 30),
               (21.5, 41), (23.17, 49), (24.32, 54), (24.25, 55.5), (23.6, 56.4),
               (22, 56.9), (-20, 56.9), (-21.3, 56.46), (-21.68, 55.46),
               (-21.23, 54.41), (-17.09, 48.21), (-14.4, 43), (-12.3, 37),
               (-11.2, 31.7), (-10.75, 26), (-10.78, 20.25), (-10.55, 17.56),
               (-9.8, 15.92), (-8.31, 14.5)]
    def plate(offset, scale):
        return [(x+offset, (y-2)*scale+2, (z-35)*scale+35) for y, z in profile]

    m.loft(wood, [plate(d, r) for d, r in
                  [(-4.14, .94), (-3.81, .983), (-3.02, 1),
                   (3.02, 1), (3.81, .983), (4.14, .94)]])
    m.loft(panel, [plate(side*d, r) for d, r in
                   ([(4.05, .86), (4.28, .851), (4.37, .82)] if side > 0 else
                    [(4.37, .82), (4.28, .851), (4.05, .86)])])
    # Perni coassiali con anello di ritegno e coprimozzo avvitato.
    m.tube(rubber, [(side*d, 3, 38, r) for d, r in
                    [(23, 8.29), (35.2, 8.29), (35.62, 8.1), (35.91, 7.72)]], 24)
    # Ghiera tornita con invito attorno al coperchio della cerniera.
    m.loft(nickel, [[(side*d, 3+r*cos(a), 38+side*r*sin(a))
                     for a in (j*pi/16 for j in range(32))]
                    for d, r in [(35.79, 7.41), (35.97, 7.41), (36.14, 7.29),
                                 (36.2, 7.12), (36.2, 6.87), (36.11, 6.62),
                                 (35.94, 6.53), (35.79, 6.53)]], closed=True)
    m.rod(black, (side*35.72, 3, 38), (side*36, 3, 38), 6.47, 24)
    screw(m, (side*36, 3, 38), (side, 0, 0), 1.52)
    for dy in (-4.65, 4.65):
        screw(m, (side*36, 3+dy, 38), (side, 0, 0), .76)
    # Un unico guscio dal perno al poggiagomito. La testata si raccorda
    # alla parete interna del pozzetto, senza un cilindro aggiunto davanti.
    center = -21.90
    n = 44

    def sole(r, h, start, end):
        nose = [(x+r*cos(a), start+r*sin(a), h) for a in ((i-22)*pi/22 for i in range(23))]
        rear = [(x+r*cos(a), end+r*sin(a), h) for a in (i*pi/20 for i in range(21))]
        return nose+rear

    def circle(r, h):
        return [(x+r*cos(a), center+r*sin(a), h) for a in ((i-22)*pi/22 for i in range(n))]

    sections = [sole(r, h, a, b) for r, h, a, b in [
        (3.17, 54.83, -18.2, 20.25), (4.11, 55.09, -19.32, 20.58),
        (4.65, 55.65, -20.57, 20.77), (5.18, 56.74, -21.42, 20.89),
        (5.41, 58., center, 20.94), (5.43, 58.55, center, 20.94),
        (5.37, 58.73, center, 20.94), (5.29, 58.85, center, 20.94),
        (5.29, 59.08, center, 20.94), (5.42, 59.24, center, 20.94),
        (5.47, 59.55, center, 20.94), (5.47, 61.68, center, 20.94),
        (5.39, 62.15, center, 20.94), (5.2, 62.47, center, 20.94),
        (4.92, 62.66, center, 20.94), (4.69, 62.7, center, 20.94)]]
    sections += [circle(r, h) for r, h in [
        (4.35, 62.7), (4.12, 62.6), (4.01, 62.37), (3.97, 61.74),
        (3.84, 58.42), (3.74, 58), (3.48, 57.76), (3.11, 57.68)]]
    first = len(m.faces)
    m.loft(wood, sections)
    # Sul piano del guscio la normale resta verticale sino all'imbocco.
    for i, mat in enumerate([wood]*6+[rubber]*3+[fabric]*4+[wood]*3+[rubber]*7):
        for j in range(n):
            m.surface[first+i*n+j] = mat, i != 15
    m.surface[-1] = black, False

    # Il nastro che gira intorno al poggiagomito mantiene un'unica direzione
    # della trama anche dove la normale del guscio cambia asse dominante.
    lengths = [0.]
    row = sections[11]
    for a, b in zip(row, row[1:]+row[:1]):
        lengths.append(lengths[-1]+dist(a, b)/24)
    seam = 0.
    for i in range(9, 13):
        next_seam = seam+dist(sections[i][0], sections[i+1][0])/24
        for j in range(n):
            u, v = lengths[j:j+2]
            m.wrap_uv[first+i*n+j] = ((u, seam), (v, seam), (v, next_seam), (u, next_seam))
        seam = next_seam

    # Labbro satinato largo 4 mm che sporge meno di due millimetri dal piano.
    m.loft(nickel, [circle(r, h) for r, h in [
        (4.46, 62.52), (4.46, 62.75), (4.39, 62.84), (4.28, 62.87),
        (4.13, 62.84), (4.04, 62.76), (4.01, 62.58), (4.06, 62.37)]], closed=True)
    m.rod(fabric, (x, center, 57.64), (x, center, 57.82), 3.32, 24)
    m.collar(rubber, (x, center, 57.84), (0, 0, 1), 2.67, 2.43, .14, 24)
    # Tre linguette elastiche arcuate, ancorate su entrambe le estremità.
    for j in range(3):
        a = 2*pi*j/3
        m.loft(rubber, [[(x+(r+d)*cos(a+w*t), center+(r+d)*sin(a+w*t), z)
                         for d, t in [(-.08, -1), (.12, -1), (.19, -.79), (.19, .79),
                                      (.12, 1), (-.08, 1), (-.21, .86), (-.26, .48),
                                      (-.27, 0), (-.26, -.48), (-.21, -.86)]]
                        for r, z, w in [(4.07, 58.69, .129), (3.88, 59.09, .168),
                                        (3.64, 59.7, .191), (3.56, 60.25, .199),
                                        (3.65, 60.84, .191), (3.92, 61.63, .168),
                                        (4.14, 61.94, .129)]])
    # Costole radiali della guarnizione di fondo, visibili anche a bicchiere assente.
    for j in range(12):
        a = j*pi/6
        m.rod(rubber, (x+.86*cos(a), center+.86*sin(a), 57.816),
              (x+2.35*cos(a), center+2.35*sin(a), 57.816), .085, 5)

    # Campionare separatamente i due archi e le generatrici fra loro.
    # la zona centrale cede sotto il gomito, l'orlo rimane aderente al guscio.
    arc, run = 18, 5
    half = arc+run
    count = 2*half

    def pad(r, h):
        row = []
        def point(u, v):
            t = (v+11.55)/32.3
            hollow = sin(pi*min(1., max(0., t)))**2
            lift = max(h-62.7, 0)
            z = h+lift*(.051*t-.086*hollow)
            return x+u*(1-.028*hollow), v, z

        for y, start, sign in ((20.75, 0, -1), (-11.55, pi, 1)):
            for i in range(arc+1):
                a = start+i*pi/arc
                v = r*sin(a)*(1+.27*cos(a)**2 if start else 1)
                row.append(point(r*cos(a), y+v))
            for i in range(1, run):
                row.append(point(sign*r, y+sign*32.3*i/run))
        return row

    rows = [pad(r, h) for r, h in [
        (3.7, 62.51), (4.55, 62.64), (5.04, 62.97), (5.29, 63.53),
        (5.38, 64.15), (5.35, 64.61), (5.19, 65.39), (4.91, 65.95),
        (4.4, 66.45), (3.75, 66.79), (2.89, 67.03), (1.63, 67.21)]]
    index = len(m.vertices)
    m.loft(velvet, rows)
    # Il dorso è concavo. Chiudere con strisce trasversali e due ventagli
    # assicura le stesse diagonali in Blender e nel modello importato.
    del m.faces[-2:], m.surface[-2:]
    for i in (0, len(rows)-1):
        def cap(indices):
            m.face(indices if i else reversed(indices), velvet, bool(i))
        base = index+i*count
        for end in (0, half):
            a, b = rows[i][end], rows[i][end+arc]
            center = len(m.vertices)
            p = (Vector(a)+Vector(b))*.5
            m.vertices.append(p)
            m.custom_uv[center] = (p.x/24, p.y/24)
            for k in range(arc):
                cap([center, base+end+k, base+end+k+1])
        for k in range(run):
            left = base+arc+k
            right = base+(count-k)%count
            strip = [left, left+1, base+count-k-1, right]
            if k == 0:
                strip.append(len(m.vertices)-2)
            elif k == run-1:
                strip.insert(2, len(m.vertices)-1)
            # Impedisce una triangolazione con punti collineari sul diametro.
            if k == 0:
                cap([strip[4], strip[0], strip[1]])
                cap([strip[4], strip[1], strip[2]])
                cap([strip[4], strip[2], strip[3]])
            elif k == run-1:
                cap([strip[2], strip[3], strip[4]])
                cap([strip[2], strip[4], strip[0]])
                cap([strip[2], strip[0], strip[1]])
            else:
                cap(strip)

    # La trama continua dalla cresta fino al bordo inferiore del cuscinetto.
    distance = 0.
    for i in reversed(range(len(rows))):
        if i+1 < len(rows):
            distance += dist(rows[i][0], rows[i+1][0])
        for j, (u, v, _) in enumerate(rows[i]):
            a = min(arc, j%half)*pi/arc+(pi if j >= half else 0)
            extra = 1.63+distance-abs(rows[i][0][0]-x)
            m.custom_uv[index+i*count+j] = ((u+extra*cos(a))/24, (v+extra*sin(a))/24)

    m.loft(piping, [pad(5.36+.127*cos(j*pi/3), 64.41+.127*sin(j*pi/3))
                    for j in range(6)], closed=True)
    for k in range(count):
        a, b = rows[6][k], rows[6][(k+1)%count]
        stitches = max(1, round(dist(a, b)/1.69))
        for j in range(stitches):
            def stitch(t):
                return tuple(p+(q-p)*(j+t)/stitches for p, q in zip(a, b))
            m.rod(piping, stitch(.18), stitch(.74), .058, 5)
    m.collision((x, 0, 54), (10, 54, 22))


def build(name):
    m = Model()
    m.custom_uv, m.wrap_uv = {}, {}
    m.box(rubber, (0, 3, .61), (52, 48, 1.22), 6, .48, 3)
    m.box(black, (0, 3, 2.26), (51.8, 47.8, 2.88), 6, 1.18, 4)
    # Traversa di rinforzo e piedi svasati, con fissaggi incassati nella piastra.
    m.box(rubber, (0, 5, 22.8), (57.4, 12, 8.4), 3.5, 2.35, 3)
    for side in (-1, 1):
        x = side*17.24
        m.loft(black, [[(x+r*cos(j*pi/9), y+r*sin(j*pi/9), z)
                        for j in range(18)] for r, y, z in
                       [(8.24, 6, 3.54), (8.18, 6, 4.34), (7.72, 6, 5.16),
                        (6.42, 6.24, 6.72), (5.2, 7, 10.8), (5.05, 7, 15),
                        (5.65, 6, 24), (7.06, 3.5, 29), (8.59, 2.7, 32.8)]])
        m.collar(nickel, (x, 6, 4.75), (0, 0, 1), 8.12, 7.1, .53, 18)
        for y in (-14, 20):
            screw(m, (x, y, 3.65), (0, 0, 1), 1.21)
    m.box(wood, (0, -9.9, 34), (51, 46.2, 7), 8, 3, 3)
    cushion(m)
    casing(m)
    quilt(m, False)
    quilt(m, True)
    for side in (-1, 1):
        armrest(m, side)
    m.collision((0, -6, 24), (69, 59, 48))
    m.collision((0, 20, 78), (55, 25, 61))
    obj = m.finish(name, 54200)
    if obj:
        uv = obj.data.uv_layers.active.data
        for face in obj.data.polygons:
            if face.use_smooth:
                for i in face.loop_indices:
                    index = obj.data.loops[i].vertex_index
                    if index in m.custom_uv:
                        uv[i].uv = m.custom_uv[index]
        for index, coords in m.wrap_uv.items():
            for i, point in zip(obj.data.polygons[index].loop_indices, coords):
                uv[i].uv = point
    return obj


if __name__ == "__main__":
    export_static(__file__, build)
