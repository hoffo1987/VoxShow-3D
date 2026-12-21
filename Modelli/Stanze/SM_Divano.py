"""Divano da studio. Il fronte guarda −Y, quote in centimetri. Vedi docs/arte/divano.md."""

import sys
from math import atan2, cos, exp, pi, radians, sin, sqrt, tau
from pathlib import Path

import bpy
from mathutils import Euler, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_model, material
from coperta import blanket
from tappezzeria import REPEAT_CM, generate


VELVET = "MI_Ciniglia"
CORD = "MI_Bordino"
TEAL = "MI_Petrolio"
WOOD = "MI_Legno"
BRASS = "MI_Ottone"
LINEN = "MI_Avorio"
THREAD = "MI_Ocra"


class Upholstery(Model):
    """I cartamodelli seguono la curvatura della stoffa. La coperta ha una sola isola."""

    def __init__(self):
        super().__init__()
        self.uv = {}

    def finish(self, name, limit):
        for slot, sample in ((VELVET,"MI_Ocra"), (CORD,"MI_Ocra"), ("MI_Plaid",LINEN)):
            if slot not in bpy.data.materials:
                mat = material(sample).copy()
                mat.name = slot
        obj = super().finish(name, limit)
        mesh = obj.data
        uv = mesh.uv_layers.active.data
        for face in mesh.polygons:
            coords = self.uv.get(face.index)
            if coords is not None:
                for i, p in zip(face.loop_indices, coords):
                    uv[i].uv = p
            elif mesh.materials[face.material_index].name in (VELVET, CORD):
                for i in face.loop_indices:
                    uv[i].uv *= 100/REPEAT_CM
        return obj

    def cloth(self, indices, points):
        self.uv[len(self.faces)] = [(x/REPEAT_CM, y/REPEAT_CM) for x,y in points]
        self.face(indices, VELVET, True)


def piping(m, slot, path, radius, axis=(0,0,1)):
    """Cordoncino rivestito in sbieco. La sezione segue la tangente anche negli angoli."""
    points = [Vector(p) for p in path]
    rings = []
    for i, p in enumerate(points):
        tangent = (points[(i+1) % len(points)] - points[i-1]).normalized()
        across = tangent.cross(Vector(axis)).normalized()
        up = across.cross(tangent)
        rings.append([p+radius*(cos(a)*up+sin(a)*across) for a in (k*tau/8 for k in range(8))])
    m.loft(slot, rings, closed=True)


def stitches(m, seam, axis=(0,0,1), step=.87, slot=THREAD, closed=True):
    """Impuntura a passo costante. Entrambi i capi di ciascun punto rientrano nella fodera."""
    edges = list(zip(seam, seam[1:]+seam[:1] if closed else seam[1:]))
    length = sum((q-p).length for p,q in edges)
    step = length/max(1, round(length/step))
    dist = .5*step
    for p,q in edges:
        edge = q-p
        tangent = edge.normalized()
        # Su una fascia perimetrale l'ago gira assieme al fianco.
        n = Vector(axis) if axis else tangent.cross(Vector((0,0,1)))
        while dist < edge.length:
            pt = p+dist*tangent
            m.tube(slot, [(*(pt+step*t*tangent+h*n),r) for t,h,r in
                          ((-.35,-.118,.033),(-.21,.047,.048),(.21,.047,.048),(.35,-.118,.033))], 4)
            dist += step
        dist -= edge.length


def soft_rect(u, v, w, d, radius):
    """Solo i quattro angoli del taglio vengono piegati, il centro mantiene la griglia del tessuto."""
    x,y = u*w,v*d
    a = max(0, 1+(abs(x)-w)/radius)
    b = max(0, 1+(abs(y)-d)/radius)
    x -= (1 if u>0 else -1)*radius*a*(1-sqrt(1-.5*b*b))
    y -= (1 if v>0 else -1)*radius*b*(1-sqrt(1-.5*a*a))
    return x,y


def perimeter(nx, ny):
    return ([(i,0) for i in range(nx)] + [(nx,j) for j in range(ny)]
            + [(i,ny) for i in range(nx,0,-1)] + [(0,j) for j in range(ny,0,-1)])


def covered_button(m, x, y, z):
    # La corona è incassata nel punto di trazione del capitonné.
    m.tube(VELVET, [(x,y,z+h,r) for h,r in
                    ((-.92,.74),(-.21,1.08),(.01,1.27),(.29,1.32),(.46,1.26),
                     (.58,1.1),(.689,.72),(.72,.26))], 32)
    m.collar(CORD, (x,y,z+.245), (0,0,1), 1.34,1.23,.104,32)
    for sign in (-1,1):
        m.tube(THREAD, [(x+t,y+t*sign,z+h,.057) for t,h in
                         ((-.34,.54),(-.255,.737),(0,.81+.05*sign),(.255,.737),(.34,.54))], 6)


