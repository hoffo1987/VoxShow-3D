"""Plaid di lana ripiegato sul bracciolo destro. Misure in cm."""

from math import cos, exp, sin, tau

from mathutils import Vector


WOOL = "MI_Avorio"
TEAL = "MI_Petrolio"
RUST = "MI_Ocra"
WIDTH = 48
HALF = .205


def _profile():
    """Una linea d'appoggio dalla seduta al lembo esterno, con sviluppo della stoffa."""
    # X, Z, frazione della salita del bracciolo, frazione della caduta libera.
    path = [(66.93, 43.94, 0, 0), (68, 43.82, .012, 0), (69, 43.94, .049, 0),
            (69.91, 44.37, .127, 0), (70.72, 45.18, .25, 0), (71.23, 46.42, .41, 0),
            (71.52, 47.85, .63, 0), (71.74, 49.44, .824, 0)]
    for j in range(25):
        a = j*tau/48
        path.append((83-11.19*cos(a), 51+11.19*sin(a), 1, 0))
    for j in range(1, 21):
        t = j/20
        path.append((94.19+.66*t+.36*sin(t*3), 51-30.5*t, 1-.86*t*t, t))

    # L'ordito si misura lungo l'arco, anche dove cambia il passo fra le sezioni.
    distances = [.47]
    for (x,z,_,_), (a,b,_,_) in zip(path, path[1:]):
        distances.append(distances[-1]+((x-a)**2+(z-b)**2)**.5)
    guide = []
    for i, (x,z,rise,drop) in enumerate(path):
        a, b = path[max(0, i-1)], path[min(len(path)-1, i+1)]
        normal = Vector((a[1]-b[1], 0, b[0]-a[0])).normalized()
        guide.append((x, z, rise, drop, distances[i]/distances[-1], normal))
    return guide


def _folds(u, v, drop):
    """Le coste si allargano e si inclinano dopo il punto d'appoggio."""
    def ridge(center, spread):
        return exp(-((u-center)/spread)**2)

    a = ridge(.225+.061*sin(6.7*v)+.083*drop, .063+.044*drop)
    b = ridge(.649+.083*cos(4.5*v)-.062*drop, .092+.024*drop)
    c = ridge(.875-.044*sin(7*v)-.031*drop, .056)
    slack = .5+.5*cos(31*u+4*v+sin(7*u-2.7*v))
    return ((.21+.52*sin(v*4.86+.44)**2+1.83*drop)*a
            + (.62+.42*cos(6*v)+1.55*drop)*b
            + (.34+.73*drop)*c + (.078+.16*drop)*slack**2)


def _strip(guide, u, upper):
    """Il secondo strato scopre una cimosa davanti e termina un poco più in alto."""
    strip = []
    for x, z, rise, drop, v, n in guide:
        s = u if upper else u+v*(.061*u-.043)
        y = -32.86+35.02*s + 1.17*sin(5.1*v+.82*s)+.47*sin(8*s-3*v)
        y += drop*(1.55*s-1.11+.35*sin(11*s))
        z += 14*((y+44.5)/86)**2*rise
        z += drop**1.8*(3.74*s-2.09+.79*cos(8*s+.38)+2.82*upper)
        lift = .60*upper+_folds(s,v,drop)*min(1,v*6)
        strip.append((Vector((x,y,z))+lift*n, n, v))
    return strip


def _turn(guide, u):
    """Raccordo a U. Il telo torna sulla seduta senza due bordi tagliati."""
    lower = _strip(guide, u, False)
    upper = _strip(guide, u, True)
    p, normal, v = lower[0]
    middle = p+.30*normal
    along = Vector((normal.z,0,-normal.x))
    arc = []
    for j in range(1,6):
        a = j*tau/12
        n = -normal*cos(a)-along*sin(a)
        arc.append((middle+.30*n, n, abs(j-3)*v/3))
    return [(pt,-n,t) for pt,n,t in reversed(lower)] + arc + upper


