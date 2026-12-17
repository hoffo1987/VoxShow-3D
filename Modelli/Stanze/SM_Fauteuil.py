"""Poltrona di sala con guscio curvato, cassetta ventilata e imbottiture a due corpi."""

import sys
from math import cos, dist, exp, pi, sin, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mathutils import Vector
from comune import Model, export_static


nickel, wood, panel = "MI_Ottone", "MI_Noce", "MI_Legno"
black, rubber, fabric = "MI_Tela", "MI_Metallo", "MI_Parete"
velvet, piping = "MI_Petrolio", "MI_Ocra"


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
        x *= 1+.00088*(h-70)-.024*exp(-((h-61)/14)**2)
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
        louver(wood, [(h+.29, -.62), (h-.48, 1.95), (h-.42, 2.33),
                      (h-.18, 2.47), (h+.07, 2.34), (h+.94, -.62)], 15.26)
    for x in (-19.15, 19.15):
        for z in (47, 92):
            screw(m, (x, back(x, z)+3.46, z), (.0136*x, 1, -.173), .95)
    # La sede resta centrata sul cartiglio numerato da Unreal.
    m.box(rubber, (0, 26.84, 73), (16.88, 9.38, 1.43), 2.04, .52, 5, (80, 0, 0))
    m.box(nickel, (0, 27.1, 73), (16, 8.5, 1.8), 1.8, .55, 5, (80, 0, 0))
    m.box(black, (0, 28.1, 73), (14.5, 7.1, .6), 1.3, .22, 5, (80, 0, 0))


