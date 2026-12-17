"""Taglio dei tessuti e tornitura per il salotto del ristoro. Quote in centimetri."""

from math import cos, sin, tau, pi, exp, sqrt, radians
from comune import Model

NUT, WOOD, DARK, BRASS = 'MI_Noce', 'MI_Legno', 'MI_Metallo', 'MI_Ottone'
RUST, TEAL, HONEY, BONE = 'MI_Parete', 'MI_Tela', 'MI_Ocra', 'MI_Avorio'
FELT, GLAZE, BLACK = 'MI_Risvolto', 'MI_Petrolio', 'MI_Schermo'


def rotate(m, start, x=0, y=0, z=0, angle=0):
    a = radians(angle)
    c, s = cos(a), sin(a)
    for p in m.vertices[start:]:
        p.x, p.y, p.z = x+c*p.x-s*p.y, y+s*p.x+c*p.y, z+p.z


def wire(m, slot, path, r=.32, sides=6):
    m.tube(slot, [(*point, r) for point in path], sides)


def piping(m, slot, path, radius=.32, sides=6):
    # Su un giro intero l'ultimo e il primo anello si saldano.
    from mathutils import Vector
    points = [Vector(p) for p in path]
    sections = []
    normal = (points[len(path)//3]-points[0]).cross(points[2*len(path)//3]-points[0]).normalized()
    for i, p in enumerate(points):
        tangent = (points[(i+1)%len(path)]-points[i-1]).normalized()
        v = tangent.cross(normal).normalized()
        u = v.cross(tangent)
        sections.append([p+radius*(u*cos(tau*j/sides)+v*sin(tau*j/sides)) for j in range(sides)])
    m.loft(slot, sections, closed=True)


def turn(m, slot, x, y, profile, n=32, closed=False):
    m.loft(slot, [[(x+r*cos(tau*i/n), y+r*sin(tau*i/n), z) for i in range(n)]
                  for z, r in profile], closed=closed)


def leg(m, x, y, dx, dy, top, radius, mat=NUT):
    # Puntale a tacco orizzontale sotto al fuso inclinato.
    def part(slot, profile):
        m.loft(slot, [[(x+dx*t+r*radius*cos(tau*j/14), y+dy*t+r*radius*sin(tau*j/14), top*t)
                       for j in range(14)] for t, r in profile])
    turn(m, BLACK, x, y, [(0, .51*radius), (.49, .57*radius)], 14)
    part(BRASS, [(.37/top, .62), (min(.13, .57/top), .67), (.22, .71), (.24, .69)])
    part(mat, [(.23, .62), (.71, .91), (.89, 1), (1, .95)])
    part(DARK, [(.86, 1.03), (.89, 1.11), (1.01, 1.11)])


def tack(m, slot, path, r=.135, length=.53, skip=1):
    """Filo teso lungo la linea tra due punti di entrata dell'ago."""
    for i in range(0, len(path)-1, skip):
        start, end = path[i], path[i+1]
        point = tuple(a+(b-a)*length for a, b in zip(start, end))
        m.rod(slot, start, point, r, 5)


def cushion(m, slot, place, a, b, depth, *, n=64, power=5, trim=None,
            loose=False, buttons=(), pull=1.6, phase=0, dye=None, tuft=None, thread=None):
    """Centro, due raggi e semispessore. La pezza scende verso la cucitura sui due lati."""
    ring = []
    for i in range(n):
        c, s = cos(tau*i/n), sin(tau*i/n)
        q = (abs(c)**power + abs(s)**power)**(-1/power)
        ring.append((a*q*c, b*q*s))

    def skin(x, y, f, height):
        u, v = f*x, f*y
        h = depth*height
        if loose:
            wave = sin(.87*x+.53*y+phase) + .57*cos(.79*y-.38*x)
            corner = (abs(x*y)/(a*b))**3
            # Angolo pizzicato e pieghe a ventaglio ai due lati del cordoncino.
            t = f**5
            u += t*(1.73*corner*x/a+.21*wave)
            v += t*(1.71*corner*y/b-.22*wave)
            side = 1 if height >= 0 else -1
            pinch = t*(1.71*corner + .68*(.5+.5*wave))
            # I due lembi sono pizzicati alla base dei quattro angoli. I due
            # piegoni sulla costa opposta accompagnano il peso dell'imbottitura.
            h -= side*pinch*min(1, abs(height)*1.89)
            h += t*(1.1*wave*abs(height)**.55+1.43*sin(x*.21+phase)*cos(y*.18))
            h -= side*min(1, abs(height)*1.93)*1.93*exp(-((u/a-.23*sin(phase))**2/.024+(v/b+.72)**2/.25))
            u -= 1.24*(u/a)*f**2*exp(-((v/b+.23*cos(phase))/.28)**2)
        elif height > 0:
            # Tensione verso il bordino e piccole pieghe inclinate sui fianchi.
            h += (.16*sin(.54*u+.19*v+phase)+.19*cos(.39*v-.21*u-2*phase))*f**3
            h -= 1.23*exp(-((f-.91)/.061)**2)*(abs(x*y)/(a*b))**3
        if height > 0:
            for px, py in buttons:
                dx, dy = u-px, v-py
                p, q = (dx+dy)*.7071, (dy-dx)*.7071
                pinch = (.19*exp(-p*p*.55-q*q/64)+.19*exp(-q*q*.55-p*p/64))
                h -= pull*(.79*exp(-(dx*dx+dy*dy)/28)+pinch)
        return place(u, v, h)

    levels = [(.07, 1), (.19, .998), (.31, .989), (.42, .977), (.53, .964), (.64, .945),
              (.74, .92), (.82, .88), (.895, .82), (.946, .73), (.982, .59), (1, .36)]
    if loose:
        levels = [(s, min(h, sqrt(1-s*s)*1.09+.01)) for s, h in levels]
        levels[-1] = (.996, .11)
    rows = ([(s, -h) for s, h in levels[::2]+[levels[-1]]] +
            [(1 if loose else 1.003, 0)] + list(reversed(levels)))
    surface = len(m.surface)
    fabric = [[skin(x, y, f, h) for x, y in ring] for f, h in rows]
    m.loft(slot, fabric)
    if dye:
        # Accostamento delle pezze lungo le cuciture effettive.
        for j in range(len(rows)-1):
            for i in range(n):
                mat = dye(i/n, j)
                if mat:
                    m.surface[surface+j*n+i] = (mat, True)
    # I piccoli cappucci centrali seguono anch'essi la deformazione del mobile.
    caps = m.faces[-2:]
    del m.faces[-2:]
    del m.surface[-2:]
    for cap, sign in zip(caps, (-1, 1)):
        k = len(m.vertices)
        m.vertices.append(m.vertices[cap[0]].copy())
        m.vertices[k][:] = skin(0, 0, 0, sign)
        for i, j in enumerate(cap):
            m.face((k, cap[i-1], j), slot, True)
    piping(m, trim or slot, [skin(x, y, 1.003, 0) for x, y in ring], .285 if loose else .37)
    if not loose:
        piping(m, slot, [skin(x, y, .982, .59) for x, y in ring], .265)
    if thread:
        rim = fabric[11 if loose else 10]
        tack(m, thread, rim+rim[:1], .126, .56)
    for x, y in buttons:
        f = (abs(x/a)**power+abs(y/b)**power)**(1/power)
        z = depth*(1-.18*f*f)-pull*.985
        # I bottoni rientrano nella fodera. Spalla arrotondata e anima piatta.
        m.tube(tuft or slot, [(*place(x, y, z+q), r) for q, r in (
            (-1.24, .71), (.13, 1.29), (.39, 1.29), (.58, 1.04), (.66, .64))], 11)


def scatter(m, slot, trim, x, y, z, width, height, angle, yaw, phase, **style):
    """Cuscino volante inclinato contro lo schienale."""
    v, w = radians(angle), radians(yaw)
    def place(u, t, h):
        s = u*cos(v)+t*sin(v)
        q = t*cos(v)-u*sin(v)
        a = h*.928+q*.378 + .004*s*s
        return x+s*cos(w)-a*sin(w), y+s*sin(w)+a*cos(w), z-q*.928+h*.378
    cushion(m, slot, place, width/2, height/2, 9.31,
            n=52, power=4.2, trim=trim, loose=True, phase=phase, **style)