def _fabric(m, strips):
    # Le due facce usano gli stessi fili. Sul risvolto si inverte il verso di V.
    count = len(strips[0])
    base = len(m.vertices)
    for strip in strips:
        for p, n, _ in strip:
            m.vertices.extend((p+HALF*n, p-HALF*n))

    def index(i, j):
        return base+2*(i*count+j)

    for i in range(WIDTH):
        for j in range(count-1):
            a, b = index(i,j), index(i+1,j)
            u, w = i/WIDTH, (i+1)/WIDTH
            v, t = strips[i][j][2], strips[i][j+1][2]
            coords = [(u,v), (u,t), (w,t), (w,v)]
            m.uv[len(m.faces)] = coords
            m.face((a,a+2,b+2,b), WOOL, True)
            m.uv[len(m.faces)] = coords[::-1]
            m.face((b+1,b+3,a+3,a+1), WOOL, True)
        a, b = index(i,0), index(i+1,0)
        m.face((a,b,b+1,a+1), WOOL)
        a, b = index(i,count-1), index(i+1,count-1)
        m.face((b,a,a+1,b+1), WOOL)
    for i, sign in ((0,-1), (WIDTH,1)):
        for j in range(count-1):
            a = index(i,j)
            face = (a+2,a,a+1,a+3)
            m.face(face if sign < 0 else face[::-1], WOOL)
        edge = Vector((0,sign,0))
        m.tube(WOOL, [(*(p+.026*edge), .218) for p,_,_ in strips[i]], 8)
        # Brevi punti a cavallo della cimosa riprendono il colore del filato.
        for j in range(1, count-1):
            if abs(j-count//2) <= 3:
                continue
            p, n, _ = strips[i][j]
            skew = (strips[i][j+1][0]-strips[i][j-1][0]).normalized()
            m.tube(RUST if j%9 == 0 else WOOL, [
                (*(p+h*n+d*edge+k*skew), .052) for h,d,k in (
                    (-.11,-.16,-.14), (-.238,.075,-.09), (0,.27,0),
                    (.238,.075,.09), (.11,-.16,.14))], 4)
    for j in (0,-1):
        m.tube(WOOL, [(*strip[j][0],.227) for strip in strips], 8)


def _fringe(m, strips, upper):
    """Ogni mazzetto nasce nel bordo, si avvolge a due capi e si apre dopo il nodo."""
    row = -1 if upper else 0
    for i in range(1,WIDTH,2):
        p = strips[i][row][0]
        phase = i*1.831+upper*1.34
        color = TEAL if i in (3,7,39,41,45) else RUST if i in (5,13,35,43) else WOOL
        length = 6.62+.51*sin(phase)+.29*cos(2.42*phase)
        lean = .43*sin(phase*.41)+.21*cos(phase)
        for side in (-1,1):
            yarn = []
            for j in range(17):
                t = j/16
                a = phase+2.25*t*tau
                r = .127 + .025*cos(t*5+phase)
                x = .12*t+.22*t*t + side*r*cos(a)
                y = lean*t + side*(r*sin(a)+.21*exp(-(t*8)**2))
                yarn.append((p.x+x,p.y+y,p.z+.078-length*t,.145+.014*sin(a+.42)))
            m.tube(color if side > 0 else WOOL, yarn, 5)
        end = p+Vector((.34,lean,.078-length))
        m.tube(color, [(*(end+Vector((0,0,d))),r) for d,r in
                       ((.29,.21),(.13,.33),(-.11,.314),(-.21,.19))], 7)
        for j in range(3):
            a = phase+j*tau/3
            dx, dy = cos(a), sin(a)
            m.tube(color if j%2 else WOOL, [(*(end+Vector((r*dx,r*dy,-h))),w)
                   for h,r,w in ((.08,.089,.111),(.45,.136,.107),(.88+.17*sin(a),.228,.053))], 4)


def _label(m, strips):
    """Linguetta petrolio ripiegata sul bordo con cinque barrette ricamate."""
    # Coordinate nel lembo esterno. Prolungamento oltre la cimosa verso il fronte.
    def at(u, v, offset):
        i, j = max(0,int(u)), int(v)
        def sample(col):
            a, n, _ = strips[col][j]
            b, q, _ = strips[col][j+1]
            return (a+offset*n).lerp(b+offset*q, v-j)
        return sample(i).lerp(sample(i+1),u-i)

    # Sezioni dall’alto verso il basso. L'estremo ripiegato avvolge il cordoncino.
    start = len(strips[0])-6
    section = [(0,.325),(-.27,.25),(-.46,.08),(-.46,-.08),
               (-.28,-.24),(.48,-.265),(.48,-.16),(-.18,-.16),
               (-.32,0),(-.18,.16),(0,.19),(1,.19),(2,.19),(3,.19),
               (4,.19),(4,.32),(3,.32),(2,.32),(1,.32)]
    m.loft(TEAL, [[at(u,v,h) for u,h in section] for v in (start-1,start-.5,start,start+.5,start+1)])
    for i, height in enumerate((.17,.37,.59,.31,.16)):
        u = .54+i*.667
        m.tube(WOOL, [(*at(u,start+height*t,h),.055) for t,h in
                      ((-1,.276),(-.82,.35),(0,.35),(.82,.35),(1,.276))],5)


def blanket(m):
    guide = _profile()
    strips = [_turn(guide,i/WIDTH) for i in range(WIDTH+1)]
    _fabric(m, strips)
    _fringe(m, strips, False)
    _fringe(m, strips, True)
    _label(m, strips)
