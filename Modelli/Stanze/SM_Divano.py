"""Divano a due posti su telaio di noce. Il fronte in Blender guarda −Y."""

import sys
from math import cos, exp, radians, sin, tau
from pathlib import Path

from mathutils import Euler, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


VELVET = "MI_Ocra"
TEAL = "MI_Petrolio"
WOOD = "MI_Legno"
BRASS = "MI_Ottone"
LINEN = "MI_Avorio"


def piping(m, slot, path, radius, axis=(0, 0, 1)):
    """Cordoncino continuo, con la sezione normale al bordo anche sugli angoli."""
    points = [Vector(p) for p in path]
    rings = []
    for i, p in enumerate(points):
        tangent = (points[(i+1) % len(points)] - points[i-1]).normalized()
        across = tangent.cross(Vector(axis)).normalized()
        up = across.cross(tangent)
        rings.append([p + radius * (cos(a)*up + sin(a)*across) for a in (k*tau/8 for k in range(8))])
    m.loft(slot, rings, closed=True)


def saddle_stitch(m, seam):
    """Impuntura a passo costante sulla stoffa, anche sulla curva degli angoli."""
    points = [Vector(p) for p in seam]
    distance = 0.
    step = 1.36
    for p, q in zip(points, points[1:]+points[:1]):
        edge = q-p
        tangent = edge.normalized()
        # La punta affonda nella stoffa ai due capi. Il filo segue il rigonfiamento.
        n = Vector((tangent.y, -tangent.x, .37)).normalized()
        while distance < edge.length:
            at = p+distance*tangent
            m.tube("MI_Risvolto", [(*(at+t*tangent+h*n), r) for t,h,r in (
                (-.49,-.13,.052), (0,.081,.083), (.49,-.13,.052))], 4)
            distance += step
        distance -= edge.length


def contour(a, power):
    x, y = cos(a), sin(a)
    k = (abs(x)**power + abs(y)**power)**(-1/power)
    return x*k, y*k


def cushion(m, center, size, angles=(0, 0, 0), *, seat=False):
    """Bordi in tensione. La doppia trapuntatura curva la stoffa dello schienale."""
    width, length, depth = (s/2 for s in size)
    phase = center[0] * .12
    start = len(m.vertices)
    transform = Euler(tuple(radians(a) for a in angles)).to_matrix()
    def ring(r, h):
        points = []
        for i in range(96):
            a = tau*i/96
            u, v = contour(a, 3+5*r)
            x, y, z = width*r*u, length*r*v, depth*h
            if seat:
                # Leggero avvallamento di seduta fra due sostegni, fronte teso e continuo.
                z -= .013*y + .82*exp(-((x/21)**2+(y/18)**2))*max(0, h)
                z += .15*r*r*sin(3*a+phase)
                # Il velluto si raccoglie contro il bracciolo.
                reach = (abs(x)-26)/8
                z -= .85*exp(-reach*reach)*max(h,0)*(.5+.5*cos(.48*y+reach+phase))**4
            else:
                z += .0013*x*x
                y += .52*r*sin(4*a+phase)
                if h > 0:
                    for side in (-1, 1):
                        dx = x - side*14
                        d2 = (dx/6.1)**2 + (y/5.65)**2
                        # Quattro pieghe radiali divergono da ogni punto di fissaggio.
                        diagonal = (dx*dx-y*y)/(2+dx*dx+y*y)
                        z -= h*(3.28*exp(-d2) + .62*exp(-.38*d2)*diagonal**2)
                    z += .23*r*r*sin(3*a+phase)
            pull = exp(-((r - .81)/.18)**2) * max(0, h)
            z -= pull * (.48 + 1.17*abs(u*v)) * (.5+.5*cos(16*a+5*r+phase+sin(7*a)))**3
            # L'imbottitura si raccoglie in brevi pieghe oblique verso il bordino.
            tuck = exp(-((r-.888)/.113)**2)*max(h, 0)
            fold = 22*a+5.6*r+phase+1.6*sin(3*a+phase)
            z += tuck*(.22*sin(fold)-.72*(.5+.5*cos(fold))**5)
            z -= .34*exp(-((r-.92)/.03)**2)*max(h,0)
            z += r*r*.21*sin(7*a+3*r)
            y += r*r*.35*sin(5*a+phase+1.6*h)
            points.append((x, y, z))
        return points

    side = [(.15,-.98), (.39,-.96), (.70,-.92), (.86,-.84), (.955,-.67), (.99,-.42),
            (1,-.19), (.994,-.05), (.991,0), (.994,.05), (1,.19), (.996,.34), (.982,.53),
            (.956,.68), (.92,.77)]
    crown = [(r, 1.09-.32*(r/.92)**3) for r in (.88,.84,.80,.76,.72,.68,.63,.57,.53,.49,.45,.42,
                                                .39,.36,.33,.29,.26,.22,.18,.12,.08,.04)]
    m.loft(VELVET, [ring(r, h) for r, h in side+crown])
    piping(m, VELVET, ring(1.001, 0), .37)
    saddle_stitch(m, ring(1,.19))
    if not seat:
        for x in (-14,14):
            r = abs(x)/width
            h = 1.09-.32*(r/.92)**3
            button = h*(depth-3.28) + .0013*x*x
            m.tube(VELVET, [(x, 0, button + z, radius)
                   for z, radius in ((-.62,1.3),(.25,1.62),(.57,1.57),(.82,1.21),(.96,.54))], 24)
            m.collar(VELVET, (x,0,button+.58), (0,0,1), 1.62, 1.42, .16, 24)
            for slope in (-1,1):
                m.tube(LINEN if slope < 0 else TEAL, [(x+t,slope*t,button+z,.074)
                             for t,z in ((-.36,.85),(-.25,1),(.26,1),(.37,.85))],6)
    for i in range(start, len(m.vertices)):
        m.vertices[i] = Vector(center) + transform @ m.vertices[i]