def cushion(m, center, size, angles=(0,0,0), *, seat=False):
    """Due piatti cuciti a una fascia. Gli incavi sono del tessuto, non ombre stampate."""
    w, d, depth = (s/2 for s in size)
    phase = center[0]*.072+.7
    first = len(m.vertices)
    nx,ny = (68,64) if seat else (104,72)
    outline = perimeter(nx,ny)
    tuft = [] if seat else [(x+.19*sin(phase+y), y+.14*sin(x+phase), phase+x*.063+y*.054)
                            for x in (-20,0,20) for y in (-7.15,8.35)]
    radius = 5.3 if seat else 6.7

    def top(x, y):
        u,v = x/w,y/d
        edge = min(w-abs(x), d-abs(y))
        t = 1-exp(-max(0,edge)/3.2)
        h = depth*(.735+.265*t)
        h += (.39 if seat else 1.14)*((1-u*u)*(1-v*v))
        h += .113*sin(.22*x+.12*y+phase)+.065*sin(.49*y+.19*x)
        if seat:
            h -= .77*exp(-((x/21)**2+((y+1)/18)**2))+.28*v
        else:
            for cx,cy,angle in tuft:
                dx,dy = x-cx, y-cy
                r2 = dx*dx+dy*dy
                if r2 > 295:
                    continue
                a = atan2(dy,dx)
                rays = a*5+angle+.57*sin(3*a+angle)+.107*sqrt(r2)
                h -= 3.32*exp(-r2/21)+1.2*exp(-r2/68)
                h -= (1.41*exp(-r2/79)+.32*exp(-r2/147))*(.5+.5*cos(rays))**6
                h += .21*exp(-r2/72)*sin(7*a+.7*sqrt(r2))
                h -= .36*exp(-dy*dy/2.2-dx*dx/98)
        # Le pieghe partono dai punti di trazione e si smorzano verso il centro.
        for dist, pos, bias in ((w-abs(x),y,1. if x>0 else -1.), (d-abs(y),x,2. if y>0 else -2.)):
            if dist > 13:
                continue
            wave = .755*pos+bias+phase+.283*dist+1.62*sin(pos*.248+phase)
            pull = (.32+.63*abs(pos)/w)*(.45+.56*sin(pos*.17+bias+phase)**2)
            h -= exp(-((dist-3.54)/3.35)**2)*pull*(.5+.5*cos(wave))**6
            h += exp(-((dist-2.94)/2.95)**2)*.142*sin(1.43*wave)
        return h

    def point(i, j):
        u,v = 2*i/nx-1,2*j/ny-1
        x,y = soft_rect(u,v,w-.98,d-.98,radius)
        x += .11*u**3*sin(y*.27+phase)
        y += .19*v**3*cos(x*.23+phase)
        return Vector((x,y,top(x,y)))

    rim = [point(i,j) for i,j in outline]
    # La fascia centrale sporge tra i due filetti. Il filetto inferiore
    # corre sopra il piano di appoggio, quello superiore segue le grinze.
    profiles = [(-.98,-3.1),(-.957,-1.7),(-.87,-.47),(-.745,0),(-.64,.32),
                (-.45,.721),(-.1,.94),(.25,.867),(.47,.67),(.608,.42),(.679,.14)]
    rings = []
    for h, bulge in profiles:
        ring = []
        for x,y,z in rim:
            offset = bulge+.092*cos(x*.48+y*.33+phase+2*h)
            height = h*depth+(.8*max(0,h))*(z-depth*.735)
            ring.append(Vector((x*(1+offset/(w-.98)),y*(1+offset/(d-.98)),height)))
        rings.append(ring)
    rings.append(rim)
    start = len(m.vertices)
    lengths = [0.]
    for p,q in zip(rim, rim[1:]+rim[:1]):
        lengths.append(lengths[-1]+(q-p).length)
    count = len(rim)
    for ring in rings:
        m.vertices.extend(ring)
    m.face(reversed(range(start,start+count)), VELVET)
    for k in range(len(rings)-1):
        a,b = start+k*count,start+(k+1)*count
        for i in range(count):
            j = (i+1)%count
            ids = (a+i,a+j,b+j,b+i)
            m.cloth(ids, [(lengths[l],m.vertices[idx].z) for l,idx in zip((i,i+1,i+1,i),ids)])

    # Riutilizza il perimetro del piatto, senza una seconda superficie sotto i bottoni.
    border = start+(len(rings)-1)*count
    grid = {pair:border+k for k,pair in enumerate(outline)}
    for j in range(1,ny):
        for i in range(1,nx):
            grid[i,j] = len(m.vertices)
            m.vertices.append(point(i,j))
    for j in range(ny):
        for i in range(nx):
            ids = (grid[i,j],grid[i+1,j],grid[i+1,j+1],grid[i,j+1])
            m.cloth(ids, [(m.vertices[t].x+center[0],m.vertices[t].y) for t in ids])

    piping(m, CORD, rim, .315)
    piping(m, CORD, rings[3], .269)
    # Impuntura sul piatto, parallela al bordo. Campiona le vere righe della rete.
    seam = [m.vertices[grid[i+1,j+1]] for i,j in perimeter(nx-2,ny-2)]
    stitches(m, seam, step=.98 if seat else 1.06)
    for x,y,_ in tuft:
        # L'asse del bottone penetra nella schiuma e copre la fine delle pinces.
        crown = max(top(x+cos(tau*i/12),y+sin(tau*i/12)) for i in range(12))
        covered_button(m, x, y, crown-.07)

    transform = Euler(tuple(radians(a) for a in angles)).to_matrix()
    for i in range(first,len(m.vertices)):
        m.vertices[i] = Vector(center)+transform@m.vertices[i]


