"""Flange stampate, bordi rullati e mozzo a tre chiavette della bobina."""

from math import cos, radians, sin, tau

from mathutils import Vector
from regia import DARK, GOLD, RUBBER, STEEL, TEAL

ALLOY = "MI_Flangia"
CARD = "MI_Cartellino"
N = 192
HUB = 5.72


def local(side,x,d,v):
    """I riferimenti di stampa rimangono leggibili da entrambe le facce."""
    return side*x,-side*d,16+v


def circle(side,r,d):
    return [local(side,r*cos(i*tau/N),d,r*sin(i*tau/N)) for i in range(N)]


def lathe(m,side,slot,profile):
    m.loft(slot,[circle(side,r,d) for r,d in profile],closed=True)


def flange(m,side):
    # Le sei finestre e le fasce di giunzione condividono realmente i vertici.
    # La sezione di ogni smusso corre intorno al foro, anche sul rovescio.
    index = {}
    def vertex(p):
        key = tuple(round(v,6) for v in p)
        if key not in index:
            index[key] = len(m.vertices)
            m.vertices.append(Vector(p))
        return index[key]
    def join(a,b,slot=ALLOY,smooth=True):
        a,b = list(map(vertex,a)),list(map(vertex,b))
        for i in range(len(a)):
            j = (i+1)%len(a)
            m.face((a[i],a[j],b[j],b[i]),slot,smooth)
    def edge(profile):
        for (r1,d1),(r2,d2) in zip(profile,profile[1:]):
            join(circle(side,r1,d1),circle(side,r2,d2))
    edge(((5.823,1.623),(5.67,1.616),(5.563,1.568),(5.541,1.497),
          (5.541,1.364),(5.602,1.319),(5.823,1.314)))
    edge(((14.119,1.314),(15.406,1.314),(15.586,1.339),(15.877,1.422),
          (15.956,1.498),(16,1.597),(15.978,1.715),(15.878,1.786),
          (15.687,1.797),(15.547,1.789),(15.409,1.755),(15.331,1.722),
          (14.421,1.722),(14.296,1.679),(14.184,1.631),(14.119,1.623)))
    # Sul bordo di ciascun settore due lati del quadrato parametrico
    # corrispondono ad archi di cerchio e gli altri due alle mezzerie delle razze.
    perimeter = []
    for a,b in (((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1)),((-1,-1),(1,-1))):
        for j in range(N//6):
            perimeter.append(tuple(u+(v-u)*j/(N//6) for u,v in zip(a,b)))
    for k in range(6):
        def contour(d,lip=None):
            path = []
            for u,v in perimeter:
                if lip is None:
                    r = 9.971+4.148*u
                    a = (k+.5+.5*v)*tau/6
                else:
                    # Apertura trapezoidale con raccordi, più larga verso la periferia.
                    q = (abs(u)**3.62+abs(v)**3.62)**(-1/3.62)
                    x,t = u*q,v*q
                    r = 10.075+(3.552+lip)*x
                    a = (k+.5)*tau/6+t*(radians(16.765+2.964*x)+lip/r)
                path.append(local(side,r*cos(a),d,r*sin(a)))
            return path
        loops = [contour(d,w) for d,w in (
            (1.623,None),(1.623,.119),(1.614,.074),(1.584,.031),
            (1.54,.005),(1.505,0),(1.386,0),(1.344,.023),
            (1.319,.068),(1.314,.112),(1.314,None))]
        for j,(a,b) in enumerate(zip(loops,loops[1:])):
            join(a,b,ALLOY if j in (0,9) else STEEL,j not in (0,9))
    # Filetti protetti dai due risvolti del cerchio. Nessuna vite sul nastro.
    lathe(m,side,GOLD,((14.401,1.689),(14.401,1.733),(14.356,1.747),(14.297,1.681)))
    lathe(m,side,TEAL,((15.651,1.77),(15.594,1.837),(15.448,1.837),(15.389,1.738)))
    lathe(m,side,GOLD,((15.814,1.754),(15.799,1.807),(15.728,1.811),(15.703,1.766)))
    lathe(m,side,DARK,((5.985,1.598),(5.978,1.638),(5.922,1.638),(5.916,1.598)))


def keyed(side,depth,offset=0):
    """Sede da 76,2 mm con tre incavi di bloccaggio."""
    path = []
    for i in range(N):
        a = i*tau/N
        delta = abs((i-N//4+32)%64-32)
        r = 3.81+offset+(.433,.432,.418,.309,.035,0)[min(delta,5)]
        path.append(local(side,r*cos(a),depth,r*sin(a)))
    return path


def core(m):
    # Mantello del mozzo tra le flange. La gola è passante da un lato all'altro.
    m.loft(DARK,[circle(1,r,d) for r,d in (
        (5.513,-1.478),(5.513,-1.334),(HUB,-1.295),(HUB,1.295),
        (5.513,1.334),(5.513,1.478))]+[
        keyed(1,1.478,.036),keyed(1,1.43),keyed(1,-1.43),keyed(1,-1.478,.036)],closed=True)
    for side in (-1,1):
        m.loft(GOLD,[circle(side,r,d) for r,d in (
            (5.639,1.444),(5.639,1.605),(5.581,1.659),(4.448,1.659),
            (4.356,1.763),(4.311,1.783))]+[
            keyed(side,1.783,.109),keyed(side,1.75,.038),keyed(side,1.691),
            keyed(side,1.461)],closed=True)
        lathe(m,side,TEAL,((5.578,1.616),(5.548,1.713),(5.492,1.737),
                          (4.526,1.737),(4.456,1.684),(4.442,1.617)))
        lathe(m,side,DARK,((5.752,1.58),(5.73,1.673),(5.68,1.702),(5.591,1.649)))
        lathe(m,side,STEEL,((4.498,1.658),(4.452,1.738),(4.407,1.744),(4.392,1.682)))
        for j in range(6):
            a = tau*j/6
            screw(m,side,5.003*cos(a),5.003*sin(a),a*.69+side*.482)
        for j in range(3):
            a = tau*(j/3+.25)
            # Invito segnato a smalto in corrispondenza di ciascuna chiavetta.
            m.loft(GOLD,[[local(side,r*cos(a+t),d,r*sin(a+t)) for r,t in
                          ((4.676,0),(5.22,-.064),(5.22,.064))]
                         for d in (1.732,1.753)],False)


def screw(m,side,x,v,theta):
    def at(u,d,w):
        return local(side,x+u*cos(theta)-w*sin(theta),d,v+u*sin(theta)+w*cos(theta))
    m.tube(DARK,[(*at(0,d,0),r) for d,r in (
        (1.68,.461),(1.781,.461),(1.813,.402))],32)
    m.tube(GOLD,[(*at(0,d,0),r) for d,r in (
        (1.785,.371),(1.831,.398),(1.874,.398),(1.889,.347))],32)
    m.rod(RUBBER,at(0,1.868,0),at(0,1.921,0),.315,32)
    # Testa a taglio vero. Le due lunette svasate lasciano visibile il fondo.
    for sign in (-1,1):
        rings = []
        for d,r,w in ((1.912,.332,.117),(1.977,.335,.117),
                      (2.015,.317,.135),(2.042,.274,.193)):
            rings.append([at(sign*r*cos(a),d,sign*r*sin(a))
                          for a in (w+(tau/2-2*w)*k/18 for k in range(19))])
        m.loft(STEEL,rings)


def ticket(m,side):
    """Carta incollata su un solo raggio. Una piccola piega rialza l'angolo."""
    first = len(m.vertices)
    m.box(CARD,local(side,9.966,1.652,0),(6.818,2.822,.069),.226,.022,6,(90,0,0))
    for v in m.vertices[first:]:
        f = max(0,(v.x*side-12.946)*1.41+(v.z-17.006)*.67)
        v.y -= side*(.119*f*f)
        v.z += (v.x*side-9.966)*.007*side
    # Tre riferimenti colorati sul risvolto, orientati nello stesso verso del cartoncino.
    for j,tint in enumerate((TEAL,GOLD,TEAL)):
        m.box(tint,local(side,13.638,1.636,.39-.39*j),(.238,.283,.053),.051,.019,3,(90,0,0))