def armrest(m, side):
    """Sezioni trasversali. La calotta e il plaid condividono la curva d'appoggio."""
    sections = []
    for j in range(41):
        y = -44.5 + 86*(.5-.5*cos(tau*j/80))
        end = max(0,(abs(y+1.5)-32.2)/10.8)
        k = (.04+.96*(1-end*end))**.5
        lift = 14*((y+44.5)/86)**2
        ring = []
        for i in range(49):
            a = tau*i/48
            x = 11*k*cos(a)
            if i == 24:
                ring.append((83*side+x,y,25.5))
                ring.append((83*side+x*1.024,y,38+.39*lift))
            if i < 24:
                z = 25.5 - 7.5*k*sin(a)
            else:
                z = 51 + lift - 11*k*sin(a)
            ring.append((83*side+x,y,z))
        ring.append((83*side+11*k*1.024,y,38+.39*lift))
        sections.append(ring)
    m.loft(VELVET, sections)
    for row in (7,33):
        piping(m, VELVET, sections[row], .34, (0,1,0))
    # Una cucitura corre sulla parete esterna e sparisce sotto la coperta.
    m.tube(VELVET, [(*(ring[-1] if side > 0 else ring[25]), .29) for ring in sections[7:34]], 8)


def blanket(m):
    """Plaid sul bracciolo. La trama si allenta alle due estremità del risvolto."""
    guide = [(69,41.25), (69.5,44.45), (70.45,49)]
    guide += [(83-11.43*cos(i*tau/24),51+11.43*sin(i*tau/24)) for i in range(13)]
    guide += [(94.55,49), (94.49,45), (94.55,41),
             (94.89,37.25), (95,35), (95.14,33.85), (95.36,33.11),
             (95.39,32.33), (95.26,30.73), (95.09,29.9), (95.18,29.18)]
    count = len(guide)
    def section(t):
        bands = []
        for i, (x,z) in enumerate(guide):
            prev, nxt = guide[max(0,i-1)], guide[min(count-1,i+1)]
            normal = Vector((prev[1]-nxt[1], 0, nxt[0]-prev[0])).normalized()
            y = -34+26*t+1.63*sin(i*.27+t)-1.9*t*t
            z += 14*((y+44.5)/86)**2 + max(0, (i-17)/10)*(.65*sin(9*t)+1.9*t)
            fold = .33*(1+sin(19*t+.25*i+sin(i*.28))) + .117*cos(35*t-.1*i)
            p = Vector((x,y,z)) + normal*fold
            bands.append((p+normal*.42, p-normal*.42))
        return [v[0] for v in bands]+[v[1] for v in reversed(bands)]
    start = len(m.surface)
    rows = 54
    strips = [section(i/rows) for i in range(rows+1)]
    m.loft(LINEN, strips)
    for row in range(rows):
        for i in range(count-1):
            selvage = min(row, rows-row-1)
            slot = None
            if i in (20, 23, 24) or selvage in (1, 4, 5, 6):
                slot = VELVET if i in (20, 24) and selvage in (4, 5, 6) else TEAL
            # Sul dorso piegato del plaid il rombo torna come spina di pesce,
            # intrecciato nei pannelli stessi per seguire le pieghe senza stacchi.
            if 8 <= selvage and 5 <= i <= 12:
                stripe = selvage-2*abs(i-8.5)
                if 8 <= stripe < 11 or 16 <= stripe < 19:
                    slot = TEAL
                elif 12 <= stripe < 15:
                    slot = VELVET
            # Un losangato bicolore segue le pieghe sul lembo esterno.
            if 10 <= row < 44 and 14 <= i < 20:
                distance = abs(row-26.5)/3 + abs(i-16.5)
                if 2.2 < distance < 3.2:
                    slot = TEAL
                if distance < 1.65:
                    slot = VELVET
            if slot:
                for j in (i, 2*count-2-i):
                    m.surface[start+row*2*count+j] = (slot, True)
    for i in range(1,rows,2):
        p = (strips[i][count-1]+strips[i][count])*.5
        m.tube(TEAL if i in (3, 5, 47, 49) else LINEN, [
            (*(p+Vector((.12*sin(i+h), .28*sin(i*.61+h*.28), -h))),r)
            for h,r in ((-.31,.17),(.45,.22),(.97,.29),(1.38,.18),(3.86,.24),
                        (5.45+.65*sin(i),.31))], 8)
        m.collar(TEAL, p-Vector((0,0,1.05)), (0,0,1), .36, .12, .29, 10)


