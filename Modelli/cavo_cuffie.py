"""Cavo rimovibile per i render in Blender. In gioco lo costruisce FVoxHeadphoneCable."""

from math import cos, sin, tau, radians
from mathutils import Vector, Matrix
from comune import Model
from ascolto import BLACK, FELT, BRASS, STEEL

RADIUS = .18
LENGTH = 147.74
OFFSET = Vector((0,0,3.5))
SOCKET = Vector((7.36,-2.62,10.36))
OUT = Vector((0,-.6,-.8))
# Trasformazione delle cuffie nella terna del rack, origine sul piano superiore.
RACK_ROTATION = Matrix.Rotation(radians(-6),3,'Z')
RACK_OFFSET = Matrix.Rotation(radians(12),3,'Z') @ Vector((-1,-5,0))


def connector(origin, axis, large):
    """Battute da 3,5 e 6,35 mm. Lo spinotto intero si vede solo scollegato."""
    m = Model()
    r, length = (.68,4.3) if large else (.43,3.6)
    u = axis.orthogonal().normalized()
    v = axis.cross(u)

    def at(t, a=0, b=0):
        return origin+axis*t+u*a+v*b

    def sleeve(slot, profile, n=40):
        m.tube(slot, [(*at(t*length),radius*r) for t,radius in profile], n)

    sleeve(STEEL, [(-.036,.393),(.006,.393),(.012,.833),(.027,.931),
                   (.052,.949),(.102,.949),(.113,.898),(.127,.863)])
    sleeve(BRASS, [(.107,.896),(.126,1.),(.165,1.),(.188,.912)])
    sleeve(BLACK, [(.171,.881),(.198,.974),(.257,.974),(.267,.936),(.451,.936),
                   (.464,.973),(.488,.973),(.505,.892)])
    # La presa a losanghe nasce dalle diagonali fra due cerchi sfasati.
    steps, rows = 72,8
    base = len(m.vertices)
    for j in range(rows+1):
        for i in range(steps):
            a = tau*i/steps
            t = length*(.264+.196*j/rows)
            radius = r*(1.008 if (i+j)%2 and j not in (0,rows) else .932)
            m.vertices.append(at(t,radius*cos(a),radius*sin(a)))
    for j in range(rows):
        for i in range(steps):
            a,b = base+j*steps+i,base+j*steps+(i+1)%steps
            c,d = b+steps,a+steps
            if (i+j)%2:
                a,b,c,d = b,c,d,a
            slot = BRASS if large else STEEL
            m.face((a,b,c),slot)
            m.face((a,c,d),slot)
    m.face(reversed(range(base,base+steps)),slot)
    m.face(range(base+rows*steps,base+(rows+1)*steps),slot)
    sleeve(BRASS,[(.496,.866),(.515,.98),(.541,.98),(.552,.872)])
    sleeve(FELT,[(.541,.854),(.581,.836),(.631,.736),(.642,.712),(.649,.63),
                (.681,.63),(.689,.709),(.734,.687),(.746,.662),(.755,.57),
                (.78,.57),(.792,.648),(.834,.624),(.847,.61),(.854,.53),
                (.88,.53),(.89,.59),(.931,.542),(.986,.49),(1.,RADIUS/r)])
    if large:
        # Due anelli isolanti separano i tre poli del jack stereo.
        m.tube(BRASS,[(*at(t),rad) for t,rad in ((-3.046,.102),(-3.024,.162),(-2.866,.269),
              (-2.771,.306),(-2.696,.31),(-2.397,.24),(-2.322,.249),(-2.239,.309),
              (-2.207,.316),(-1.424,.316),(-.176,.316),(-.118,.378),(-.074,.44),(.011,.442))],48)
        for t in (-2.136,-1.428):
            m.rod(FELT,at(t-.059),at(t+.059),.319,48)
        for t in (.129,.362,.895):
            m.collar(FELT,at(t),axis,.651,.624,.026,44)
    return m.finish("Adattatore da 6,35 mm" if large else "Spina da 3,5 mm",10400)