def armrest(m, side):
    """Il pannello di testa rientra sotto il filetto, la cuffia è un unico taglio continuo."""
    profile = [(-44.84,.18),(-44.73,.46),(-44.49,.68),(-44.12,.808),(-43.96,.852),
               (-43.86,.877),(-43.62,.90),(-43.14,.931),(-42.45,.958),(-41.54,.978)]
    profile += [(-40+78*i/50,1-.015*max(0,(abs(-40+78*i/50)-34)/6)**2) for i in range(51)]
    profile += [(39.16,.975),(40.1,.936),(40.72,.87),(41.04,.71),(41.29,.49),(41.5,.19)]
    rings = []
    for y,k in profile:
        lift = 14*((y+44.5)/86)**2
        ring = []
        # Fra le due calotte rimane una parete morbida appena convessa.
        for i in range(25):
            a = pi*i/24
            ring.append((11*cos(a),25.5-7.5*sin(a)))
        for i in range(1,10):
            t = i/10
            ring.append((-11-.262*sin(t*pi),25.5+(25.5+lift)*t))
        for i in range(37):
            a = pi*i/36
            ring.append((-11*cos(a),51+lift+11*sin(a)))
        for i in range(1,10):
            t = i/10
            ring.append((11+.262*sin(t*pi),51+lift-(25.5+lift)*t))
        middle = 39.5+lift*.5
        points = []
        for j,(x,z) in enumerate(ring):
            a = tau*j/len(ring)
            pleat = exp(-((y+40.1)/3.62)**2)*(.5+.5*cos(17*a+.39*y+side))**5
            stretch = k*(1-.021*pleat+.0025*sin(5*a+.28*y))
            points.append(Vector((83*side+x*stretch,y,middle+(z-middle)*stretch)))
        rings.append(points)
    first = len(m.faces)
    m.loft(VELVET, rings)
    arc = [0.]
    mid = rings[27]
    for p,q in zip(mid,mid[1:]+mid[:1]):
        arc.append(arc[-1]+(p-q).length/REPEAT_CM)
    # I due pannelli ritagliati dentro i filetti hanno ordito verticale.
    # Proiettarli come la cuffia farebbe convergere tutti i fili al centro.
    n = len(mid)
    rear = len(rings)-4
    for face in (*range(first, first+5*n), *range(first+rear*n, len(m.faces))):
        m.uv[face] = [(m.vertices[i].x/REPEAT_CM, m.vertices[i].z/REPEAT_CM)
                      for i in m.faces[face]]
    for k in range(5,rear):
        for j in range(n):
            a,b = profile[k][0]/REPEAT_CM,profile[k+1][0]/REPEAT_CM
            m.uv[first+k*len(mid)+j] = [(arc[j],a),(arc[j+1],a),(arc[j+1],b),(arc[j],b)]
    piping(m, CORD, rings[5], .325, (0,1,0))
    piping(m, CORD, rings[-4], .272, (0,1,0))
    stitches(m, rings[3], (0,-1,0), .87)
    # La ribattitura sul fianco scende sotto la coperta.
    i = -5 if side > 0 else 29
    seam = [ring[i] for ring in rings[5:-3]]
    m.tube(CORD, [(*point,.182) for point in seam],8)
    stitches(m, [p+Vector((0,0,.535)) for p in seam], (side,0,0),.94,closed=False)


