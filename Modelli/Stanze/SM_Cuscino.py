"""Fodera quadrata in velluto, 40 × 18 × 38 cm. Il bordo inferiore posa su Z = 0."""

import sys
from math import cos, exp, pi, sin, sqrt, tau
from pathlib import Path

from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


TEAL = "MI_Petrolio"
LINEN = "MI_Avorio"
OCHRE = "MI_Ocra"
STEPS = 144


def cut(r, a):
    """Tracciato del cartamodello prima delle riprese e della chiusura dei due teli."""
    c, s = cos(a), sin(a)
    power = 2 + 11*r**3
    k = r/(abs(c)**power + abs(s)**power)**(1/power)
    return c*k, s*k


def panel(r, side):
    points = []
    for i in range(STEPS):
        a = i*tau/STEPS
        u, v = cut(r, a)
        edge = r*r
        # I lati si tendono tra le punte. Un angolo è più raccolto dopo l'uso.
        corner = (u*v)**2
        x = 20*u*(1-.067*edge*(1-v*v)) + edge*(.24*sin(5*a) + .17*sin(2*a+.4))
        z = 19*v*(1-.085*edge*(1-u*u)) + edge*(.37*sin(3*a+.6) + .17*cos(7*a))
        z -= 1.24*exp(-((u+.89)**2+(v-.93)**2)/.044)
        if z < -15:
            z += .088*(z+15)**2
        # Incontro fra le riprese del bottone e le pieghe corte del cordoncino.
        pull = 3.38*exp(-(r/.147)**2)
        pull += min(1, r*11)*exp(-(r/.315)**2)*(.72*cos(4*a+side*.37)+.19*sin(7*a))
        pull += .85*exp(-((r-.21)/.15)**2)*(.5+.5*sin(5*a+3.1*r+.38*side))**7
        sweep = 17*a+side*4.85*r+1.23*sin(4*a)+.84*sin(2*a+.5)
        pull += (.53+1.84*corner)*exp(-((r-.798)/.148)**2)*(.5+.5*cos(sweep))**4
        tuck = 31*a-7.5*r+1.38*cos(7*a+.62*side)
        pull += (.61+1.17*corner)*exp(-((r-.917)/.103)**2)*(.5+.5*sin(tuck))**3
        pull += .31*exp(-((r-.898)/.019)**2)
        # Leggero cedimento sotto il peso della falda superiore.
        loft = (9.1-pull-.33*v+.124*sin(3*a)*r)*sqrt(1-r**3.25)*(1-.68*corner)
        bend = edge*(.86*sin(2*a+.35)+.63*cos(3*a-.36)+.18*sin(9*a))
        points.append(Vector((x, bend-side*loft, z)))
    return points


def welt(m, edge):
    """Anima tonda di corda avorio, presa nel margine di cucitura dei due teli."""
    rings = []
    for i, p in enumerate(edge):
        tangent = (edge[(i+1) % STEPS]-edge[i-1]).normalized()
        out = tangent.cross(Vector((0,-1,0))).normalized()
        across = tangent.cross(out)
        rings.append([p+.296*(cos(a)*out+sin(a)*across) for a in (j*tau/10 for j in range(10))])
    m.loft(LINEN, rings, closed=True)