def build(name):
    m = Model()
    for side in (-1, 1):
        for end in (-1, 1):
            # Piedi inclinati con puntali in ottone e taglio parallelo al pavimento.
            def foot(z, radius):
                return [((81-.29*z)*side+radius*cos(a), (33-.22*z)*end+radius*sin(a), z)
                        for a in (i*tau/24 for i in range(24))]
            m.loft("MI_Tela", [foot(0, 1.86), foot(.59, 1.88)])
            m.loft(BRASS, [foot(.57, 1.72), foot(.82, 1.98), foot(3.9, 2.35), foot(4.09, 2.24)])
            m.loft(WOOD, [foot(3.9, 2.28), foot(4.28, 2.32), foot(12, 3.34)])
    m.box(WOOD, (0, 0, 12.5), (184, 83, 5), 10, 1.5, 8)
    m.box(BRASS, (0, 0, 12.5), (184.2, 83.2, .38), 10.1, .10, 8)
    m.box(VELVET, (0, 0, 20.25), (188, 88, 12), 12, 5, 9)
    # Etichetta di tessitura ripiegata sotto la seduta, con un'onda a cinque punti.
    m.box(TEAL, (-55,-44.04,20.06), (6.14,3.8,.29), .47,.125,5,(90,0,0))
    for i, size in enumerate((.56,1.43,2.38,1.15,.42)):
        x = -55+(i-2)*.73
        m.rod(LINEN,(x,-44.22,20.06-size*.5),(x,-44.22,20.06+size*.5),.111,6)
    for edge in (-1,1):
        for i in range(4):
            x = -55+edge*2.52
            z = 18.46+i*.85
            m.rod(LINEN,(x,-44.185,z),(x,-44.185,z+.46),.065,5)
    m.box(VELVET, (0, 32, 46), (184, 23, 60), 10, 8, 8)
    for side in (-1, 1):
        armrest(m, side)
        x = 36*side
        cushion(m, (x, 19, 62), (72.1, 50, 23), (76, 0, 0))
        m.collision((83*side, -2, 54), (22, 84, 20))
        m.collision((83*side, 28, 69), (22, 28, 10))
    blanket(m)
    # Gli oggetti vengono appoggiati a 44 cm. Due gradini seguono la pendenza dello schienale.
    m.collision((0, -1, 13), (185, 85, 26))
    for side in (-1, 1):
        m.collision((83*side, -2, 35), (22, 84, 18))
    m.collision((0, 27, 35), (144, 30, 18))
    m.collision((0, 23, 55), (144, 40, 22))
    m.collision((0, 25, 76), (144, 36, 20))
    return m.finish(name, 80000)


if __name__ == "__main__":
    export_static(__file__, build)