def quilt(m, head):
    # Le fodere sono due pezzi indipendenti, con una piega morbida all'appoggio della nuca.
    edge = .8 if head else .825
    half = [.10, .20, .30, .40, .49, .54, .58, .60, .62, .64, .67, .71, .76, edge]
    half += [edge+(1-edge)*sin(i*pi/16) for i in range(1, 9)]
    cuts = [-u for u in reversed(half)] + [0.] + half
    rings = []
    for u in cuts:
        f = sqrt(max(.0016, 1-(max(0., abs(u)-edge)/(1-edge))**2))
        if head:
            bottom = 84.4-1.6*u*u+1.6*(1-f)
            top = 112.3-3.1*u*u-3.1*(1-f)
            width, mid, front = 28.83, -8.8, -18.4
        else:
            bottom = 35
            top = 87.6-1.9*u*u-2.1*(1-f)
            width, mid, front = 27.41, -7, -13.1
        seam = exp(-((abs(u)-.62)/.032)**2)
        wing = exp(-((abs(u)-.8)/.16)**2)

        def point(z, offset):
            x = u*(width+.029*(z-(98 if head else 70)))
            return x, back(x, z)+mid+(offset-mid)*f, z

        def face(z):
            if head:
                return front-2.2*wing-1.75*exp(-((z-98)/7.8)**2)+.55*seam
            return front-4.32*wing-3*exp(-((z-60)/10.5)**2)+.67*seam

        # Regioni dorsale e lombare senza spigoli al passaggio fra dorso, ala e bordino.
        r = 5.2 if head else 4.3
        high = face(top-r)
        low = face(bottom+r)
        profile = [(bottom, mid-1.35), (bottom, mid+1.35),
                   (bottom+.32, -4.3), (bottom+1.47, -2.35), (bottom+3.1, -1.32),
                   (top-4, -1.32), (top-2.5, -1.72), (top-1.04, -2.88),
                   (top-.27, -4.85), (top, mid),
                   (top-.15, high+4.03), (top-.68, high+2.35),
                   (top-1.7, high+1.12), (top-.67*r, high+.31)]
        profile += [(z, face(z)) for j in range(13)
                    for z in [top-r-(top-bottom-2*r)*j/12]]
        profile += [(bottom+.62*r, low+.38), (bottom+1.25, low+1.4),
                    (bottom+.34, low+3.07)]
        rings.append([point(z, d) for z, d in profile])

    # Stendere in base alla lunghezza della stoffa per evitare salti di proiezione sui fianchi.
    start = len(m.vertices)
    first = len(m.faces)
    m.loft(velvet, rings)
    # La fodera tecnica sul rovescio arriva alla cucitura, dove inizia la faccia in velluto.
    for i in range(len(rings)-1):
        for j in range(9):
            m.surface[first+i*len(rings[0])+j] = fabric, True
    heights = [0.]
    for j in range(1, len(rings[0])):
        heights.append(heights[-1]+dist(rings[len(rings)//2][j-1], rings[len(rings)//2][j]))
    along = 0.
    for i, section in enumerate(rings):
        if i:
            along += dist(rings[i-1][20], section[20])
        for j, v in enumerate(heights):
            m.custom_uv[start+i*len(heights)+j] = (along/24, v/24)

    # Guardolo perimetrale continuo, inclusi i risvolti alle due estremità.
    def side_edge(section):
        return [(x, back(x, z)+mid, z) for x, y, z in reversed(section[14:27])]
    border = side_edge(rings[0])+[r[9] for r in rings]+side_edge(rings[-1])[::-1]
    if head:
        border += [r[0] for r in reversed(rings)]+border[:1]
    m.tube(piping, [(*p, .172) for p in border], 7)
    for side in (-1, 1):
        m.tube(piping, [(*p, .117) for p in rings[cuts.index(side*.62)][9:30]], 6)
        line = rings[cuts.index(side*.60)][11:29]
        for a, b in zip(line, line[1:]):
            n = max(1, round(dist(a, b)/1.22))
            for j in range(n):
                def stitch(t):
                    return tuple(p+(q-p)*(j+t)/n for p, q in zip(a, b))
                m.rod(piping, stitch(.17), stitch(.78), .079, 5)


def cushion(m):
    # Il piano portante del secchiello resta a 49,68 cm sull'asse, in pendenza verso lo schienale.
    def perimeter(inset, height):
        path = []
        for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for j in range(7):
                a = (i+j/6)*pi/2
                path.append((sx*17 + (9.5-inset)*cos(a), sy*18.5 + (9.5-inset)*sin(a)))
            path.append((0, sy*(28-inset)) if i % 2 == 0 else (sx*(26.5-inset), 0))
        # Solo il bordo posteriore rientra sotto lo schienale, compreso il suo cordoncino.
        return [(x, y-8, height-.062*y+.0021*x*x*(1-inset/8))
                for x, v in path for y in [v-6.6 if v > 0 else v]]

    sections = [perimeter(d, z) for d, z in
                [(5, 35), (2.6, 35.4), (1.3, 36.3), (.45, 37.6), (.1, 39), (0, 42),
                     (.073, 43), (.45, 45), (1.06, 46.5), (2, 47.5), (3.3, 48.51),
                     (5, 49.1), (6.5, 49.52), (8, 49.68)]]
    start = len(m.vertices)
    m.loft(velvet, sections)
    # Il tessuto del piano prosegue sulla bombatura senza cambiare asse di proiezione.
    for i, row in enumerate(sections):
        extra = (13.7, 11.6, 9.7, 7.9, 6.3, 4.7, 3.7, 2.5, 1.53, .88, .43, .14, .04, 0)[i]
        for j, (x, y, z) in enumerate(row):
            a, b = row[j-1], row[(j+1) % len(row)]
            dx, dy = b[0]-a[0], b[1]-a[1]
            scale = extra/sqrt(dx*dx+dy*dy)
            m.custom_uv[start] = ((x+dy*scale)/24, (y-dx*scale)/24)
            start += 1
    # Triangolazione radiale dei due piani per non creare triangoli piatti sui lati rettilinei.
    caps = m.faces[-2:]
    del m.faces[-2:], m.surface[-2:]
    for z, rim in zip((35, 49.68), caps):
        center = len(m.vertices)
        m.vertices.append(Vector((0, -8, z)))
        for i, v in enumerate(rim):
            m.face((rim[i-1], v, center), velvet, True)
    edge = perimeter(.073, 43)
    m.tube(piping, [(*p, .225) for p in edge + edge[:1]], 6)
    # Punti di selliere sotto al bordino.
    for i in range(-10, 11):
        x = i*1.6
        m.rod(piping, (x-.45, -36, 43.5+.0021*(x-.45)**2),
              (x+.45, -36, 43.5+.0021*(x+.45)**2), .085, 4)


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
    m.collar(nickel, (side*35.89, 3, 38), (1, 0, 0), 7.33, 6.72, .29, 24)
    m.rod(black, (side*35.72, 3, 38), (side*36, 3, 38), 6.47, 24)
    screw(m, (side*36, 3, 38), (side, 0, 0), 1.52)
    for dy in (-4.65, 4.65):
        screw(m, (side*36, 3+dy, 38), (side, 0, 0), .76)
    # La suola continua sotto il pozzetto, senza spigoli di legno dentro il bicchiere.
    m.box(rubber, (x, -.76, 57.1), (10.65, 53.84, 2.92), 5.29, 1.35, 4)
    m.box(black, (x, 4.5, 60), (10.4, 44.6, 5.2), 4.7, 1.6, 3)
    m.box(nickel, (x, 4.4, 62.3), (10.6, 44.6, 1), 4.7, .4, 4)
    # Il cuscinetto è convesso anche sopra. Il cordoncino segue tutto il risvolto.
    def pad(radius, height):
        return [(x+radius*cos(a), y+radius*sin(a), 65+height)
                for y, start in ((20.05, 0), (-10.05, pi))
                for a in (start+j*pi/10 for j in range(11))]

    m.loft(velvet, [pad(r, h) for r, h in
                    [(2.9, -2.9), (4.5, -2.43), (5.15, -1.7), (5.45, 0),
                     (5.22, 1.35), (4.56, 2.18), (3.25, 2.67), (1.6, 2.9)]])
    m.loft(piping, [pad(5.43+.16*cos(j*pi/3), .16*sin(j*pi/3))
                    for j in range(6)], closed=True)
    # Una parete tornita senza fondo intersecante. Tre linguette comprimibili trattengono la tazza.
    def cup(r, z):
        return [(x+r*cos(j*pi/14), -22.3+r*sin(j*pi/14), z) for j in range(28)]

    m.loft(rubber, [cup(r, z) for r, z in
                    [(4.9, 57.39), (5.36, 57.93), (5.39, 62.47), (5.27, 62.87),
                     (4, 62.87), (3.95, 59.24), (3.7, 58.85), (3.22, 58.55)]])
    m.loft(nickel, [cup(r, z) for r, z in
                    [(5.28, 62.68), (5.42, 62.84), (5.42, 63.74),
                     (5.31, 64.01), (5.06, 64.12), (4.39, 64.12),
                     (4.17, 64.03), (4.06, 63.78), (4.06, 62.68)]], closed=True)
    m.rod(black, (x, -22.3, 58.54), (x, -22.3, 58.7), 3.28, 24)
    m.collar(rubber, (x, -22.3, 58.74), (0, 0, 1), 2.78, 2.5, .15, 20)
    for j in range(3):
        a = 2*pi*j/3
        m.tube(black, [(x+r*cos(a), -22.3+r*sin(a), z, w) for r, z, w in
                       [(4.08, 59, .19), (3.94, 60, .46),
                        (3.89, 61.53, .53), (4.06, 62.58, .26)]], 8)
    m.collision((x, 0, 54), (10, 54, 22))


def build(name):
    m = Model()
    m.custom_uv = {}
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
    obj = m.finish(name, 35000)
    if obj:
        uv = obj.data.uv_layers.active.data
        for face in obj.data.polygons:
            if face.use_smooth:
                for i in face.loop_indices:
                    index = obj.data.loops[i].vertex_index
                    if index in m.custom_uv:
                        uv[i].uv = m.custom_uv[index]
    return obj


if __name__ == "__main__":
    export_static(__file__, build)