def feet(m):
    """Noce tornito su piastre incassate. Il puntale e il feltro hanno il fondo in piano."""
    for side in (-1,1):
        for end in (-1,1):
            def ring(z,r):
                return [((81-.29*z)*side+r*cos(a), (33-.22*z)*end+r*sin(a), z)
                        for a in (i*tau/44 for i in range(44))]
            def foot(slot, shape):
                m.loft(slot, [ring(z,r) for z,r in shape])
            foot("MI_Tela", [(0,1.66),(.04,1.82),(.33,1.84),(.44,1.75)])
            foot(BRASS, [(.27,1.78),(.36,1.94),(.53,2.01),(2.73,2.24),
                         (2.86,2.25),(2.92,2.16),(3.03,2.17),(3.1,2.28),(3.27,2.25)])
            foot(WOOD, [(3.2,2.16),(3.41,2.23),(5.2,2.44),(8.2,2.92),(9.63,3.2),(10.23,3.24)])
            foot(BRASS, [(9.44,3.13),(9.56,3.32),(9.77,3.35),(9.81,3.54),(10.13,3.58)])
            m.box("MI_Tela", (78.1*side,30.8*end,10.22), (9.5,9.5,.65),1.48,.21,5)
            for dx in (-3.46,3.46):
                for dy in (-3.46,3.46):
                    x,y = 78.1*side+dx,30.8*end+dy
                    m.rod(BRASS, (x,y,9.765), (x,y,10.02),.351,16)
                    m.box("MI_Tela", (x,y,9.76),(.517,.082,.026),rotation=(0,0,30*side*end))


def frame(m):
    feet(m)
    m.box(WOOD, (0,0,12.42), (184,83,4.91),10,1.27,10)
    m.box(BRASS, (0,0,11.86), (184.08,83.08,.195),10.04,.071,10)
    m.box(BRASS, (0,0,12.36), (184.07,83.07,.108),10.04,.038,10)
    m.box("MI_Tela", (0,0,14.92), (182,81,1.43),9,.4,6)
    m.box(VELVET, (0,0,20.52), (187.84,88,11.52),11.8,4.01,12)
    m.box(VELVET, (0,32.36,46), (183.9,22.58,60.1),9,7.88,12)
    # Un bordo lungo la traversa. Dietro, le giunte dei teli convergono al centro.
    border = []
    for i, (sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(13):
            a = (i+j/12)*pi/2
            border.append(Vector((82.12*sx+11.8*cos(a),32.2*sy+11.8*sin(a),19.36)))
    piping(m, CORD, border, .175)
    stitches(m, [p+Vector((0,0,.55)) for p in border], None, 1.02)
    m.rod(CORD, (0,43.64,24.8), (0,43.64,68.27), .164,10)
    for x in (-.58,.58):
        stitches(m,[Vector((x,43.65,26)),Vector((x,43.65,68))],(0,1,0),1.05,closed=False)
    # Linguetta di tela ripiegata con la forma d'onda dello studio ricamata.
    m.box(TEAL, (-55,-44.12,20.63), (6.94,4.71,.411), .46,.17,6,(90,0,0))
    for i, size in enumerate((.47,1.18,2.07,2.59,1.56,1.01,.52)):
        x = -55+(i-3)*.614
        m.rod(LINEN if i!=3 else THREAD,(x,-44.345,20.63-size*.5),(x,-44.345,20.63+size*.5),.113,8)
    for sign in (-1,1):
        x = -55+sign*2.824
        stitches(m,[Vector((x,-44.321,18.86)),Vector((x,-44.321,22.39))],(0,-1,0),.58,LINEN,False)


def build(name, fabric_folder=None):
    if fabric_folder:
        generate(fabric_folder, include_blanket=True)
    m = Upholstery()
    frame(m)
    for side in (-1, 1):
        armrest(m, side)
        cushion(m, (36*side,19.74,63.4), (71.94,49.34,22.3), (76,0,0))
        m.collision((83*side, -2, 54), (22, 84, 20))
        m.collision((83*side, 28, 69), (22, 28, 10))
    start = len(m.faces)
    blanket(m)
    for i in range(start,len(m.faces)):
        if i in m.uv:
            m.surface[i] = ("MI_Plaid",True)
    m.collision((0,-1,13), (185,85,26))
    for side in (-1,1):
        m.collision((83*side,-2,35), (22,84,18))
    m.collision((0,27,35), (144,30,18))
    m.collision((0,23,55), (144,40,22))
    m.collision((0,25,76), (144,36,20))
    return m.finish(name, 225000)


if __name__ == "__main__":
    export_model(__file__, build, with_textures=True)