def bend(path, a, b, c, steps=24):
    start = path[-1]
    a,b,c = Vector(a),Vector(b),Vector(c)
    for i in range(1,steps+1):
        t = i/steps
        path.append(start*(1-t)**3 + a*3*t*(1-t)**2 + b*3*t*t*(1-t) + c*t**3)


def loop(radius):
    # Le spire sono a contatto sul piano. Si alzano solo quando scavalcano
    # la precedente, conservando il diametro esterno della guaina.
    path = [SOCKET+OFFSET+3.55*OUT]
    y = -4.5-radius
    bend(path,path[0]+OUT*5.61,(7.36,y+.1,1.3),(10.77,y,.35))
    bend(path,(12.16,y,.18),(14.31,y,.18),(15.45,y,.18),12)
    for i in range(1,283):
        t = i/100
        levels = (max(0,min(1,(t-j+.162)/.106)) for j in (1,2))
        h = sum(.38*k*k*(3-2*k) for k in levels)
        a = tau*(t-.25)
        path.append(Vector((15.45+radius*cos(a),-4.5+radius*sin(a),.18+h)))
    bend(path,path[-1]+Vector((1.41,-2.998,.08)),(12.87,-13.21,1.157),(8.731,-13.32,.419))
    bend(path,(6.61,-13.38,.184),(3.926,-13.677,.415),(2.24,-13.88,.59),18)
    return path


def hanging(drop):
    # La grande ansa scende davanti al pannello. I due estremi restano
    # allineati alla presa 13 e al jack obliquo del padiglione destro.
    socket = RACK_OFFSET+RACK_ROTATION @ Vector((7.36,-10.29367,8.86374))
    axis = RACK_ROTATION @ Vector((0,-.661614,.749844)).normalized()
    root = Vector((12.6,-23.235,-7.1))
    path = [socket+3.55*axis]
    bend(path,path[0]+axis*7.9,(4.26,-34.2,7.88),(3.44,-35.52,-5.24))
    bend(path,(2.27,-37.4,-20.3),(3.082,-38,-drop),(8.932,-38,-drop))
    bend(path,(14.78,-38,-drop),(12.6,-39.62,-25.15),(12.6,-37.14,-14.45))
    bend(path,(12.6,-36.026,-9.641),(12.6,-34.272,-7.1),root-Vector((0,4.25,0)))
    return path


def cable(rack=False):
    # Compensa la lunghezza dei raccordi nel percorso della guaina.
    low, high = (30.,85.) if rack else (4.,7.)
    for _ in range(22):
        mid = (low+high)*.5
        points = hanging(mid) if rack else loop(mid)
        lengths = [0.]
        for a,b in zip(points,points[1:]):
            lengths.append(lengths[-1]+(b-a).length)
        if lengths[-1] < LENGTH:
            low = mid
        else:
            high = mid
    if abs(lengths[-1]-LENGTH)>.001:
        raise ValueError(f"Lunghezza cavo {lengths[-1]:.3f} cm")
    print("Cavo sul rack" if rack else "Cavo avvolto",lengths[-1],mid,flush=True)
    m = Model()
    m.tube(FELT,[(*point,RADIUS) for point in points],20)
    obj = m.finish("Cavo cuffie",16000)
    uv = obj.data.uv_layers.new(name="Calza").data
    for i,face in enumerate(obj.data.polygons[:-2]):
        j,k = divmod(i,20)
        for corner,(a,b) in zip(face.loop_indices,((k,j),(k+1,j),(k+1,j+1),(k,j+1))):
            uv[corner].uv = (a/20,lengths[b]/(tau*RADIUS))
    axis = RACK_ROTATION @ Vector((0,-.661614,.749844)).normalized() if rack else OUT
    plug = connector(points[0]-3.55*axis,axis,False)
    away = Vector((0,-1,0)) if rack else Vector((.993,.117,-.023)).normalized()
    adapter = connector(points[-1]-4.25*away,away,True)
    return obj,plug,adapter