def backstitch(m, seam, side):
    """Punti misurati lungo l'orlo, con una travetta in corrispondenza delle punte."""
    loop = seam+[seam[0]]
    lengths = [0.]
    for p,q in zip(loop,loop[1:]):
        lengths.append(lengths[-1]+(q-p).length)
    i = 0
    count = 112
    for j in range(count):
        thread = []
        bar = j % (count//4) in (13,14)
        for t,dy,r in ((.05,-.135,.045),(.18,.044,.063),(.67,.044,.063),(.79,-.135,.045)):
            pos = lengths[-1]*(j+t)/count
            while lengths[i+1] < pos:
                i += 1
            u = (pos-lengths[i])/(lengths[i+1]-lengths[i])
            p = loop[i].lerp(loop[i+1],u)
            thread.append((p.x,p.y-side*dy,p.z,r*(1.38 if bar else 1)))
        m.tube(OCHRE if bar else LINEN,thread,4)


def button(m, side):
    """Il centro rivestito d'ocra è anche il disco solare del ricamo."""
    m.tube(OCHRE, [(0,-side*y,0,r) for y,r in (
        (5.16,.62),(5.76,1.18),(6.37,1.61),(6.66,1.78),(6.95,1.79),
        (7.12,1.71),(7.27,1.52),(7.36,1.26),(7.42,.84),(7.438,.39))],32)
    m.collar(LINEN,(0,-side*6.86,0),(0,1,0),1.812,1.71,.133,32)
    for sign in (-1,1):
        m.tube(TEAL, [(x,-side*y,sign*x,.079) for x,y in (
            (-.45,7.23),(-.389,7.438),(-.25,7.51),(0,7.56+.083*sign),
            (.25,7.51),(.389,7.438),(.45,7.23))],7)


def embroidery(m):
    """I cordoni seguono la superficie già drappeggiata, comprese le pieghe della trapunta."""
    cloth = BVHTree.FromPolygons(m.vertices, m.faces)

    def couch(slot, trace, width):
        path = []
        for i, (x,z) in enumerate(trace):
            point, normal, _, _ = cloth.ray_cast((x,-15,z),(0,1,0))
            tip = i in (0,len(trace)-1)
            p = point + normal*width*(-.82 if tip else .21)
            path.append((*p,width*(.64 if tip else 1)))
        m.tube(slot, path, 6)

    # Aureola ricamata a filo doppio. Nei raggi la seta cambia colore a ritmo alterno.
    for r, slot, w in ((3.14,OCHRE,.147),(3.62,LINEN,.082),(5.13,OCHRE,.124)):
        couch(slot, [(r*cos(a),r*sin(a)) for a in (pi*i/66 for i in range(67))], w)
    for i in range(15):
        a = pi*(i+1)/16
        length = 2.26 if i % 2 else 1.27
        couch(LINEN if i%2 else OCHRE,
              [(r*cos(a),r*sin(a)) for r in (5.78+j*length/8 for j in range(9))], .117)
    # Il riflesso si accorcia verso il basso. Le due onde scavalcano i piccoli avvallamenti.
    for z, span, slot, width in ((-2.33,10.03,LINEN,.122),(-3.21,8.48,OCHRE,.144),(-4.33,5.92,LINEN,.087)):
        couch(slot, [(x,z+.39*cos(.64*x+.22*z)) for x in (span*(j/51-1) for j in range(103))], width)


def build(name):
    m = Model()
    radii = (.018,.033,.052,.072,.089,.105,.127,.146,.168,.193,.22,.25,.273,.295,.324,
             .35,.385,.42,.46,.50,.54,.58,.62,.65,.68,.709,.732,.755,.78,.802,.82,.836,
             .855,.87,.883,.898,.913,.927,.94,.953,.965,.977,.986,.993,.997,.9994)
    edge = panel(1,0)
    rings = [panel(r,-1) for r in radii]+[edge]+[panel(r,1) for r in reversed(radii)]
    m.loft(TEAL,rings)
    embroidery(m)
    for side in (-1,1):
        button(m,side)
        backstitch(m,panel(.898,side),side)
    welt(m,edge)

    # Origine e ingombro condivisi con la simulazione della fodera.
    for axis, span in enumerate((40,18,38)):
        lo = min(v[axis] for v in m.vertices)
        hi = max(v[axis] for v in m.vertices)
        for v in m.vertices:
            v[axis] = span*((v[axis]-lo)/(hi-lo) - (0 if axis == 2 else .5))
    m.collision((0,0,19),(38,16,37))
    obj = m.finish(name,56000)
    # La trama continua su ciascun telo fino al cordoncino, senza cambiare
    # direzione quando il fianco si inclina. Un rapporto del tessuto ogni 24 cm.
    data = obj.data
    uv = data.uv_layers.active.data
    chart = [(20*x/24,19*z/24) for r in (*radii,1,*reversed(radii))
             for x,z in (cut(r,i*tau/STEPS) for i in range(STEPS))]
    for corner in data.loops:
        if corner.vertex_index < len(chart):
            uv[corner.index].uv = chart[corner.vertex_index]
    return obj


if __name__ == "__main__":
    export_static(__file__, build)
